"""Monta a pasta app/dados/ a partir de dados/processados/ (rodar só quando o modelo ou a lista mudar).

Saem dois arquivos: o modelo comprimido e uma linha por assinante, só com as colunas que o app usa.
A pasta app/dados/ fica fora do Git até o grupo combinar o que pode ir para o repositório público.
"""
import sys
from pathlib import Path

import joblib
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src.nota_risco import BASE, MODELO, PASTA_APP, VARIAVEIS  # noqa: E402

P = RAIZ / "dados" / "processados"


def main():
    PASTA_APP.mkdir(parents=True, exist_ok=True)
    base = pd.read_parquet(P / "base_modelo_30set.parquet")
    seg = pd.read_parquet(P / "segmentos_sem_engajamento.parquet").rename(columns={"segmento_v4": "segmento"})
    final = base[["user_id", "data_inicio_assinatura"] + VARIAVEIS].merge(
        seg[["user_id", "segmento"]], on="user_id", how="left", validate="one_to_one")
    assert len(final) == len(base) and final.segmento.notna().all()
    final.to_parquet(BASE, index=False)
    joblib.dump(joblib.load(P / "modelo_final_30set.joblib"), MODELO, compress=("xz", 6))
    print(f"base: {len(base):,} linhas lidas, {len(final):,} gravadas, {final.shape[1]} colunas")
    for f in (BASE, MODELO):
        print(f"{f.relative_to(RAIZ)}: {f.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
