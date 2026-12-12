"""Conquista postada no feed: sinal de "objetivo cumprido" que não depende do cadastro (v2, 12/12/2026).

Um post de conquista diz que a prova ou o evento já aconteceu: "medalha no peito, minha meia maratona concluída",
"completei uma prova de 10k!!", "minha formatura foi linda, missão cumprida", "passou a viagem pra praia! valeu cada treino".
Regras escritas, sem IA, como em `evento.py`. Amostra de 40 posts conferida pela Fernanda em 12/12
(`saidas/conquista_conferencia_amostra.csv`).

Posts removidos não têm texto (decisoes.md, 07/11) e por isso nunca contam como conquista.
"""
import numpy as np
import pandas as pd

RE_CONQUISTA = (r"complet|termine|conclu|medalha|miss[aã]o cumprida|\bfeit[ao]\b.{0,6}✅|^de volta d"
                r"|valeu cada treino|chegou e eu tava pront")
FAIXAS = ["post há até 30 dias", "post há 31 a 90 dias"]
SEM_POST = "sem post de conquista"


def posts_de_conquista(posts):
    """Linhas do feed (com `texto`) cujo texto é uma conquista."""
    return posts[posts.texto.fillna("").str.lower().str.contains(RE_CONQUISTA, regex=True)]


def faixa_conquista(user_ids, conquistas, data_foto):
    """Há quanto tempo foi o último post de conquista, contando os 90 dias que terminam no dia da foto
    (0 a 29 dias = até 30 dias; 30 a 89 dias = 31 a 90 dias), como as outras variáveis de 90 dias."""
    dias = (data_foto - conquistas.data.dt.normalize()).dt.days
    ultimo = dias[dias.between(0, 89)].groupby(conquistas.user_id).min()
    d = pd.Series(np.asarray(user_ids)).map(ultimo)
    return np.select([d <= 29, d <= 89], FAIXAS, SEM_POST)
