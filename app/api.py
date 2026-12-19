"""API da nota de risco. Na pasta do projeto: python -m uvicorn app.api:api --port 8000

Documentação com botão de teste em http://127.0.0.1:8000/docs. Usa a mesma função da tela (src/nota_risco.py).
"""
from typing import Optional

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from src.nota_risco import CAT, VARIAVEIS, calcula_notas, carrega_modelo, valores_aceitos
from src.regras_mensagem import faixa_de_risco

api = FastAPI(title="Vitaliza · nota de risco", version="1.0",
              description="Recebe as 29 variáveis de um assinante e devolve a probabilidade de saída em até 60 dias.")

EXEMPLO = {  # u_8bd9b831, foto de 30/09/2026: a nota é 0,3276
    "plano": "mensal", "canal_cobranca": "google_play", "canal_aquisicao": "meta_ads", "objetivo_categoria": "performance",
    "nivel_declarado": "intermediario", "tipo_principal": "corrida", "faixa_evento": "não informado",
    "faixa_conquista": "sem post de conquista", "faixa_evento_feed": "sem anúncio", "entrou_com_cupom": False,
    "fez_trial": True, "recusa_90d": False, "chamado_gps_90d": False, "anual_renova_na_janela": False,
    "meses_de_casa": 1.1, "treinos_7d": 0, "treinos_30d": 4, "treinos_90d": 4, "dias_ativos_90d": 4, "dias_sem_treinar": 9,
    "pct_ar_livre": 75.0, "pct_relogio": 75.0, "falha_gps_90d": 0, "dias_por_semana_declarado": 2, "aderencia_meta": 0.333,
    "chamados_90d": 0, "posts_90d": 0, "queda_uso_30d": 4.0, "dias_ate_renovacao": 27}


class Assinante(BaseModel):
    """As 29 variáveis do modelo. As opcionais aceitam nulo, como na base: o modelo aprendeu a lidar com o vazio."""
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [EXEMPLO]})

    plano: str
    canal_cobranca: str
    canal_aquisicao: str
    objetivo_categoria: Optional[str] = None
    nivel_declarado: Optional[str] = None
    tipo_principal: str
    faixa_evento: str
    faixa_conquista: str
    faixa_evento_feed: str
    entrou_com_cupom: bool
    fez_trial: bool
    recusa_90d: bool
    chamado_gps_90d: bool
    anual_renova_na_janela: bool
    meses_de_casa: float = Field(ge=0)
    treinos_7d: int = Field(ge=0)
    treinos_30d: int = Field(ge=0)
    treinos_90d: int = Field(ge=0)
    dias_ativos_90d: int = Field(ge=0, le=90)
    dias_sem_treinar: int = Field(ge=0)
    pct_ar_livre: Optional[float] = Field(None, ge=0, le=100)
    pct_relogio: Optional[float] = Field(None, ge=0, le=100)
    falha_gps_90d: int = Field(ge=0)
    dias_por_semana_declarado: Optional[int] = Field(None, ge=0, le=7)
    aderencia_meta: Optional[float] = Field(None, ge=0)
    chamados_90d: int = Field(ge=0)
    posts_90d: int = Field(ge=0)
    queda_uso_30d: float
    dias_ate_renovacao: int


class Nota(BaseModel):
    probabilidade: float
    faixa_de_risco: str


@api.get("/saude")
def saude():
    """Diz se a API está no ar e se o modelo abriu."""
    return {"status": "ok", "variaveis": len(carrega_modelo()["variaveis"])}


@api.post("/prever", response_model=Nota)
def prever(assinante: Assinante):
    """Calcula a nota na hora. A nota não decide sozinha o contato: Inativos e Esfriando ficam fora por regra."""
    dados = assinante.model_dump()
    aceitos = valores_aceitos()
    errados = {c: aceitos[c] for c in CAT if (dados[c] or "sem resposta") not in aceitos[c]}
    if errados:
        raise HTTPException(422, detail={"mensagem": "Valor desconhecido. Estes são os aceitos:", "aceitos": errados})
    nota = float(calcula_notas(pd.DataFrame([dados])[VARIAVEIS])[0])
    return Nota(probabilidade=round(nota, 4), faixa_de_risco=faixa_de_risco(nota))
