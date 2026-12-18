# Escolha do modelo (12/12/2026). Precisa do pacote xgboost, que não está no requirements.txt porque o XGBoost não foi adotado.
# Rodar da raiz do projeto: .venv/Scripts/python.exe notebooks/escolha_modelo_12dez.py
# Regra combinada antes de rodar (aprovada pela Fernanda em 12/12):
# 5 candidatos nas mesmas 15 partes (3 sorteios x 5, por pessoa), só nas fotos de treino, com as 29 variáveis.
# Medidas: saídas no topo de 15,4% (= 1.800 de 11.685, WhatsApp e CS) e recall no topo de 30% (push e e-mail); AUC só confere.
# Um candidato substitui o A se ganhar no topo por mais de 2 x a margem de erro, sem perder no recall de 30% além de 2 x a margem;
# se mais de um passar, fica o de maior ganho no topo. O teste de 31/07 só confirma.
import warnings; warnings.filterwarnings("ignore")
import sys, numpy as np, pandas as pd
from pathlib import Path
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
REPO = Path(__file__).resolve().parent.parent; P = REPO / "dados/processados"; OUT = REPO / "saidas"; SEED = 42
tr = pd.concat([pd.read_parquet(P / f"base_modelo_{n}.parquet") for n in ["31mar", "30abr", "31mai"]], ignore_index=True)
te = pd.read_parquet(P / "base_modelo_31jul.parquet")
assert len(tr) == 36_260 and len(te) == 11_685 and "faixa_evento_feed" in tr
CAT = ["plano", "canal_cobranca", "canal_aquisicao", "objetivo_categoria", "nivel_declarado", "tipo_principal", "faixa_evento", "faixa_conquista", "faixa_evento_feed"]
BOOL = ["entrou_com_cupom", "fez_trial", "recusa_90d", "chamado_gps_90d", "anual_renova_na_janela"]
NUM = ["meses_de_casa", "treinos_7d", "treinos_30d", "treinos_90d", "dias_ativos_90d", "dias_sem_treinar", "pct_ar_livre", "pct_relogio",
       "falha_gps_90d", "dias_por_semana_declarado", "aderencia_meta", "chamados_90d", "posts_90d", "queda_uso_30d", "dias_ate_renovacao"]
assert len(CAT + BOOL + NUM) == 29
def prepara(d):
    x = d[CAT + BOOL + NUM].copy()
    x[CAT] = x[CAT].astype(object).fillna("sem resposta"); x[BOOL] = x[BOOL].astype(int); x[NUM] = x[NUM].astype(float)
    return x
def preparo():
    return ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CAT), ("num", SimpleImputer(strategy="median", add_indicator=True), NUM + BOOL)])
RF = lambda **k: RandomForestClassifier(n_estimators=300, random_state=SEED, n_jobs=-1, **k)
XGB = lambda **k: XGBClassifier(eval_metric="auc", tree_method="hist", random_state=SEED, n_jobs=-1, **k)
CANDIDATOS = {
    "A RF atual (sem limite, 10/folha, sqrt)": lambda: RF(max_depth=None, min_samples_leaf=10, max_features="sqrt"),
    "B RF rascunho (10 níveis, 10/folha, 30%)": lambda: RF(max_depth=10, min_samples_leaf=10, max_features=0.3),
    "C RF v1 (sem limite, 30/folha, 30%)": lambda: RF(max_depth=None, min_samples_leaf=30, max_features=0.3),
    "D XGB grade": lambda: XGB(max_depth=3, learning_rate=0.03, n_estimators=500, min_child_weight=20, subsample=0.8, colsample_bytree=0.8),
    "E XGB busca aleatória": lambda: XGB(max_depth=5, learning_rate=0.019, n_estimators=489, min_child_weight=3.385, subsample=0.827,
                                         colsample_bytree=0.587, gamma=1.955, reg_lambda=0.301),
}
TOPO, AMPLA = 1800 / 11685, 0.30
def medidas(y, p):
    o = np.argsort(-p); k1, k2 = round(TOPO * len(p)), round(AMPLA * len(p))
    return {"saidas_topo": y[o[:k1]].sum(), "pct_saidas_topo": y[o[:k1]].sum() / y.sum(), "recall_30": y[o[:k2]].sum() / y.sum(), "auc": roc_auc_score(y, p)}
X, y = prepara(tr), tr.saida_B.to_numpy()
linhas = []
for sorteio in [42, 7, 2026]:
    for parte, (a, b) in enumerate(StratifiedGroupKFold(5, shuffle=True, random_state=sorteio).split(X, y, tr.user_id)):
        for nome, mk in CANDIDATOS.items():
            p = Pipeline([("preparo", preparo()), ("modelo", mk())]).fit(X.iloc[a], y[a]).predict_proba(X.iloc[b])[:, 1]
            linhas.append({"sorteio": sorteio, "parte": parte, "candidato": nome, **medidas(y[b], p)})
    print("sorteio", sorteio, "feito", flush=True)
v = pd.DataFrame(linhas); v.to_csv(OUT / "escolha_modelo_partes.csv", index=False)
A = list(CANDIDATOS)[0]
ref = v[v.candidato == A].set_index(["sorteio", "parte"])
res = []
for nome in CANDIDATOS:
    c = v[v.candidato == nome].set_index(["sorteio", "parte"])
    lin = {"candidato": nome, "saidas_topo": c.saidas_topo.mean(), "pct_saidas_topo": c.pct_saidas_topo.mean(), "recall_30": c.recall_30.mean(), "auc": c.auc.mean()}
    for m in ["pct_saidas_topo", "recall_30", "auc"]:
        d = c[m] - ref[m]; lin[f"ganho_{m}"] = d.mean(); lin[f"margem_{m}"] = d.std() / np.sqrt(len(d)); lin[f"vence_{m}"] = int((d > 0).sum())
    res.append(lin)
r = pd.DataFrame(res).set_index("candidato")
pd.set_option("display.width", 250)
print("\nmédia nas 15 partes (topo = 15,4% de cada parte):")
print(r[["saidas_topo", "pct_saidas_topo", "recall_30", "auc"]].round(4).to_string())
print("\nganho pareado contra o A (margem = desvio / raiz de 15):")
print(r[[c for c in r if c.startswith(("ganho", "margem", "vence"))]].round(4).to_string())
passa = r[(r.ganho_pct_saidas_topo > 2 * r.margem_pct_saidas_topo) & (r.ganho_recall_30 > -2 * r.margem_recall_30) & (r.index != A)]
venc = passa.ganho_pct_saidas_topo.idxmax() if len(passa) else A
print("\npassam na regra:", list(passa.index) or "nenhum", "| escolhido:", venc)
# confirmação no teste de 31/07
Xte, yt = prepara(te), te.saida_B.to_numpy()
cam = pd.read_parquet(P / "campanha_limpa.parquet", columns=["user_id", "grupo"]).set_index("user_id").grupo
ctl = te.user_id.map(cam).eq("controle").to_numpy()
pt = {}
for nome, mk in CANDIDATOS.items():
    pt[nome] = Pipeline([("preparo", preparo()), ("modelo", mk())]).fit(X, y).predict_proba(Xte)[:, 1]
    o = np.argsort(-pt[nome])
    print(f"teste 31/07 | {nome}: lista 1.800 {yt[o[:1800]].sum()} | recall 30% {yt[o[:round(.3 * len(yt))]].sum() / yt.sum():.3f} | AUC {roc_auc_score(yt, pt[nome]):.4f} | controle {roc_auc_score(yt[ctl], pt[nome][ctl]):.4f}")
pd.DataFrame(pt).assign(user_id=te.user_id.to_numpy(), saida_B=yt).to_parquet(OUT / "escolha_modelo_notas_teste.parquet")
if venc != A:
    rng = np.random.default_rng(SEED); d1, d2 = [], []
    for _ in range(1000):
        i = rng.integers(0, len(yt), len(yt)); yy = yt[i]
        for pp, dd, k in [(pt, d1, 1800), (pt, d2, round(.3 * len(yt)))]:
            dd.append(yy[np.argsort(-pp[venc][i])[:k]].sum() - yy[np.argsort(-pp[A][i])[:k]].sum())
    print(f"bootstrap pareado no teste, {venc} − A: lista 1.800 {np.mean(d1):+.1f} [{np.percentile(d1, 2.5):+.0f}, {np.percentile(d1, 97.5):+.0f}] | "
          f"saídas na lista de 30% {np.mean(d2):+.1f} [{np.percentile(d2, 2.5):+.0f}, {np.percentile(d2, 97.5):+.0f}]")
