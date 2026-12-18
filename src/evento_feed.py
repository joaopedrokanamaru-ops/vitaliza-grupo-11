"""Data do evento anunciada no feed: a faixa do evento para quem não escreveu a data no cadastro (v2, 12/12/2026).

Muita gente anuncia a prova ou a viagem no feed: "inscrição feita! uma prova de 10k daqui 5 semanas",
"contagem regressiva pro casamento da minha irmã: 9 de fevereiro", "bora que a maratona é dia 25/06".
As regras são as mesmas de `evento.py` (as do cadastro), contando "daqui N semanas" a partir do dia do post.
Os posts de conquista (`conquista.py`) ficam de fora: eles dizem que o evento já aconteceu.

A faixa usa o anúncio com data mais recente postado até o dia da foto (sem vazamento), com os mesmos
limites da faixa do evento do cadastro. Quem não anunciou nada fica em "sem anúncio".
Posts removidos não têm texto (decisoes.md, 07/11) e por isso nunca contam.
"""
import pandas as pd

from evento import FAIXAS, SEM_DATA, data_evento, faixa_evento

SEM_ANUNCIO = "sem anúncio"


def anuncios_de_evento(posts, conquistas):
    """Uma linha por post (fora os de conquista) em que as regras acham a data de um evento."""
    p = posts[posts.texto.notna() & ~posts.index.isin(conquistas.index)]
    base = p.data.dt.normalize()
    achado = [data_evento(t, d) for t, d in zip(p.texto, base)]
    a = pd.DataFrame({"user_id": p.user_id.to_numpy(), "data_post": base.to_numpy(), "texto": p.texto.to_numpy(),
                      "data_evento": [x[0] for x in achado], "tipo_regra": [x[1] for x in achado]}, index=p.index)
    return a[a.data_evento.notna()]


def faixa_evento_feed(user_ids, anuncios, data_foto):
    """Faixa do evento do anúncio mais recente postado até a foto; as faixas são as de `evento.FAIXAS`."""
    e = anuncios.rename(columns={"data_post": "data_resposta"})
    f = faixa_evento(user_ids, e, data_foto)
    f[f == SEM_DATA] = SEM_ANUNCIO
    return f
