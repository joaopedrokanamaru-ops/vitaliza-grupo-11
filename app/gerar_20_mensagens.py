"""Rodada das 20 mensagens para leitura humana (seção 7 das regras): 5 por canal.

Sem --confirmo, só mostra quem entra. Se o limite gratuito acabar no meio, o que já foi escrito fica salvo, e rodar de
novo gera só o que falta (--refazer começa do zero). Na pasta do projeto:
    python app/gerar_20_mensagens.py
    python app/gerar_20_mensagens.py --confirmo
"""
import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from src import mensagem_ia as ia  # noqa: E402
from src.nota_risco import calcula_notas, carrega_base  # noqa: E402
from src.regras_mensagem import CANAIS, NOME_CANAL, OFERTA, decide, mensagens_por_mes, monta_lista, variaveis_do_prompt  # noqa: E402

FIXOS = {"cs": ["u_4cdea624"], "whatsapp": ["u_8bd9b831"], "push": ["u_8bd9b831", "u_0f1e4105"], "email": ["u_8bd9b831", "u_0f1e4105"]}
SAIDA = RAIZ / "saidas" / "app_20_mensagens.csv"
PAUSA = 7   # segundos entre pedidos, por causa do limite por minuto do nível gratuito


def escolhe(lista, por_canal=5):
    """Os assinantes da demonstração e, para completar, sorteados (semente fixa) que podem receber pelo canal."""
    pares = []
    recebe = lista[[decide(p)["recebe"] for p in lista.to_dict("records")]]
    for canal in NOME_CANAL:
        pode = recebe[recebe.nivel.map(lambda n: canal in CANAIS[n])]
        resto = pode[~pode.user_id.isin(FIXOS[canal])].sample(por_canal - len(FIXOS[canal]), random_state=42)
        pares += [(u, canal) for u in FIXOS[canal] + resto.user_id.tolist()]
    return pares


def gera_com_espera(v, modelo):
    """Se bater no limite por minuto ou o Gemini estiver cheio, espera um minuto e tenta mais uma vez."""
    try:
        return ia.gera_mensagem(v, modelo)
    except ia.LimiteDaIA as e:
        print(f"  {e} Esperando 60 segundos.")
        time.sleep(60)
        return ia.gera_mensagem(v, modelo)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--modelo", choices=list(ia.PRECO), default=ia.MODELO_PADRAO)
    a.add_argument("--confirmo", action="store_true", help="chama a IA")
    a.add_argument("--refazer", action="store_true", help="descarta as mensagens já salvas")
    a = a.parse_args()
    base = carrega_base()
    lista = monta_lista(base, calcula_notas(base))
    pessoas = {p["user_id"]: p for p in lista.to_dict("records")}
    pares = [(u, c, variaveis_do_prompt(pessoas[u], c)) for u, c in escolhe(lista)]
    teto = sum(ia.custo_maximo(a.modelo, v) for _, _, v in pares)
    print(f"{len(pares)} mensagens com {ia.NOME_MODELO[a.modelo]}; no nível pago, custariam no máximo US$ {teto:.2f}")
    if not a.confirmo:
        for u, c, v in pares:
            print(f"  {c:9} {u}  {v['segmento']}, {v['treino_mais_comum']}")
        return print("A IA não foi chamada. Para gerar, rode de novo com --confirmo.")
    linhas = []
    if SAIDA.exists() and not a.refazer:
        antes = pd.read_csv(SAIDA, encoding="utf-8-sig", keep_default_na=False)
        linhas = antes[antes.modelo == a.modelo].to_dict("records")
    prontas = {(r["user_id"], r["canal"]) for r in linhas}
    for u, c, v in [p for p in pares if (p[0], p[1]) not in prontas]:
        try:
            m = gera_com_espera(v, a.modelo)
        except ia.LimiteDaIA as e:
            print(f"  {c} {u}: {e}")
            break
        except ia.ErroDaIA as e:
            print(f"  {c} {u}: {e}")
            continue
        falhas = [f"{n} ({d})" for n, ok, d in m["conferencia"] if not ok]
        linhas.append({"canal": c, "user_id": u, "segmento": v["segmento"], "assunto": m["resposta"]["assunto"], "texto": m["resposta"]["texto"],
                       "passou_nas_checagens": not falhas, "falhas": "; ".join(falhas), "tokens_entrada": m["tokens_entrada"],
                       "tokens_saida": m["tokens_saida"], "custo_dolar": m["custo_dolar"], "tentativas": m["tentativas"], "modelo": a.modelo,
                       "leitura_humana": ""})
        pd.DataFrame(linhas).to_csv(SAIDA, index=False, encoding="utf-8-sig")
        print(f"  {len(linhas)} de {len(pares)}: {c} {u}, {'passou' if not falhas else 'NÃO passou: ' + '; '.join(falhas)}")
        time.sleep(PAUSA)
    if not linhas:
        return print("Nenhuma mensagem foi gerada.")
    t = pd.DataFrame(linhas)
    if len(t) < len(pares):
        return print(f"{len(t)} de {len(pares)} prontas e salvas. Rode de novo com --confirmo para gerar as que faltam.")
    exemplos = {f"{r['user_id']}|{r['canal']}": {"enviar": True, "canal": r["canal"], "assunto": r["assunto"], "texto": r["texto"], "oferta": OFERTA[r["segmento"]]}
                for r in linhas if str(r["passou_nas_checagens"]) == "True"}
    ia.EXEMPLOS.write_text(json.dumps({"origem": f"Geradas pelo {ia.NOME_MODELO[a.modelo]} na rodada de 20 mensagens.", "mensagens": exemplos},
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(t.groupby("canal")[["passou_nas_checagens", "tokens_entrada", "tokens_saida", "custo_dolar"]].mean().to_string())
    mes = mensagens_por_mes(lista)
    media = t.groupby("canal").custo_dolar.mean()
    print(f"custo da rodada, se fosse no nível pago: US$ {t.custo_dolar.sum():.4f}")
    if set(media.index) == set(mes):
        print(f"custo da IA no mês, no nível pago: US$ {sum(media[c] * n for c, n in mes.items()):.2f} para {sum(mes.values()):,} mensagens {mes}")
    print(f"para ler: {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
