"""Data do evento que a pessoa escreveu no cadastro (objetivo_texto) e a faixa dela numa foto.

Motivo (teste de qualidade v1, 08/12/2026): metade das saídas do teste de 31/07 treinou nos últimos 3 dias,
e na pesquisa de saída esse grupo diz "objetivo cumprido" ou cita um evento (prova, casamento, viagem).
O texto livre do cadastro muitas vezes traz a data. Regras escritas, sem IA, conferidas pela Fernanda
numa amostra de 50 textos (2 perdas, as duas por erro de digitação no mês, que a regra 6 passou a pegar).

`data_evento` devolve (data, tipo):
  exata       "dia 7/01", "21 de setembro"
  relativa    "daqui 13 semanas", "daqui 34 dias" (conta a partir da data do cadastro)
  aproximada  "daqui uns 5 meses", "mês que vem", "em abril" (dia 15), "em meados de junho" (15),
              "no começo de fevereiro" (5), "no fim de maio" (25), "verão" (21/12),
              "réveillon" (31/12), "natal" (25/12)
  ... (digitação)  mês escrito errado ("19 den ovembro", "meados de ouutbro"); "verão" com o
              "até dezembro" escrito errado cai aqui e vira 15/12
Data sem ano = a próxima vez que ela acontece a partir da data do cadastro.
"""
import difflib
import re
import unicodedata

import pandas as pd

MESES = {"janeiro": 1, "fevereiro": 2, "marco": 3, "abril": 4, "maio": 5, "junho": 6, "julho": 7,
         "agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12}
RE_MES = "|".join(MESES)

# faixas de "dias entre a foto e o evento" (negativo = já passou); quem não tem data fica em "não informado"
FAIXAS = ["passou há 2+ meses", "passou há até 2 meses", "nos próximos 30 dias", "em 31 a 60 dias", "depois da janela"]
LIMITES = [-10**5, -61, -1, 30, 60, 10**5]
SEM_DATA = "não informado"


def _normaliza(txt):
    t = unicodedata.normalize("NFKD", txt.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def _proxima(dia, mes, ano, base):
    """Data dia/mês no ano dado; sem ano, a próxima a partir de base."""
    for a in ([ano] if ano else [base.year, base.year + 1]):
        try:
            d = pd.Timestamp(a, mes, dia)
        except ValueError:
            return pd.NaT
        if ano or d >= base:
            return d
    return pd.NaT


def data_evento(texto, data_cadastro):
    if not isinstance(texto, str) or pd.isna(data_cadastro):
        return pd.NaT, None
    t = _normaliza(texto)
    base = pd.Timestamp(data_cadastro).normalize()

    # 1. relativa: "daqui 34 dias", "daqui 13 semanas", "daqui uns 5 meses"
    m = re.search(r"daqui (uns |umas )?(\d+) (dia|semana|mes)", t)
    if m:
        n, unidade = int(m.group(2)), m.group(3)
        if unidade == "mes":
            return base + pd.DateOffset(months=n), "aproximada"
        dias = n * (7 if unidade == "semana" else 1)
        return base + pd.Timedelta(days=dias), ("aproximada" if m.group(1) else "relativa")

    # 2. exata: "7/01", "07/01/2027"
    m = re.search(r"\b(\d{1,2})\s*/\s*(\d{1,2})(?:\s*/\s*(\d{2,4}))?\b", t)
    if m:
        ano = m.group(3)
        ano = int(ano) + (2000 if len(ano) == 2 else 0) if ano else None
        return _proxima(int(m.group(1)), int(m.group(2)), ano, base), "exata"

    # 3. exata: "21 de setembro"
    m = re.search(rf"\b(\d{{1,2}}) de ({RE_MES})\b", t)
    if m:
        return _proxima(int(m.group(1)), MESES[m.group(2)], None, base), "exata"

    # 4. aproximada: "mês que vem", "no começo de fevereiro", "em meados de junho", "em abril"
    if re.search(r"mes que vem|proximo mes", t):
        return base + pd.DateOffset(months=1), "aproximada"
    m = re.search(rf"(comeco|inicio|meio|meados|fim|final) de ({RE_MES})\b", t)
    if m:
        dia = {"comeco": 5, "inicio": 5, "meio": 15, "meados": 15}.get(m.group(1), 25)
        return _proxima(dia, MESES[m.group(2)], None, base), "aproximada"
    m = re.search(rf"\b(em|no mes de) ({RE_MES})\b", t)
    if m:
        return _proxima(15, MESES[m.group(2)], None, base), "aproximada"

    # 5. aproximada: datas que todo mundo sabe
    if re.search(r"reveillon|virada do ano", t):
        return _proxima(31, 12, None, base), "aproximada"
    if re.search(r"\bnatal\b", t):
        return _proxima(25, 12, None, base), "aproximada"
    if re.search(r"\bverao\b", t):
        return _proxima(21, 12, None, base), "aproximada"

    # 6. mês com erro de digitação: tira os espaços e compara o trecho depois de "de"/"em" com cada mês
    #    (pelo menos 80% de letras parecidas)
    s = re.sub(r"\s+", "", t)
    for m in re.finditer(r"(\d{1,2})?(comecode|iniciode|meadosde|fimde|finalde|de|em)(?=[a-z])", s):
        melhor = None
        for nome, num in MESES.items():
            for k in (-1, 0, 1):
                r = difflib.SequenceMatcher(None, s[m.end():m.end() + len(nome) + k], nome).ratio()
                if r >= 0.8 and (melhor is None or r > melhor[0]):
                    melhor = (r, num)
        if melhor:
            if m.group(1):
                return _proxima(int(m.group(1)), melhor[1], None, base), "exata (digitação)"
            dia = {"comecode": 5, "iniciode": 5, "meadosde": 15, "fimde": 25, "finalde": 25}.get(m.group(2), 15)
            return _proxima(dia, melhor[1], None, base), "aproximada (digitação)"

    return pd.NaT, None


def eventos_do_cadastro(onboarding):
    """Uma linha por resposta de cadastro, com a data do evento e o tipo da regra que a achou."""
    o = onboarding[["user_id", "data_resposta", "objetivo_texto"]].copy()
    o["data_resposta"] = pd.to_datetime(o.data_resposta)
    achado = [data_evento(t, d) for t, d in zip(o.objetivo_texto, o.data_resposta)]
    o["data_evento"] = [a[0] for a in achado]
    o["tipo_regra"] = [a[1] for a in achado]
    return o


def faixa_evento(user_ids, eventos, data_foto):
    """Faixa da data do evento em relação à foto, só com cadastros respondidos até a foto (sem vazamento)."""
    ate = eventos[eventos.data_resposta <= data_foto].sort_values("data_resposta").drop_duplicates("user_id", keep="last")
    dias = (pd.Series(user_ids).map(ate.set_index("user_id").data_evento) - data_foto).dt.days
    return pd.cut(dias, LIMITES, labels=FAIXAS).astype(object).fillna(SEM_DATA).to_numpy()
