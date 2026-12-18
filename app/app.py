"""Tela do aplicativo. Na pasta do projeto: python -m streamlit run app/app.py

Escolhe um assinante, calcula a nota na hora, decide por regra se ele recebe contato e, se receber,
mostra o que vai para a IA, a mensagem, as checagens e o custo. O aplicativo não envia nada a ninguém.
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import mensagem_ia as ia  # noqa: E402
from src import regras_mensagem as rg  # noqa: E402
from src.nota_risco import calcula_notas, carrega_base, carrega_modelo  # noqa: E402

st.set_page_config(page_title="Vitaliza · mensagem de retenção", page_icon="🏃", layout="wide")


def virgula(valor, casas=1):
    """Número no formato brasileiro: 1.234,5."""
    return f"{valor:,.{casas}f}".replace(",", "x").replace(".", ",").replace("x", ".")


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


def primeiro(filtro):
    return lista[filtro].user_id.iloc[0]


EXEMPLOS = {
    "Recebe WhatsApp": "u_8bd9b831",
    "Recebe push e e-mail": "u_0f1e4105",
    "Vai para o CS": "u_4cdea624",
    "Fora do corte": "u_ee00e040",
    "Inativo, risco alto": primeiro(lista.segmento.eq(rg.INATIVO)),
    "Esfriando, risco alto": primeiro(lista.segmento.eq(rg.ESFRIANDO)),
    "Grupo controle": primeiro(lista.controle),
}

# ---------- barra lateral: quem e com qual IA ----------
with st.sidebar:
    st.header("Assinante")
    modo = st.radio("Como escolher", ["Exemplos", "Buscar na lista"], horizontal=True)
    if modo == "Exemplos":
        user_id = EXEMPLOS[st.radio("Situação", list(EXEMPLOS))]
    else:
        seg = st.selectbox("Segmento", ["Todos"] + sorted(lista.segmento.unique()))
        niv = st.selectbox("Nível", ["Todos"] + sorted(lista.nivel.unique()))
        f = lista[(lista.segmento.eq(seg) | (seg == "Todos")) & (lista.nivel.eq(niv) | (niv == "Todos"))]
        st.caption(f"{virgula(len(f), 0)} assinantes, da maior para a menor nota")
        if f.empty:
            st.info("Ninguém com essa combinação.")
            st.stop()
        user_id = st.selectbox("Código do assinante", f.user_id, help="Digite para procurar.")
    st.divider()
    st.header("IA")
    modelo = st.radio("Modelo", list(ia.PRECO), index=list(ia.PRECO).index(ia.MODELO_PADRAO), format_func=ia.NOME_MODELO.get)
    st.caption("Grátis no nível gratuito. No pago, US$ {} por milhão de tokens lidos e US$ {} por milhão escritos.".format(*(virgula(p, 2) for p in ia.PRECO[modelo])))
    com_chave = ia.tem_chave()
    if com_chave:
        st.success("Chave encontrada: a mensagem é gerada na hora.")
    else:
        st.info("Sem chave no arquivo .env: a tela mostra mensagens de exemplo.")

pessoa = lista.loc[user_id]
nota = float(calcula_notas(lista.loc[[user_id]])[0])   # a nota desta pessoa, calculada agora
decisao = rg.decide(pessoa)

st.title("Mensagem de retenção")
st.caption("O modelo calcula o risco, as regras decidem quem recebe e a IA escreve o texto. Dados de 30/09/2026.")
esquerda, direita = st.columns([1, 1.15], gap="large")

# ---------- quem é e o que a regra decidiu ----------
with esquerda:
    st.subheader(f"1. Quem é: {user_id}")
    a, b = st.columns(2)
    a.metric("Risco de sair em 60 dias", rg.faixa_de_risco(nota).capitalize(), help="Alto: nota a partir de 24,8%. Médio: a partir de 15,7%. São as notas de corte da lista de 30/09.")
    b.metric("Nota do modelo", f"{virgula(nota * 100)}%", help="Calculada agora pelo Random Forest, com 29 variáveis.")
    ficha = {"Segmento": pessoa.segmento, "Nível": pessoa.nivel,
             "Posição na lista": f"{virgula(pessoa.posicao, 0)} de {virgula(lista.posicao.max(), 0)}" if pessoa.posicao else "fora da lista, por regra",
             "Plano": pessoa.plano, "Meses de casa": virgula(pessoa.meses_de_casa),
             "Treino mais comum": rg.TREINO.get(pessoa.tipo_principal, pessoa.tipo_principal),
             "Treinos em 30 dias": str(pessoa.treinos_30d), "Dias sem treinar": str(pessoa.dias_sem_treinar)}
    st.markdown("\n".join(["| | |", "|---|---|"] + [f"| {k} | **{v}** |" for k, v in ficha.items()]))

    st.subheader("2. Decisão, por regra")
    if decisao["recebe"]:
        st.success(f"**Recebe contato.** {decisao['motivo']}")
        st.markdown("**Canais:** " + ", ".join(f"{rg.NOME_CANAL[c]} (R$ {virgula(rg.CUSTO_CANAL_REAIS[c], 2)})" for c in decisao["canais"])
                    + "  \n**Oferta:** convite ao desafio de 6 semanas")
    else:
        st.error(f"**Não recebe contato.** {decisao['motivo']}")

# ---------- mensagem ----------
with direita:
    st.subheader("3. Mensagem")
    if not decisao["recebe"]:
        st.info("A IA não é chamada para esta pessoa: a regra vale mais que a nota.")
        st.stop()
    canal = st.radio("Canal", decisao["canais"], format_func=rg.NOME_CANAL.get, horizontal=True)
    variaveis = rg.variaveis_do_prompt(pessoa, canal)
    guardadas = st.session_state.setdefault("mensagens", {})   # trocar de tela não gera nem cobra de novo
    chave = (user_id, canal, modelo)
    if com_chave:
        rotulo = "Gerar outra" if chave in guardadas else "Gerar mensagem"
        if st.button(rotulo, type="primary", help=f"Grátis no nível gratuito. No pago, custaria no máximo US$ {virgula(ia.custo_maximo(modelo, variaveis), 3)}."):
            try:
                with st.spinner("Escrevendo…"):
                    guardadas[chave] = ia.gera_mensagem(variaveis, modelo)
            except ia.ErroDaIA as e:
                st.error(str(e))
    feita = guardadas.get(chave)
    origem = ""
    if not feita:
        exemplos = ia.carrega_exemplos()
        pronta = exemplos["mensagens"].get(f"{user_id}|{canal}")
        if pronta:
            feita = {"resposta": pronta, "conferencia": rg.confere(pronta, canal, decisao["oferta"], nota)}
            origem = exemplos["origem"]
    if feita:
        resposta = feita["resposta"]
        if origem:
            st.caption(f"Mensagem de exemplo. {origem}")
        with st.container(border=True):
            if resposta["assunto"]:
                st.markdown(f"**Assunto:** {resposta['assunto']}")
            st.text(resposta["texto"])
        st.markdown("**4. Conferência antes de enviar**")
        st.markdown("\n".join(f"- {'✅' if ok else '❌'} {nome}: {detalhe}" for nome, ok, detalhe in feita["conferencia"]))
        if all(ok for _, ok, _ in feita["conferencia"]):
            st.success("Pronta para a leitura de uma pessoa do time. O aplicativo não envia nada.")
        else:
            st.error("Não pode ser enviada. Gere outra mensagem.")
        if "custo_dolar" in feita:
            c1, c2 = st.columns(2)
            c1.metric("Custo no nível pago", f"US$ {virgula(feita['custo_dolar'], 5)}")
            c2.metric("Tokens", f"{virgula(feita['tokens_entrada'], 0)} lidos, {virgula(feita['tokens_saida'], 0)} escritos")
            if feita.get("tentativas", 1) > 1:
                st.caption(f"A primeira versão não passou nas checagens e a IA escreveu outra. O custo inclui as {feita['tentativas']}.")
    elif com_chave:
        st.info("Clique em Gerar mensagem.")
    else:
        st.info("Não há exemplo pronto para esta pessoa neste canal. Com a chave no .env, a mensagem é gerada na hora.")
    with st.expander("O que a IA recebe sobre esta pessoa"):
        st.caption("Só isto. A nota vai como contexto, e a conferência impede que apareça no texto. O código do assinante, "
                   "objetivos de saúde, idade, sexo e localização não vão para a IA.")
        st.json(variaveis)
    with st.expander("Instruções fixas da IA"):
        st.text(ia.INSTRUCOES)
