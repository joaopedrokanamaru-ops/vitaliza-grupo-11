"""Testes do aplicativo. Nenhum chama a IA de verdade. Na pasta do projeto: python -m pytest testes"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
from fastapi.testclient import TestClient

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from app.api import EXEMPLO, api  # noqa: E402
from src import mensagem_ia as ia  # noqa: E402
from src import regras_mensagem as rg  # noqa: E402
from src.nota_risco import calcula_notas, carrega_base  # noqa: E402

OFERTA = "desafio_6_semanas"


@pytest.fixture(scope="module")
def lista():
    base = carrega_base()
    return rg.monta_lista(base, calcula_notas(base)).set_index("user_id", drop=False)


# ---------- nota e lista ----------
def test_nota_e_nivel_iguais_aos_do_notebook_60(lista):
    arquivo = RAIZ / "dados/processados/lista_30set.parquet"
    if not arquivo.exists():
        pytest.skip("só roda em quem tem dados/processados")
    oficial = pd.read_parquet(arquivo).set_index("user_id").loc[lista.index]
    assert (lista.nota - oficial.p_random_forest).abs().max() < 1e-9
    assert (lista.nivel == oficial.nivel).all()


def test_tamanho_dos_niveis_e_do_controle(lista):
    assert lista.nivel.value_counts()[[rg.N_CS, rg.N_WHATSAPP, rg.N_AMPLO]].tolist() == [300, 1500, 1949]
    assert lista[lista.controle].nivel.value_counts()[[rg.N_CS, rg.N_WHATSAPP, rg.N_AMPLO]].tolist() == [30, 150, 195]


# ---------- decisão ----------
@pytest.mark.parametrize("user_id, nota, canais", [
    ("u_8bd9b831", 0.328, ["whatsapp", "push", "email"]), ("u_0f1e4105", 0.223, ["push", "email"]), ("u_ee00e040", 0.124, [])])
def test_os_tres_clientes(lista, user_id, nota, canais):
    p = lista.loc[user_id]
    assert round(p.nota, 3) == nota and rg.decide(p)["canais"] == canais
    assert rg.decide(p)["oferta"] == (OFERTA if canais else None)


def test_inativo_esfriando_e_controle_nunca_recebem(lista):
    fora = lista[lista.segmento.isin([rg.INATIVO, rg.ESFRIANDO]) | lista.controle | lista.nivel.eq(rg.N_FORA)]
    decisoes = [rg.decide(p) for p in fora.to_dict("records")]
    assert len(decisoes) == 12_498 - 3_374 and not any(d["recebe"] or d["canais"] for d in decisoes)
    for trecho, filtro in [("Inativo", lista.segmento.eq(rg.INATIVO)), ("Esfriando", lista.segmento.eq(rg.ESFRIANDO)), ("controle", lista.controle)]:
        assert trecho in rg.decide(lista[filtro].iloc[0])["motivo"]


# ---------- o que vai para a IA ----------
def test_prompt_tem_a_nota_e_nao_tem_codigo_nem_dado_de_saude(lista):
    permitidas = {"segmento", "canal", "oferta", "nota_de_risco", "treino_mais_comum", "treinos_ao_ar_livre_em_cada_100",
                  "dias_por_semana_que_declarou", "treinos_desde_que_entrou",
                  "semanas_desde_que_entrou", "treinos_por_semana", "dias_sem_treinar", "objetivo"}
    for p in lista[lista.nivel.isin(rg.CANAIS)].to_dict("records"):
        v = rg.variaveis_do_prompt(p, "push")
        assert set(v) <= permitidas and v["nota_de_risco"] == round(p["nota"], 3)
        assert ("objetivo" in v) == (p["objetivo_categoria"] in ("performance", "companhia"))
        assert p["user_id"] not in json.dumps(v)


def test_recem_chegado_usa_contagem_e_antigo_usa_media(lista):
    assert rg.variaveis_do_prompt(lista.loc["u_8bd9b831"], "whatsapp")["treinos_desde_que_entrou"] == 4
    antigo = lista[lista.segmento.eq("Ativos ao ar livre") & (lista.meses_de_casa > 12)].iloc[0]
    assert "treinos_por_semana" in rg.variaveis_do_prompt(antigo, "push")


# ---------- conferência ----------
def resposta(**troca):
    return {"enviar": True, "canal": "push", "assunto": "", "texto": "Bora correr? Veja o desafio no app.", "oferta": OFERTA, **troca}


def falhas(r, canal="push", nota=0.328):
    return [nome for nome, ok, _ in rg.confere(r, canal, OFERTA, nota) if not ok]


def test_mensagem_boa_passa():
    assert falhas(resposta()) == []


@pytest.mark.parametrize("troca", [{"texto": "a" * 121}, {"texto": ""}, {"canal": "email"}, {"oferta": "cupom"}, {"assunto": "Oi"}, {"enviar": False}])
def test_cada_regra_quebrada_e_pega(troca):
    assert len(falhas(resposta(**troca))) == 1


@pytest.mark.parametrize("texto", ["Não cancele!", "Renove já", "Cuide da saúde", "10% a menos", "dez por cento", "Seu risco subiu",
                                   "Pela sua idade", "Perca peso", "Ganhe um cupom", "Você sumiu", "Não desista agora", "Só R$ 10", "Sua nota é alta"])
def test_termos_proibidos(texto):
    assert falhas(resposta(texto=texto)) == ["Não há termo proibido"]


@pytest.mark.parametrize("texto", ["Sua atividade de hoje", "Mais velocidade", "Uma novidade para a comunidade", "Pesos livres", "Anote na agenda"])
def test_palavras_parecidas_nao_sao_proibidas(texto):
    assert falhas(resposta(texto=texto)) == []


@pytest.mark.parametrize("texto", ["Bora comecar?", "O desafio te da um plano", "Você nao vai querer perder", "Para voce"])
def test_palavra_sem_acento(texto):
    assert falhas(resposta(texto=texto)) == ["Acentos e ç"]


@pytest.mark.parametrize("texto", ["Bora começar? O desafio te dá um plano", "Está na hora", "O plano da semana", "É fácil de achar"])
def test_acentos_certos_passam(texto):
    assert falhas(resposta(texto=texto)) == []


@pytest.mark.parametrize("texto", ["Já faz alguns dias da sua última corrida", "Faz 9 dias", "Faz dias que você não corre", "Há dias sem treino", "Desde seu último treino"])
def test_frase_que_culpa_e_pressao(texto):
    assert falhas(resposta(texto=texto)) == ["Não há termo proibido"]


def test_cs_numa_linha_so_e_separado():
    junto = "Contexto: treina corrida. Oferta: desafio de 6 semanas. Não dizer: risco, peso."
    separado = rg.separa_topicos_cs(junto)
    assert separado == "Contexto: treina corrida.\nOferta: desafio de 6 semanas.\nNão dizer: risco, peso."
    assert falhas(resposta(canal="cs", texto=separado), "cs") == [] and rg.separa_topicos_cs(separado) == separado


@pytest.mark.parametrize("texto", ["Você corre 3x por semana", "Bora, duas vezes por semana!", "Você caminha ao ar livre",
                                   "Seu treino de força toda semana", "Já foram 24 treinos", "Uma vez por semana basta"])
def test_dado_de_uso_nao_vai_para_a_pessoa(texto):
    assert falhas(resposta(texto=texto)) == ["Não cita dado de uso"]


def test_cs_pode_citar_dado_de_uso_e_que_bom_ter_voce_passa():
    cs = "Contexto: corre 3 vezes por semana, ao ar livre.\nOferta: desafio de 6 semanas.\nNão dizer: risco."
    assert falhas(resposta(canal="cs", texto=cs), "cs") == []
    assert falhas(resposta(texto="Que bom ter você por aqui! Veja o desafio de 6 semanas no app.")) == []


@pytest.mark.parametrize("texto", ["Que tal o desafio?", "Sua jornada continua", "Dê um novo passo",
                                   "Treine no seu ritmo", "Leve o treino a outro nível"])
def test_frases_de_propaganda(texto):
    assert falhas(resposta(texto=texto)) == ["Não há frase de propaganda"]


def test_cs_pode_listar_frases_a_evitar():
    cs = "Contexto: treina corrida.\nOferta: desafio de 6 semanas.\nNão dizer: que tal, jornada."
    assert falhas(resposta(canal="cs", texto=cs), "cs") == []


@pytest.mark.parametrize("texto", ["Seu valor é 0,328", "Seu valor é 0.33", "Chegou a 32,8"])
def test_valor_da_nota_no_texto_e_barrado(texto):
    assert falhas(resposta(texto=texto)) == ["O valor da nota não aparece"]


def test_outros_numeros_passam():
    assert falhas(resposta(texto="Foram 33 corridas e 2,5 km de média. Bora para 6 semanas?")) == []
    cs = "Contexto: treina corrida.\nOferta: desafio de 6 semanas.\nNão dizer: a nota 0,328."
    assert falhas(resposta(canal="cs", texto=cs), "cs") == ["O valor da nota não aparece"]


def test_roteiro_do_cs_pode_dizer_o_que_evitar():
    bom = "Contexto: treina corrida.\nOferta: desafio de 6 semanas.\nNão dizer: cancelamento, risco."
    assert falhas(resposta(canal="cs", texto=bom), "cs") == []
    assert falhas(resposta(canal="cs", texto=bom.replace("corrida", "pouco, risco alto")), "cs") == ["Não há termo proibido"]
    assert len(falhas(resposta(canal="cs", texto="Contexto: treina corrida."), "cs")) == 1


def test_exemplos_prontos_passam_e_sao_de_quem_recebe(lista):
    for chave, r in ia.carrega_exemplos()["mensagens"].items():
        user_id, canal = chave.split("|")
        assert canal in rg.decide(lista.loc[user_id])["canais"] and falhas(r, canal, lista.loc[user_id].nota) == [], chave


# ---------- chamada à IA, com um cliente falso ----------
def cliente_falso(texto, situacao="completed"):
    pedidos = []

    def create(**pedido):
        pedidos.append(pedido)
        return SimpleNamespace(status=situacao, output_text=texto,
                               usage=SimpleNamespace(total_input_tokens=1000, total_output_tokens=150, total_thought_tokens=50))
    return SimpleNamespace(interactions=SimpleNamespace(create=create)), pedidos


def test_gera_confere_e_mede_o_custo(lista):
    v = rg.variaveis_do_prompt(lista.loc["u_8bd9b831"], "push")
    cliente, pedidos = cliente_falso(json.dumps(resposta()))
    m = ia.gera_mensagem(v, cliente=cliente)
    assert all(ok for _, ok, _ in m["conferencia"]) and m["custo_dolar"] == pytest.approx(0.0008) and m["tokens_saida"] == 200  # 1.000 × 0,30 + 200 × 2,50, por milhão
    assert m["custo_dolar"] < ia.custo_maximo(ia.MODELO_PADRAO, v)
    pedido = pedidos[0]["input"]
    assert len(pedidos) == 1 and '"nota_de_risco": 0.328' in pedido and '"segmento": "Recém-chegados"' in pedido
    assert "u_8bd" not in str(pedidos[0]) and pedidos[0]["store"] is False


def test_pede_outra_quando_a_primeira_nao_passa(lista):
    v = rg.variaveis_do_prompt(lista.loc["u_8bd9b831"], "push")
    textos = iter([json.dumps(resposta(texto="Que tal o desafio?")), json.dumps(resposta())])
    pedidos = []

    def create(**pedido):
        pedidos.append(pedido)
        return SimpleNamespace(status="completed", output_text=next(textos),
                               usage=SimpleNamespace(total_input_tokens=1000, total_output_tokens=150, total_thought_tokens=50))
    m = ia.gera_mensagem(v, cliente=SimpleNamespace(interactions=SimpleNamespace(create=create)))
    assert len(pedidos) == 2 and m["tentativas"] == 2 and all(ok for _, ok, _ in m["conferencia"])
    assert m["tokens_entrada"] == 2000 and m["custo_dolar"] == pytest.approx(2 * ia.custo(ia.MODELO_PADRAO, 1000, 200))


def test_desiste_depois_da_segunda_e_mostra_a_falha(lista):
    cliente, pedidos = cliente_falso(json.dumps(resposta(texto="Que tal o desafio?")))
    m = ia.gera_mensagem(rg.variaveis_do_prompt(lista.loc["u_8bd9b831"], "push"), cliente=cliente)
    assert len(pedidos) == ia.TENTATIVAS == m["tentativas"] and not all(ok for _, ok, _ in m["conferencia"])


@pytest.mark.parametrize("codigo, texto, tipo, trecho", [(429, "quota", ia.LimiteDaIA, "limite"), (400, "API key not valid", ia.ErroDaIA, "não foi aceita"),
                                                         (503, "overloaded", ia.LimiteDaIA, "procura"), (500, "falha", ia.ErroDaIA, "500"), (None, "sem rede", ia.ErroDaIA, "internet")])
def test_erro_do_gemini_vira_aviso(lista, codigo, texto, tipo, trecho):
    def create(**_):
        erro = Exception(texto)
        erro.status_code = codigo
        raise erro
    with pytest.raises(tipo, match=trecho):
        ia.gera_mensagem(rg.variaveis_do_prompt(lista.loc["u_8bd9b831"], "push"), cliente=SimpleNamespace(interactions=SimpleNamespace(create=create)))


@pytest.mark.parametrize("texto, situacao", [("", "failed"), ("", "incomplete"), ("", "completed"), ("{cortado", "completed")])
def test_resposta_interrompida_vira_aviso(lista, texto, situacao):
    cliente, _ = cliente_falso(texto, situacao)
    with pytest.raises(ia.ErroDaIA):
        ia.gera_mensagem(rg.variaveis_do_prompt(lista.loc["u_8bd9b831"], "push"), cliente=cliente)


# ---------- API ----------
def test_api_da_a_mesma_nota_da_tela(lista):
    c = TestClient(api)
    assert c.get("/saude").json() == {"status": "ok", "variaveis": 29}
    r = c.post("/prever", json=EXEMPLO)
    assert r.status_code == 200 and r.json() == {"probabilidade": round(lista.loc["u_8bd9b831"].nota, 4), "faixa_de_risco": "alto"}


def test_api_recusa_dado_errado():
    c = TestClient(api)
    assert c.post("/prever", json={**EXEMPLO, "plano": "semanal"}).status_code == 422
    assert c.post("/prever", json={k: v for k, v in EXEMPLO.items() if k != "plano"}).status_code == 422
    assert c.post("/prever", json={**EXEMPLO, "objetivo_categoria": None}).status_code == 200


# ---------- tela ----------
def test_tela_abre_em_todas_as_situacoes(monkeypatch):
    from streamlit.testing.v1 import AppTest
    monkeypatch.setattr(ia, "tem_chave", lambda: False)   # nunca mostra o botão que chama a IA
    tela = AppTest.from_file(str(RAIZ / "app/app.py"), default_timeout=60).run()
    for situacao in tela.sidebar.radio[1].options:
        tela.sidebar.radio[1].set_value(situacao).run()
        assert not tela.exception, situacao
        recebe = situacao in ("Recebe WhatsApp", "Recebe push e e-mail", "Recebe o atendimento (CS)")
        assert any("Recebe contato" in s.value for s in tela.success) == recebe
        assert any("Não recebe contato" in i.value for i in tela.info) != recebe
        assert not tela.button
    tela.sidebar.radio[0].set_value("Procurar na lista").run()
    assert not tela.exception and len(tela.sidebar.selectbox) == 2
    tela.sidebar.checkbox[0].check().run()                  # só quem recebe contato
    assert not tela.exception and any("Recebe contato" in s.value for s in tela.success)


def test_tela_gera_uma_vez_e_guarda(monkeypatch):
    from streamlit.testing.v1 import AppTest
    chamadas = []

    def falsa(variaveis, modelo):
        chamadas.append(variaveis)
        r = resposta(canal=variaveis["canal"], texto="Bora correr? Cupom de 10%!")
        return {"resposta": r, "conferencia": rg.confere(r, variaveis["canal"], OFERTA, variaveis["nota_de_risco"]), "modelo": modelo,
                "tokens_entrada": 1000, "tokens_saida": 200, "custo_dolar": 0.003}
    monkeypatch.setattr(ia, "tem_chave", lambda: True)
    monkeypatch.setattr(ia, "gera_mensagem", falsa)
    tela = AppTest.from_file(str(RAIZ / "app/app.py"), default_timeout=60).run()
    assert chamadas == []                                   # abrir a tela não chama a IA
    tela.button[0].click().run()
    assert len(chamadas) == 1 and any("Não pode ser enviada" in e.value for e in tela.error)
    tela.sidebar.radio[1].set_value("Recebe o atendimento (CS)").run()
    tela.sidebar.radio[1].set_value("Recebe WhatsApp").run()
    assert len(chamadas) == 1 and tela.button[0].label == "Pedir outra versão à IA"
    assert any("Não pode ser enviada" in e.value for e in tela.error)   # a mensagem gerada continua na tela


def test_desiste_quando_o_gemini_nao_responde():
    """A biblioteca do Gemini ignora o timeout; o app desiste sozinho e avisa, em vez de travar."""
    import time
    from src import mensagem_ia as ia
    inicio = time.time()
    with pytest.raises(ia.LimiteDaIA, match="demorou demais"):
        ia.com_limite_de_tempo(lambda: time.sleep(5), segundos=0.2)
    assert time.time() - inicio < 2
    assert ia.com_limite_de_tempo(lambda: "ok", segundos=1) == "ok"
    with pytest.raises(ValueError):
        ia.com_limite_de_tempo(lambda: int("x"), segundos=1)
