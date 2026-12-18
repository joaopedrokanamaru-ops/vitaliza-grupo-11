"""Cálculo da nota de risco com o modelo final (notebook 59, Random Forest v2, 29 variáveis).

A tela (app/app.py) e a API (app/api.py) usam a mesma função, `calcula_notas`, para que as duas
deem sempre o mesmo número. A nota é a probabilidade estimada de a pessoa sair em até 60 dias.
"""
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

PASTA_APP = Path(__file__).resolve().parents[1] / "app" / "dados"
MODELO = PASTA_APP / "modelo_final_30set.joblib.xz"
BASE = PASTA_APP / "base_app_30set.parquet"

# As mesmas listas e o mesmo preparo do notebook 59. Sem o preparo, a nota muda em 4.314 das 12.498 contas.
CAT = ["plano", "canal_cobranca", "canal_aquisicao", "objetivo_categoria", "nivel_declarado", "tipo_principal",
       "faixa_evento", "faixa_conquista", "faixa_evento_feed"]
BOOL = ["entrou_com_cupom", "fez_trial", "recusa_90d", "chamado_gps_90d", "anual_renova_na_janela"]
NUM = ["meses_de_casa", "treinos_7d", "treinos_30d", "treinos_90d", "dias_ativos_90d", "dias_sem_treinar",
       "pct_ar_livre", "pct_relogio", "falha_gps_90d", "dias_por_semana_declarado", "aderencia_meta",
       "chamados_90d", "posts_90d", "queda_uso_30d", "dias_ate_renovacao"]
VARIAVEIS = CAT + BOOL + NUM


@lru_cache(maxsize=1)
def carrega_modelo():
    if not MODELO.exists():
        raise FileNotFoundError(f"Falta o arquivo {MODELO}. Veja 'Como rodar o aplicativo' no README.md.")
    pacote = joblib.load(MODELO)
    if set(pacote["variaveis"]) != set(VARIAVEIS):
        raise ValueError("As variáveis do modelo salvo não são as 29 do notebook 59.")
    return pacote


def prepara(dados: pd.DataFrame) -> pd.DataFrame:
    """Deixa as 29 variáveis no formato em que o modelo aprendeu (vazio de categoria vira 'sem resposta')."""
    x = dados[VARIAVEIS].copy()
    x[CAT] = x[CAT].astype(object).where(x[CAT].notna(), "sem resposta")
    x[BOOL] = x[BOOL].astype(int)
    x[NUM] = x[NUM].astype(float)
    return x


def calcula_notas(dados: pd.DataFrame) -> np.ndarray:
    """Nota de risco (0 a 1) de cada linha, calculada na hora pelo modelo."""
    pacote = carrega_modelo()
    return pacote["random_forest"].predict_proba(prepara(dados)[pacote["variaveis"]])[:, 1]


def carrega_base() -> pd.DataFrame:
    if not BASE.exists():
        raise FileNotFoundError(f"Falta o arquivo {BASE}. Veja 'Como rodar o aplicativo' no README.md.")
    return pd.read_parquet(BASE)


def valores_aceitos() -> dict:
    """Valores de categoria que o modelo conhece. Fora deles, o modelo ignoraria a variável sem avisar."""
    codificador = carrega_modelo()["random_forest"].steps[0][1].named_transformers_["cat"]
    return {c: list(v) for c, v in zip(CAT, codificador.categories_)}
