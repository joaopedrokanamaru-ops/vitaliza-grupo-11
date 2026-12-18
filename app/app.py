"""Tela do aplicativo. Na pasta do projeto: python -m streamlit run app/app.py

Escolhe um assinante, calcula a nota na hora, decide por regra se ele recebe contato e, se receber,
mostra a mensagem, as checagens e o custo. O aplicativo não envia nada a ninguém.

A tela é para quem não é da área técnica: uma coluna, na ordem da história, com perguntas como títulos.
O que é técnico (modelo de IA, tokens, o que a IA recebe, instruções) fica em partes fechadas.
"""
import html
import sys
from pathlib import Path

import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import mensagem_ia as ia  # noqa: E402
from src import regras_mensagem as rg  # noqa: E402
from src.nota_risco import calcula_notas, carrega_base, carrega_modelo  # noqa: E402

st.set_page_config(page_title="Vitaliza · mensagem de retenção", page_icon="🏃", layout="centered")

PTAX = 5.7256   # dólar usado na planilha do ROI de 18/12, para mostrar o custo da IA em reais

SEGMENTO = {  # nome na tela e o que ele quer dizer, em uma frase
    "Recém-chegados": ("Recém-chegados", "entrou na Vitaliza há pouco tempo"),
    "Ativos ao ar livre": ("Ativos ao ar livre", "treina com frequência, a maior parte ao ar livre"),
    "Ativos em ambiente fechado": ("Ativos em ambiente fechado", "treina com frequência, a maior parte em ambiente fechado"),
    rg.ESFRIANDO: ("Esfriando", "está treinando menos do que antes"),
    rg.INATIVO: ("Inativos em 90 dias", "não treina há 90 dias ou mais"),
}


def virgula(valor, casas=1):
    """Número no formato brasileiro: 1.234,5."""
    return f"{valor:,.{casas}f}".replace(",", "x").replace(".", ",").replace("x", ".")


def reais(valor):
    return "menos de 1 centavo" if 0 < valor < 0.005 else "R$ 0,00" if valor == 0 else f"R$ {virgula(valor, 2)}"


@st.cache_data
def custo_das_prontas():
    """Custo no nível pago de cada mensagem pronta (rodada de 18/12), por assinante e canal."""
    arq = RAIZ / "saidas" / "app_20_mensagens.csv"
    if not arq.exists():
        return {}
    import pandas as pd
    t = pd.read_csv(arq, encoding="utf-8-sig")
    return {(u, c): float(v) for u, c, v in zip(t.user_id, t.canal, t.custo_dolar)}


@st.cache_resource(show_spinner="Abrindo o modelo e calculando as notas…")
def prepara_lista():
    carrega_modelo()
    base = carrega_base()
    return rg.monta_lista(base, calcula_notas(base)).set_index("user_id", drop=False)


try:
    lista = prepara_lista()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

AMPLO = round(rg.FATIA_AMPLA * len(lista))   # última posição que ainda recebe push e e-mail


def primeiro(filtro):
    return lista[filtro].user_id.iloc[0]


EXEMPLOS = {  # rótulo: (código, o que o exemplo mostra)
    "Recebe WhatsApp": ("u_8bd9b831", "Recém-chegados, risco alto"),
    "Recebe push e e-mail": ("u_0f1e4105", "Recém-chegados, risco médio"),
    "Recebe o atendimento (CS)": ("u_4cdea624", f"Entre as {rg.VAGAS_CS} pessoas de maior risco"),
    "Risco baixo": ("u_ee00e040", "Não recebe nada"),
    "Inativo": (primeiro(lista.segmento.eq(rg.INATIVO)), "Risco alto, mas não recebe: não treina há 90 dias"),
    "Esfriando": (primeiro(lista.segmento.eq(rg.ESFRIANDO)), "Risco alto, mas não recebe: decisão do grupo"),
    "Grupo controle": (primeiro(lista.controle), "Risco alto, mas fica sem contato de propósito"),
}

NIVEL = {  # por que a pessoa recebe e o quê, em português
    rg.N_CS: f"Está entre as {rg.VAGAS_CS} pessoas de maior risco da lista. Recebe contato de uma pessoa do "
             "atendimento (CS), que segue um roteiro escrito pela IA, além de push e e-mail.",
    rg.N_WHATSAPP: f"Está entre as {virgula(rg.VAGAS_PAGO, 0)} pessoas de maior risco da lista, logo depois das "
                   f"{rg.VAGAS_CS} do atendimento. Recebe WhatsApp, push e e-mail.",
    rg.N_AMPLO: f"Está entre as {virgula(AMPLO, 0)} pessoas de maior risco da lista, depois das "
                f"{virgula(rg.VAGAS_PAGO, 0)} que recebem WhatsApp ou atendimento. Recebe push e e-mail, que custam quase nada.",
}


def por_que_nao(pessoa):
    """O motivo de não receber, em português. A ordem é a mesma de rg.decide."""
    if pessoa.segmento == rg.INATIVO:
        return ("Não treina há 90 dias ou mais. Na campanha de 10/08, toda mensagem aumentou a saída desse grupo, "
                "então ele fica sem contato.")
    if pessoa.segmento == rg.ESFRIANDO:
        return ("Está treinando menos do que antes (Esfriando). Na campanha de 10/08, o contato não reduziu a saída "
                "desse grupo, e o grupo decidiu não contatar em 14/12.")
    if pessoa.nivel == rg.N_FORA:
        return (f"O risco não está entre os {virgula(AMPLO, 0)} maiores da lista, então o contato não compensa. "
                "A nota é calculada de novo no mês seguinte.")
    if pessoa.controle:
        return ("Tem risco alto, mas foi sorteada para o grupo controle: 10% de cada nível ficam sem contato, "
                "para a gente medir se a mensagem reduz a saída.")
    return ""


# ---------- barra lateral: só a escolha do assinante ----------
with st.sidebar:
    st.header("Escolha um assinante")
    modo = st.radio("Como escolher", ["Exemplos", "Procurar na lista"], horizontal=True, label_visibility="collapsed")
    if modo == "Exemplos":
        rotulo = st.radio("Situação", list(EXEMPLOS), captions=[legenda for _, legenda in EXEMPLOS.values()])
        user_id = EXEMPLOS[rotulo][0]
    else:
        nomes = {s: SEGMENTO.get(s, (s, ""))[0] for s in lista.segmento.unique()}
        seg = st.selectbox("Segmento", ["Todos"] + sorted(nomes), format_func=lambda s: nomes.get(s, s))
        so_contato = st.checkbox("Só quem recebe contato")
        f = lista[lista.segmento.eq(seg) | (seg == "Todos")]
        if so_contato:
            f = f[f.nivel.isin(list(rg.CANAIS)) & ~f.controle]
        st.caption(f"{virgula(len(f), 0)} assinantes, do maior para o menor risco")
        if f.empty:
            st.info("Ninguém com essa combinação.")
            st.stop()
        user_id = st.selectbox("Código do assinante", f.user_id, help="Digite para procurar.")

    st.divider()
    with st.expander("Detalhes técnicos"):
        modelo = st.radio("Modelo de IA", list(ia.PRECO), index=list(ia.PRECO).index(ia.MODELO_PADRAO),
                          format_func=ia.NOME_MODELO.get)
        st.caption("Grátis no nível gratuito. No pago, US$ {} por milhão de tokens lidos e US$ {} por milhão escritos."
                   .format(*(virgula(p, 2) for p in ia.PRECO[modelo])))
        com_chave = ia.tem_chave()
        st.caption("Chave da IA encontrada: dá para escrever mensagens novas." if com_chave
                   else "Sem chave da IA no arquivo .env: a tela mostra só as mensagens prontas.")

pessoa = lista.loc[user_id]
nota = float(calcula_notas(lista.loc[[user_id]])[0])   # a nota desta pessoa, calculada agora
decisao = rg.decide(pessoa)
faixa = rg.faixa_de_risco(nota)
nome_seg, sobre_seg = SEGMENTO.get(pessoa.segmento, (pessoa.segmento, ""))

st.title("Mensagem de retenção")
st.markdown("Escolha um assinante à esquerda. A tela mostra, de cima para baixo, **o risco de sair**, "
            "**se recebe contato e por quê** e **a mensagem**, conferida antes de ir para o time. "
            "Os dados são de 30/09/2026, e o aplicativo não envia nada a ninguém.")

# ---------- 1. quem é ----------
st.header("1. Quem é esta pessoa?", divider="gray")
st.markdown(f"Segmento **{nome_seg}**: {sobre_seg}.")
plano = {"mensal": "Mensal", "anual": "Anual"}.get(pessoa.plano, pessoa.plano)
a, b, c = st.columns(3)
a.metric("Plano", plano)
b.metric("Tempo de casa", f"{virgula(pessoa.meses_de_casa)} meses")
c.metric("Treino mais comum", rg.TREINO.get(pessoa.tipo_principal, pessoa.tipo_principal).capitalize())
a, b, _ = st.columns(3)
a.metric("Treinos nos últimos 30 dias", str(pessoa.treinos_30d))
b.metric("Dias sem treinar", str(pessoa.dias_sem_treinar))
st.caption(f"Código no sistema: {user_id}")

# ---------- 2. risco ----------
st.header("2. Qual a chance de sair?", divider="gray")
cor = {"alto": "red", "médio": "orange", "baixo": "green"}[faixa]
st.markdown(f"### :{cor}[Risco {faixa}] de sair nos próximos 60 dias")
st.progress(min(nota, 1.0))
st.caption(f"Nota do modelo: {virgula(nota * 100)}%. A partir de {virgula(rg.NOTA_ALTA * 100)}%, o risco é alto; "
           f"a partir de {virgula(rg.NOTA_MEDIA * 100)}%, médio. O modelo é um Random Forest com 29 variáveis "
           "de uso e de assinatura, e a nota é calculada agora.")

# ---------- 3. decisão ----------
st.header("3. Recebe contato? Por quê?", divider="gray")
if not decisao["recebe"]:
    st.info("**Não recebe contato.** " + por_que_nao(pessoa))
    st.caption("Quando a regra diz que não, a IA não é chamada: a regra vale mais que a nota.")
    st.stop()
st.success(f"**Recebe contato.** {NIVEL[pessoa.nivel]}")
st.markdown(f"A oferta é o **convite ao desafio de 6 semanas**: um plano de treino dentro do app. "
            f"Posição na lista: {virgula(pessoa.posicao, 0)}ª de {virgula(lista.posicao.max(), 0)}.")

# ---------- 4. mensagem ----------
st.header("4. A mensagem", divider="gray")
canal = st.radio("Canal", decisao["canais"], format_func=rg.NOME_CANAL.get, horizontal=True)
variaveis = rg.variaveis_do_prompt(pessoa, canal)
guardadas = st.session_state.setdefault("mensagens", {})   # trocar de tela não gera nem cobra de novo
chave = (user_id, canal, modelo)


def escreve():
    """Chamada pelo botão, antes de a tela ser montada de novo: a mensagem nova já aparece no lugar da antiga."""
    try:
        with st.spinner("A IA está escrevendo…"):
            guardadas[chave] = ia.gera_mensagem(variaveis, modelo)
        st.session_state.pop("erro_ia", None)
    except ia.ErroDaIA as e:
        st.session_state["erro_ia"] = str(e)


def botao(rotulo):
    if com_chave:
        st.button(rotulo, on_click=escreve, help="Leva alguns segundos e é grátis no nível gratuito.")
    if "erro_ia" in st.session_state:
        st.error(st.session_state.pop("erro_ia"))


feita, origem = guardadas.get(chave), "Escrita agora pela IA."
if not feita:
    pronta = ia.carrega_exemplos()["mensagens"].get(f"{user_id}|{canal}")
    if pronta:
        feita = {"resposta": pronta, "conferencia": rg.confere(pronta, canal, decisao["oferta"], nota)}
        custo = custo_das_prontas().get((user_id, canal))
        if custo is not None:
            feita["custo_dolar"] = custo
        origem = "Mensagem pronta: escrita pelo Gemini em 18/12 e aprovada na revisão humana."
if not feita:
    st.info("Ainda não há mensagem pronta para esta pessoa neste canal." if com_chave
            else "Ainda não há mensagem pronta para esta pessoa neste canal. Para a IA escrever uma, é preciso a "
                 "chave no arquivo .env (veja o README).")
    botao("Escrever com a IA")
    st.stop()

resposta = feita["resposta"]
texto = html.escape(resposta["texto"])
CAIXA = "border-radius:12px;padding:12px 16px;white-space:pre-wrap;line-height:1.45;font-size:15px;"
if canal == "whatsapp":
    corpo = f'<div style="{CAIXA}background:#dcf8c6;max-width:85%;margin-left:auto;">{texto}</div>'
elif canal == "push":
    corpo = (f'<div style="{CAIXA}background:#f2f2f2;border:1px solid #ddd;"><div style="font-size:12px;color:#666;">'
             f'Vitaliza · agora</div>{texto}</div>')
elif canal == "email":
    corpo = (f'<div style="{CAIXA}background:#fff;border:1px solid #ddd;"><div style="color:#666;font-size:13px;">'
             f'De: Vitaliza</div><div style="font-weight:600;margin:4px 0 10px;">{html.escape(resposta["assunto"] or "")}'
             f'</div>{texto}</div>')
else:   # CS: roteiro para o atendente, com cada tópico em negrito
    for topico in rg.TOPICOS_CS:
        texto = texto.replace(f"{topico}:", f"<b>{topico}:</b>")
    corpo = (f'<div style="{CAIXA}background:#fff8e6;border:1px solid #f0d9a0;"><div style="font-size:12px;color:#666;">'
             f'Roteiro para o atendente (não vai para o assinante)</div>{texto}</div>')
st.caption(origem)
st.markdown(corpo, unsafe_allow_html=True)
st.write("")
botao("Pedir outra versão à IA")

# ---------- 5. conferência ----------
st.header("5. Pode ser enviada?", divider="gray")
conferencia = feita["conferencia"]
falhas = [(nome, detalhe) for nome, ok, detalhe in conferencia if not ok]
if falhas:
    st.error(f"**Não pode ser enviada.** Falhou em {len(falhas)} de {len(conferencia)} checagens. Peça outra mensagem à IA.")
    st.markdown("\n".join(f"- ❌ {nome}: {detalhe}" for nome, detalhe in falhas))
else:
    st.success(f"**Pode ser enviada.** Passou nas {len(conferencia)} checagens automáticas. "
               "Mesmo assim, uma pessoa do time lê antes de enviar.")
custo_ia = feita.get("custo_dolar", ia.custo_maximo(modelo, variaveis) / ia.TENTATIVAS) * PTAX
st.markdown(f"**Custo deste contato:** {reais(rg.CUSTO_CANAL_REAIS[canal])} do canal + {reais(custo_ia)} da IA "
            "(no nível pago; no gratuito, a IA não custa nada).")
if feita.get("tentativas", 1) > 1:
    st.caption(f"A primeira versão não passou nas checagens e a IA escreveu outra. O custo inclui as {feita['tentativas']}.")

# ---------- por dentro, para quem quer ver ----------
st.divider()
with st.expander("Por dentro: as checagens, uma a uma"):
    st.markdown("\n".join(f"- {'✅' if ok else '❌'} {nome}: {detalhe}" for nome, ok, detalhe in conferencia))
    if "tokens_entrada" in feita:
        st.caption(f"Tokens: {virgula(feita['tokens_entrada'], 0)} lidos e {virgula(feita['tokens_saida'], 0)} escritos. "
                   f"Custo no nível pago: US$ {virgula(feita['custo_dolar'], 5)}.")
with st.expander("Por dentro: o que a IA recebe sobre esta pessoa"):
    st.caption("Só isto. A nota vai como contexto, e a conferência impede que apareça no texto. O código do assinante, "
               "objetivos de saúde, idade, sexo e localização não vão para a IA.")
    st.json(variaveis)
with st.expander("Por dentro: as instruções fixas da IA"):
    st.text(ia.INSTRUCOES)
