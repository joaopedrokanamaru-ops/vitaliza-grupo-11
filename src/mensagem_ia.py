"""Pede ao Gemini o texto da mensagem, confere o que voltou e mede o custo.

A IA recebe só as variáveis de `regras_mensagem.variaveis_do_prompt` e responde num JSON fixo
(saída estruturada). Sem chave no arquivo .env, nada é chamado e o aplicativo mostra exemplos prontos.
"""
import json
import os
import threading
from pathlib import Path

from dotenv import load_dotenv

from src.regras_mensagem import LIMITE, LIMITE_ASSUNTO, LIMITE_TOPICO, confere, separa_topicos_cs

RAIZ = Path(__file__).resolve().parents[1]
EXEMPLOS = RAIZ / "app" / "exemplos.json"

# Dólar por milhão de tokens no nível pago: (entrada, saída). Tabela do Google, conferida em 17/12/2026.
# O grupo usa o nível gratuito, sem cobrança. O custo calculado é o que a Vitaliza pagaria, e vai para o ROI.
# O preço do 3.8 Flash dobra em 01/01/2027.
PRECO = {"gemini-4-hydrogen": (1.50, 7.50), "gemini-3.8-flash": (0.75, 3.75), "gemini-3.5-flash-lite": (0.30, 2.50)}
NOME_MODELO = {"gemini-4-hydrogen": "Gemini 4 Hydrogen", "gemini-3.8-flash": "Gemini 3.8 Flash", "gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite"}
MODELO_PADRAO = "gemini-3.5-flash-lite"   # escolhido em 18/12: respondeu sempre; o 4 Hydrogen não respondeu em 11 de 17 tentativas
TENTATIVAS = 2   # se a mensagem não passa nas checagens, pede outra uma vez; o custo das duas entra na conta
TETO_TOKENS_SAIDA = 4000   # inclui o raciocínio; com ele, uma mensagem nunca passa do teto de `custo_maximo`
ESPERA_MAXIMA = 90   # segundos. A biblioteca do Gemini ignora o timeout nesta chamada e pode esperar para sempre (vimos 22 h)

ESQUEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["enviar", "canal", "assunto", "texto", "oferta"],
    "properties": {
        "enviar": {"type": "boolean"},
        "canal": {"type": "string", "enum": ["cs", "whatsapp", "push", "email"]},
        "assunto": {"type": "string"},
        "texto": {"type": "string"},
        "oferta": {"type": "string", "enum": ["desafio_6_semanas"]},
    },
}

INSTRUCOES = f"""Você escreve mensagens da Vitaliza, um aplicativo por assinatura para quem treina. Cada mensagem \
convida uma pessoa a entrar numa oferta. O aplicativo já escolheu a pessoa, o canal e a oferta; você só escreve o texto, \
em português do Brasil.

A oferta desafio_6_semanas é o desafio de 6 semanas: um plano de treino dentro do aplicativo, na parte \
Desafios. Isso é tudo o que se sabe dela. Não invente data de início, prêmio, prazo, vaga ou benefício. Não diga que o \
desafio tem grupo, turma, companhia, ranking ou alguém acompanhando, nem quando o objetivo da pessoa é treinar com outras \
pessoas: nesse caso, não fale do objetivo.

Os dados da pessoa vêm em JSON. Quase todos são informação interna da Vitaliza, para você acertar o tom, e não vão \
para o texto. Nas mensagens para a pessoa (push, WhatsApp e e-mail), não diga quantas vezes ou quantos dias por semana \
ela treina ou quer treinar, quantos treinos fez, se treina ao ar livre ou em ambiente fechado, nem há quanto tempo está \
sem treinar. Do que vem no JSON, o texto pode citar só o tipo de treino (corrida, pedal, caminhada...) e o objetivo.
- segmento, treinos e dias_sem_treinar servem para acertar o tom: incentivo para quem está treinando, retomada leve para \
quem está há mais de uma semana sem treinar. Para Recém-chegados, é um convite de boas-vindas ao desafio.
- treino_mais_comum pode ser citado.
- objetivo, quando vem, pode ser citado, menos "treinar com outras pessoas" (o desafio não tem companhia). Quando não \
vem, não fale de objetivo.
- treinos_ao_ar_livre_em_cada_100 diz se a pessoa treina mais fora ou em ambiente fechado. Não cite.
- dias_por_semana_que_declarou é o ritmo que a pessoa disse querer. Não cite.
- nota_de_risco vai de 0 a 1 e estima a chance de a pessoa sair. É só contexto: quanto maior, mais direto e acolhedor o \
convite. Não muda o canal nem a oferta. Nunca cite a nota, nem o valor dela, nem dê a entender que ela existe.
- Não há nome: comece sem nome e não deixe espaço para preencher.
- Não se sabe o gênero: escreva de forma neutra, sem "aluno", "aluna", "bem-vindo" ou "bem-vinda". No CS, diga "a pessoa".

Tom: positivo, próximo e curto, com uma única chamada para ação. Escreva como uma pessoa da equipe falaria com quem \
treina, e não como propaganda:
- Os dados são contexto, não uma lista para encaixar no texto. Cite no máximo o treino e o objetivo.
- Diga com palavras suas, sem copiar as expressões do JSON. Em vez de "melhorar o desempenho no treino", algo como \
"evoluir na corrida".
- Frases curtas, uma ideia em cada uma. Leia em voz alta: se ninguém falaria assim, reescreva.
- Não use frases de propaganda, como "dar um novo passo", "no seu ritmo", "que tal", "jornada", "leve seu treino a outro \
nível". "Que bom ter você por aqui" pode, porque soa próximo. No máximo um ponto de exclamação e um emoji; os dois são opcionais.
- Varie o começo: pode ser o convite, o treino da pessoa ou uma pergunta simples.
- O verbo combina com a situação: para quem já treina, "seguir" ou "continuar", nunca "começar"; para quem está há \
mais de uma semana sem treinar, "voltar" ou "retomar", sem dizer há quanto tempo.
- Português correto, com todos os acentos e o ç. Não repita a mesma palavra no texto.

Exemplo do jeito de falar (não copie as frases):
- Travado: "Para dar um novo passo no seu pedal e treinar com outras pessoas no seu ritmo de 3 dias por semana, que tal \
entrar no desafio?"
- Natural: "Bora pedalar com um plano? O desafio de 6 semanas te dá o roteiro. Para entrar, abra o app e toque em \
Desafios."
- Natural, para quem está há mais de uma semana sem treinar (escrito pela equipe): "Não perca a consistência! O desafio \
de 6 semanas te ajuda a manter o ritmo com um plano claro."

O texto não pode:
- citar risco, score, nota, cancelamento ou renovação;
- falar de saúde, bem-estar, peso, corpo, condição física, idade ou sexo;
- citar lugar, rota ou GPS;
- oferecer desconto, cupom, prazo ou benefício, nem usar o sinal de porcentagem ou valores em dinheiro;
- prometer resultado;
- culpar ou pressionar, como em "você sumiu", "faz tempo que não treina" ou "não desista agora". Também não diga há \
quantos dias a pessoa está sem treinar.

Formato por canal (conte os caracteres, com espaços e emojis):
- push: até {LIMITE["push"]} caracteres, assunto vazio.
- whatsapp: até {LIMITE["whatsapp"]} caracteres, assunto vazio.
- email: até {LIMITE["email"]} caracteres, com assunto de até {LIMITE_ASSUNTO}.
- cs: não é mensagem, é um roteiro para o atendente que vai conversar com a pessoa. O texto tem exatamente três linhas, \
cada uma com até {LIMITE_TOPICO} caracteres, começando com "Contexto:", "Oferta:" e "Não dizer:". Assunto vazio.

Preencha canal e oferta com os valores recebidos e enviar com true. Use enviar false só se não der para escrever o texto \
dentro destas regras."""


class ErroDaIA(Exception):
    """Falha com uma explicação que pode ir para a tela."""


class LimiteDaIA(ErroDaIA):
    """Limite do nível gratuito (por minuto ou por dia) ou Gemini cheio; a rodada de 20 espera e tenta de novo."""


def tem_chave():
    load_dotenv(RAIZ / ".env")
    return bool(os.environ.get("GEMINI_API_KEY", "").strip())


def prompt_da_pessoa(variaveis):
    return "Escreva a mensagem para esta pessoa:\n" + json.dumps(variaveis, ensure_ascii=False, indent=2)


def custo(modelo, entrada, saida):
    preco_entrada, preco_saida = PRECO[modelo]
    return (entrada * preco_entrada + saida * preco_saida) / 1e6


def custo_maximo(modelo, variaveis):
    """Teto do custo de uma mensagem: cada caractere enviado conta como um token, mais a saída inteira, nas duas tentativas."""
    entrada = len(INSTRUCOES) + len(prompt_da_pessoa(variaveis)) + len(json.dumps(ESQUEMA))
    return TENTATIVAS * custo(modelo, entrada, TETO_TOKENS_SAIDA)


def gera_mensagem(variaveis, modelo=MODELO_PADRAO, cliente=None):
    """Pede a mensagem e, se ela não passa nas checagens, pede outra (até TENTATIVAS vezes). Soma tokens e custo.

    `cliente` só é passado nos testes, que usam um cliente falso e não usam a chave.
    """
    total = {"tokens_entrada": 0, "tokens_saida": 0, "custo_dolar": 0.0}
    for tentativa in range(1, TENTATIVAS + 1):
        m = _uma_mensagem(variaveis, modelo, cliente)
        total = {k: total[k] + m[k] for k in total}
        if all(ok for _, ok, _ in m["conferencia"]):
            break
    return {**m, **total, "tentativas": tentativa}


def _uma_mensagem(variaveis, modelo, cliente):
    if cliente is None:
        if not tem_chave():
            raise ErroDaIA("Não há chave do Gemini no arquivo .env.")
        from google import genai
        cliente = genai.Client(api_key=os.environ["GEMINI_API_KEY"].strip())
    try:
        r = com_limite_de_tempo(lambda: cliente.interactions.create(
            model=modelo, system_instruction=INSTRUCOES, input=prompt_da_pessoa(variaveis),
            response_format={"type": "text", "mime_type": "application/json", "schema": ESQUEMA},
            generation_config={"thinking_level": "low", "max_output_tokens": TETO_TOKENS_SAIDA},
            store=False))   # store=False: o Google não guarda a conversa para consulta depois
    except LimiteDaIA:
        raise
    except Exception as e:   # a biblioteca não publica as classes de erro desta chamada; o código HTTP basta
        raise explica_erro(e) from e
    if r.status == "incomplete":
        raise ErroDaIA("A resposta da IA foi cortada antes do fim. Gere de novo.")
    if r.status != "completed" or not r.output_text:
        raise ErroDaIA(f"A IA não escreveu esta mensagem (situação: {r.status}). Gere de novo.")
    try:
        resposta = json.loads(r.output_text)
    except json.JSONDecodeError:
        raise ErroDaIA("A IA respondeu fora do formato combinado. Gere de novo.")
    if variaveis["canal"] == "cs":
        resposta["texto"] = separa_topicos_cs(resposta["texto"])
    entrada = r.usage.total_input_tokens or 0
    saida = (r.usage.total_output_tokens or 0) + (r.usage.total_thought_tokens or 0)   # o raciocínio é cobrado como saída
    return {"resposta": resposta, "conferencia": confere(resposta, variaveis["canal"], variaveis["oferta"], variaveis["nota_de_risco"]),
            "modelo": modelo, "tokens_entrada": entrada, "tokens_saida": saida, "custo_dolar": custo(modelo, entrada, saida)}


def com_limite_de_tempo(chamada, segundos=None):
    """Roda a chamada numa linha de execução à parte e desiste depois de `segundos`.

    A linha presa fica para trás sem travar o aplicativo; ela termina sozinha quando o Gemini responder ou o programa fechar.
    """
    resultado = {}

    def roda():
        try:
            resultado["ok"] = chamada()
        except Exception as e:   # o erro volta para quem chamou
            resultado["erro"] = e

    t = threading.Thread(target=roda, daemon=True)
    t.start()
    t.join(ESPERA_MAXIMA if segundos is None else segundos)
    if t.is_alive():
        raise LimiteDaIA("O Gemini demorou demais para responder. Tente de novo em alguns minutos ou troque o modelo na barra lateral.")
    if "erro" in resultado:
        raise resultado["erro"]
    return resultado["ok"]


def explica_erro(e):
    codigo = getattr(e, "status_code", None)
    if codigo == 429:
        return LimiteDaIA("O limite de uso do Gemini foi atingido. Tente de novo em um minuto; se repetir, o limite do dia acabou.")
    if codigo == 503:
        return LimiteDaIA("O Gemini está com muita procura agora. Tente de novo em alguns minutos ou troque o modelo na barra lateral.")
    if codigo in (401, 403) or (codigo == 400 and "api key" in str(e).lower()):
        return ErroDaIA("A chave do Gemini no arquivo .env não foi aceita.")
    if codigo:
        return ErroDaIA(f"O Gemini devolveu o erro {codigo}: {str(e)[:300]}")
    if "Timeout" in type(e).__name__:
        return LimiteDaIA("O Gemini demorou demais para responder. Tente de novo em alguns minutos ou troque o modelo na barra lateral.")
    return ErroDaIA(f"Não foi possível falar com o Gemini. Confira a internet. ({type(e).__name__})")


def carrega_exemplos():
    """Mensagens prontas, por pessoa e canal: {"u_8bd9b831|whatsapp": {...}}."""
    return json.loads(EXEMPLOS.read_text(encoding="utf-8")) if EXEMPLOS.exists() else {"origem": "", "mensagens": {}}
