"""Regras da mensagem de retenção, em código e sem IA.

Fonte: regras do Luca, versão 4 (docs/regras_mensagem.md, 15/12/2026), e as decisões de 14/12/2026
(decisoes.md). O aplicativo escolhe a pessoa, o canal e a oferta por estas regras; a IA só escreve o texto.
"""
import re
import unicodedata

import numpy as np
import pandas as pd

CORTE = pd.Timestamp("2026-09-30")
INATIVO, ESFRIANDO = "Inativos em 90 dias (regra)", "Esfriando"

# 1. Tamanho dos níveis (notebook 60): 300 de CS, até 1.800 com WhatsApp, 30% da base com push e e-mail
VAGAS_CS, VAGAS_PAGO, FATIA_AMPLA = 300, 1800, 0.30
N_CS, N_WHATSAPP, N_AMPLO = "1 · CS", "1 · WhatsApp", "2 · push e e-mail"
N_FORA, N_EXCLUIDO = "fora do corte", "fora: Inativo ou Esfriando (não contatar)"
CANAIS = {N_CS: ["cs", "push", "email"], N_WHATSAPP: ["whatsapp", "push", "email"], N_AMPLO: ["push", "email"]}
NOME_CANAL = {"cs": "CS (roteiro para o atendente)", "whatsapp": "WhatsApp", "push": "Push", "email": "E-mail"}
CUSTO_CANAL_REAIS = {"cs": 18.00, "whatsapp": 0.40, "push": 0.0, "email": 0.01}

# Faixa de risco mostrada na tela e na API: as notas de corte da lista de 30/09 (notebook 60, seção 5)
NOTA_ALTA, NOTA_MEDIA = 0.248, 0.157

# 2. Grupo controle: 10% de cada nível, sorteado com semente fixa para o sorteio poder ser repetido
FATIA_CONTROLE, SEMENTE = 0.10, 42

# 3. Oferta por segmento
OFERTA = {"Recém-chegados": "desafio_6_semanas", "Ativos ao ar livre": "desafio_6_semanas",
          "Ativos em ambiente fechado": "desafio_6_semanas"}

# 4. O que entra no prompt. Objetivo: só desempenho ou social. Saúde, peso e bem-estar mental são dado
# sensível (LGPD). "Só o evento" também fica fora: o aplicativo não sabe dizer se o evento já passou.
OBJETIVO = {"performance": "melhorar o desempenho no treino", "companhia": "treinar com outras pessoas"}
TREINO = {"corrida": "corrida", "pedal": "pedal", "caminhada": "caminhada", "funcional": "treino funcional",
          "forca": "treino de força", "yoga": "yoga"}

# 5 a 7. Limites (fechados pelo grupo em 15/12; o de 160 por tópico do CS é proposta) e termos proibidos
LIMITE = {"push": 120, "whatsapp": 300, "email": 600}
LIMITE_ASSUNTO, LIMITE_TOPICO = 60, 160
TOPICOS_CS = ["Contexto", "Oferta", "Não dizer"]
PROIBIDOS = {  # lista da seção 7
    "cancel": r"cancel\w*", "score": r"scores?", "risco": r"riscos?", "nota": r"notas?", "renovação": r"renov\w*", "idade": r"idades?",
    "peso": r"peso", "saúde": r"saude|saudave(?:l|is)", "%": r"por cento"}
PROIBIDOS_EXTRA = {  # o que a seção 5 proíbe e que dá para achar por palavra
    "desconto": r"descontos?|cupo(?:m|ns)|gratis|r\$", "bem-estar": r"bem[- ]estar|mental|emagrec\w*|condicao fisica",
    "local": r"gps|rotas?|localizacao", "pressão": r"sumi(?:u|do|da)|desist\w*|ultima chance"
                r"|(?:faz|ha) (?:(?:alguns|uns|poucos|muitos|varios|\d+) )?dias|(?:sua|seu) ultim[oa]"}   # as duas últimas: rodada de 18/12
# Frases de propaganda que a IA insistiu em usar na comparação de 17 e 18/12, mesmo proibidas nas instruções.
# "Que bom ter você" saiu em 18/12: na revisão humana, a Fernanda achou próximo e simpático.
# Não são regra do Luca: são tom. A checagem existe para a mensagem ser refeita, não por risco ao assinante.
PROPAGANDA = {"que tal": r"que tal", "jornada": r"jornadas?",
              "novo passo": r"novo passo", "no seu ritmo": r"no seu (?:proprio )?ritmo", "outro nível": r"outro nivel"}


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def termos_proibidos(texto):
    """Termos proibidos no texto, por palavra inteira: 'atividade' não conta como 'idade'."""
    t = _sem_acento(texto)
    return [nome for nome, padrao in {**PROIBIDOS, **PROIBIDOS_EXTRA}.items()
            if re.search(rf"(?<!\w)(?:{padrao})(?!\w)", t) or (nome == "%" and "%" in t)]


def frases_de_propaganda(texto):
    t = _sem_acento(texto)
    return [nome for nome, padrao in PROPAGANDA.items() if re.search(rf"(?<!\w)(?:{padrao})(?!\w)", t)]


# Palavras que a IA escreveu sem acento ou sem ç (rodada de 18/12: "comecar", "te da"). Só formas que não existem
# sem acento; "esta", "da" e "e" ficam de fora, porque também são palavras certas.
SEM_ACENTO = r"voces?|nao|ja|tambem|ate|comec(?:ar|a|e|ou)|proxim[oa]s?|pratic[oa]s?|facil|faceis|unic[oa]s?|te da"


# Dados de uso que são informação interna e não vão para a pessoa (revisão humana da Fernanda, 18/12): frequência,
# contagem de treinos e lugar. Vale para push, WhatsApp e e-mail; o roteiro do CS é para o atendente e pode citá-los.
_NUMERO = r"(?:\d+|uma|um|duas|dois|tres|quatro|cinco|seis|sete)"
DADO_DE_USO = (rf"{_NUMERO} ?x|{_NUMERO} (?:vez|vezes|dia|dias|treino|treinos) (?:por|na|a|toda) semana|toda semana|todos os dias"
               rf"|{_NUMERO} treinos|ao ar livre|ambiente fechado|dias sem treinar")


def dados_de_uso(texto):
    return sorted(set(m.group(0) for m in re.finditer(rf"(?<!\w)(?:{DADO_DE_USO})(?!\w)", _sem_acento(texto))))


def palavras_sem_acento(texto):
    return sorted(set(re.findall(rf"(?<!\w)(?:{SEM_ACENTO})(?!\w)", texto.lower())))


def separa_topicos_cs(texto):
    """Põe cada tópico do roteiro do CS na sua linha. A IA às vezes manda os três numa linha só; o texto não muda."""
    return re.sub(r"[ \t]+(?=(?:Oferta|Não dizer):)", "\n", texto.strip())


def cita_a_nota(texto, nota):
    """Procura o valor da nota no texto, como 0,328, 0,33 ou 32,8. Número inteiro com % já é termo proibido."""
    numeros = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+", texto)]
    return any(abs(n - nota) < 0.0051 or abs(n - nota * 100) < 0.51 for n in numeros)


def faixa_de_risco(nota):
    return "alto" if nota >= NOTA_ALTA else "médio" if nota >= NOTA_MEDIA else "baixo"


def monta_lista(base, notas):
    """Ordena pela nota, tira Inativos e Esfriando, dá o nível a cada um e sorteia o grupo controle.

    Quem sai por regra não ocupa vaga: a vaga passa para a próxima nota (posicao = 0 para quem saiu).
    """
    d = base.assign(nota=notas).sort_values("nota", ascending=False, kind="stable").reset_index(drop=True)
    contatavel = ~d.segmento.isin([INATIVO, ESFRIANDO])
    d["posicao"] = np.where(contatavel, contatavel.cumsum(), 0)
    amplo = round(FATIA_AMPLA * len(d))
    d["nivel"] = np.select([~contatavel, d.posicao <= VAGAS_CS, d.posicao <= VAGAS_PAGO, d.posicao <= amplo],
                           [N_EXCLUIDO, N_CS, N_WHATSAPP, N_AMPLO], N_FORA)
    d["controle"] = False
    sorteio = np.random.default_rng(SEMENTE)
    for nivel in CANAIS:
        pessoas = np.sort(d.user_id[d.nivel.eq(nivel)].to_numpy().astype(str))
        sorteados = sorteio.choice(pessoas, round(FATIA_CONTROLE * len(pessoas)), replace=False)
        d.loc[d.user_id.isin(sorteados), "controle"] = True
    return d


def decide(pessoa):
    """Recebe contato ou não, por quê, por quais canais e com qual oferta."""
    nao = {"recebe": False, "canais": [], "oferta": None}
    if pessoa["segmento"] == INATIVO:
        return {**nao, "motivo": "Inativo há 90 dias: na campanha de 10/08, toda mensagem aumentou a saída desse grupo."}
    if pessoa["segmento"] == ESFRIANDO:
        return {**nao, "motivo": "Esfriando: na campanha de 10/08, o contato não reduziu a saída desse grupo. "
                                 "Na dúvida, o grupo decidiu não contatar (14/12)."}
    if pessoa["nivel"] == N_FORA:
        return {**nao, "motivo": "Fora do corte: a nota está abaixo das 3.749 maiores. A nota é refeita no mês seguinte."}
    if pessoa["controle"]:
        return {**nao, "motivo": "Grupo controle: sorteada entre os 10% do nível que ficam sem contato, "
                                 "para medir se a ação funciona."}
    return {"recebe": True, "canais": CANAIS[pessoa["nivel"]], "oferta": OFERTA[pessoa["segmento"]],
            "motivo": f"Posição {pessoa['posicao']:,} da lista".replace(",", ".") + f", nível {pessoa['nivel']}."}


def variaveis_do_prompt(pessoa, canal):
    """Só o que a IA pode saber (seção 4). Não há nome, porque a base não tem. A nota vai, mas o texto nunca a cita."""
    dias = (CORTE - pessoa["data_inicio_assinatura"]).days
    v = {"segmento": pessoa["segmento"], "canal": canal, "oferta": OFERTA[pessoa["segmento"]],
         "nota_de_risco": round(float(pessoa["nota"]), 3),
         "treino_mais_comum": TREINO.get(pessoa["tipo_principal"], "não informado")}
    if pd.notna(pessoa["pct_ar_livre"]):
        v["treinos_ao_ar_livre_em_cada_100"] = round(float(pessoa["pct_ar_livre"]))
    if dias < 90:   # a média de 90 dias enganaria; a contagem inclui a semana de teste, que vem antes da assinatura
        v["treinos_desde_que_entrou"] = int(pessoa["treinos_90d"])
        v["semanas_desde_que_entrou"] = max(1, round(dias / 7))
    else:
        v["treinos_por_semana"] = round(float(pessoa["treinos_90d"]) / (90 / 7), 1)
    if pd.notna(pessoa["dias_por_semana_declarado"]):
        v["dias_por_semana_que_declarou"] = int(pessoa["dias_por_semana_declarado"])
    v["dias_sem_treinar"] = int(pessoa["dias_sem_treinar"])
    if pessoa["objetivo_categoria"] in OBJETIVO:
        v["objetivo"] = OBJETIVO[pessoa["objetivo_categoria"]]
    return v


def confere(resposta, canal, oferta, nota):
    """Checagens depois da IA (seção 7). Devolve uma lista de (o que foi conferido, passou?, detalhe)."""
    texto, assunto = resposta["texto"].strip(), resposta["assunto"].strip()
    r = [("A oferta é a permitida", resposta["oferta"] == oferta, resposta["oferta"]),
         ("O canal é o do nível", resposta["canal"] == canal, resposta["canal"])]
    if canal == "cs":
        linhas = [x.strip() for x in texto.splitlines() if x.strip()]
        certo = [x.split(":")[0].strip() for x in linhas] == TOPICOS_CS
        maior = max((len(x) for x in linhas), default=0)
        r.append((f"São os 3 tópicos, com até {LIMITE_TOPICO} caracteres cada", certo and maior <= LIMITE_TOPICO,
                  f"{len(linhas)} tópicos, o maior com {maior}"))
        conferir = "\n".join(x for x in linhas if not x.startswith(TOPICOS_CS[2]))  # o 3º diz o que evitar
    else:
        r.append((f"O texto tem até {LIMITE[canal]} caracteres", 0 < len(texto) <= LIMITE[canal], f"{len(texto)} caracteres"))
        conferir = f"{assunto}\n{texto}"
    if canal == "email":
        r.append((f"O assunto tem até {LIMITE_ASSUNTO} caracteres", 0 < len(assunto) <= LIMITE_ASSUNTO, f"{len(assunto)} caracteres"))
    else:
        r.append(("Não tem assunto", assunto == "", "sem assunto" if not assunto else assunto))
    achados = termos_proibidos(conferir)
    r.append(("Não há termo proibido", not achados, ", ".join(achados) or "nenhum"))
    sem_acento = palavras_sem_acento(f"{assunto}\n{texto}")
    r.append(("Acentos e ç", not sem_acento, ", ".join(f'"{p}"' for p in sem_acento) or "certos"))
    if canal != "cs":
        uso = dados_de_uso(f"{assunto}\n{texto}")
        r.append(("Não cita dado de uso", not uso, ", ".join(f'"{u}"' for u in uso) or "nenhum"))
    frases = frases_de_propaganda(conferir)
    r.append(("Não há frase de propaganda", not frases, ", ".join(f'"{f}"' for f in frases) or "nenhuma"))
    citou = cita_a_nota(f"{assunto}\n{texto}", nota)   # no CS, vale também para o tópico "Não dizer"
    r.append(("O valor da nota não aparece", not citou, "aparece no texto" if citou else "não aparece"))
    r.append(("A IA marcou a mensagem para envio", resposta["enviar"] is True, "sim" if resposta["enviar"] else "não"))
    return r


def mensagens_por_mes(lista):
    """Quantas mensagens a IA escreveria num mês, sem o controle (1 push e 1 e-mail por pessoa no mês)."""
    ativos = lista[lista.nivel.isin(CANAIS) & ~lista.controle]
    return {c: int(sum((ativos.nivel == n).sum() for n, cs in CANAIS.items() if c in cs)) for c in NOME_CANAL}
