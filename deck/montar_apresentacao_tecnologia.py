"""Apresentação executiva de Tecnologia da parte 2 (modelo e app), 3 páginas de 1440 x 810 px.

Os números saem dos arquivos de saidas/ e são conferidos aqui contra os valores citados no
slide 4 e no decisoes.md; se algum mudar, o script para antes de gravar.

Rodar da raiz do repositório:
    python deck/montar_apresentacao_tecnologia.py
Saída: deck/apresentacao_tecnologia.html. O PDF sai do Chrome headless:
    chrome --headless=new --print-to-pdf=deck/apresentacao_tecnologia.pdf --no-pdf-header-footer deck/apresentacao_tecnologia.html
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
SAIDAS = RAIZ / "saidas"
DESTINO = RAIZ / "deck" / "apresentacao_tecnologia.html"


def br(x, casas=0):
    """Número no formato brasileiro: 1.800 e 0,69."""
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


# ---------- números ----------
curva = pd.read_csv(SAIDAS / "limiar_curva_teste.csv", encoding="utf-8-sig")
comp = pd.read_csv(SAIDAS / "modelo_comparacao.csv").set_index("modelo")
imp = pd.read_csv(SAIDAS / "modelo_importancia_variaveis.csv", index_col=0)["random_forest"]
base = pd.read_csv(SAIDAS / "modelo_base_resumo.csv").set_index("foto")
msgs = pd.read_csv(SAIDAS / "app_20_mensagens.csv")

TESTE_CONTAS = int(base.loc["31jul", "contas"])          # 11.685 assinantes com renovação ligada em 31/07
TESTE_SAIDAS = int(base.loc["31jul", "saidas_B"])        # 1.468 saídas em 60 dias
assert (TESTE_CONTAS, TESTE_SAIDAS) == (11_685, 1_468)

NOMES = {"modelo": "modelo", "regra simples (mais dias sem treinar)": "regra", "sorteio": "sorteio"}
curva["quem"] = curva["lista"].map(NOMES)
curva["saidas_achadas"] = (curva["recall"] * TESTE_SAIDAS).round().astype(int)


def ponto(quem, tamanho):
    return curva[(curva.quem == quem) & (curva.tamanho == tamanho)].iloc[0]


m300, m1800 = ponto("modelo", 300), ponto("modelo", 1800)
r1800, s1800 = ponto("regra", 1800), ponto("sorteio", 1800)
VP = int(m1800.saidas)                      # na lista e saiu
FP = 1800 - VP                              # na lista e não saiu
FN = TESTE_SAIDAS - VP                      # fora da lista e saiu
VN = TESTE_CONTAS - 1800 - FN               # fora da lista e não saiu
assert (VP, int(r1800.saidas), int(s1800.saidas)) == (470, 259, 192), "o slide 4 cita 470 contra 259"
assert round(m300.precisao, 3) == 0.453 and round(m300.recall, 3) == 0.093
assert round(m1800.precisao, 3) == 0.261 and round(m1800.recall, 3) == 0.320

rf = comp.loc["v2 Random Forest"]
AUC = rf.AUC_teste
AUC_LOG = comp.loc["v2 Regressão logística", "AUC_teste"]
AUC_SEM_ANUNCIO = comp.loc["v2 Random Forest sem o anúncio", "AUC_teste"]
AUC_SEM_CONQUISTA = comp.loc["v2 Random Forest sem a conquista", "AUC_teste"]
assert (AUC, AUC_LOG, AUC_SEM_ANUNCIO, AUC_SEM_CONQUISTA) == (0.692, 0.668, 0.662, 0.649)
TAXA_TESTE = rf.saida_real
assert round(TAXA_TESTE, 3) == 0.126

assert len(imp) == 29
NAO_AJUDAM = int((imp <= 0).sum())
ROTULO = {
    "faixa_evento_feed": "Evento anunciado no feed, com data",
    "faixa_conquista": "Post de conquista nos últimos 90 dias",
    "faixa_evento": "Data do evento escrita no cadastro",
    "meses_de_casa": "Tempo de casa",
    "dias_sem_treinar": "Dias sem treinar",
    "objetivo_categoria": "Objetivo declarado no cadastro",
    "treinos_7d": "Treinos nos últimos 7 dias",
    "fez_trial": "Fez o período de teste",
}
top = imp.sort_values(ascending=False).head(len(ROTULO))
assert list(top.index) == list(ROTULO), "a ordem da importância mudou"
PLANO = imp["plano"]
assert PLANO == imp.min()

assert len(msgs) == 20 and msgs.passou_nas_checagens.all() and (msgs.leitura_humana == "ok").all()
assert (msgs.tentativas == 1).all()
TOK_IN, TOK_OUT = msgs.tokens_entrada.mean(), msgs.tokens_saida.mean()
CUSTO_MSG = msgs.custo_dolar.mean()
# Mensagens por mês na lista de 30/09, sem o controle (regras_mensagem.mensagens_por_mes; slide 5):
# CS 270 e WhatsApp 1.350; push e e-mail para os dois níveis pagos e para os 1.754 só do nível 2.
POR_CANAL = {"cs": 270, "whatsapp": 1_350, "push": 3_374, "email": 3_374}
MSG_MES = sum(POR_CANAL.values())
assert MSG_MES == 8_368
CUSTO_MES = sum(msgs[msgs.canal == c].custo_dolar.mean() * n for c, n in POR_CANAL.items())
assert round(CUSTO_MES, 2) == 5.58

# ---------- gráfico 1: saídas achadas por tamanho da lista ----------
W, H, ML, MR, MT, MB = 700, 360, 54, 106, 14, 44
XMAX, YMAX = 4000, 800
c = curva[curva.tamanho <= XMAX]


def px(t):
    return ML + t / XMAX * (W - ML - MR)


def py(v):
    return MT + (1 - v / YMAX) * (H - MT - MB)


COR = {"modelo": "#c8372d", "regra": "#1b2333", "sorteio": "#7d838d"}
ESPESSURA = {"modelo": 3, "regra": 2, "sorteio": 2}
NOME_LINHA = {"modelo": "Modelo", "regra": "Regra simples", "sorteio": "Sorteio"}
svg = [f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Inter" font-size="13">']
for v in range(0, YMAX + 1, 200):
    svg.append(f'<line x1="{ML}" x2="{W - MR}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="#e3dfd8" stroke-width="1"/>')
    svg.append(f'<text x="{ML - 8}" y="{py(v) + 4:.1f}" text-anchor="end" fill="#4d5565">{br(v)}</text>')
for t in range(0, XMAX + 1, 1000):
    svg.append(f'<text x="{px(t):.1f}" y="{H - MB + 20}" text-anchor="middle" fill="#4d5565">{br(t)}</text>')
svg.append(f'<text x="{(ML + W - MR) / 2:.0f}" y="{H - 6}" text-anchor="middle" fill="#4d5565">Pessoas na lista (as de nota mais alta primeiro)</text>')
for t, nome in [(300, "CS"), (1800, "CS + WhatsApp")]:
    svg.append(f'<line x1="{px(t):.1f}" x2="{px(t):.1f}" y1="{MT}" y2="{H - MB}" stroke="#b9b4ab" stroke-width="1" stroke-dasharray="3 3"/>')
    svg.append(f'<text x="{px(t) + 5:.1f}" y="{MT + 12}" fill="#4d5565" font-size="12">{nome}</text>')
for quem in ["sorteio", "regra", "modelo"]:
    d = c[c.quem == quem].sort_values("tamanho")
    pts = [(px(0), py(0))] + [(px(t), py(v)) for t, v in zip(d.tamanho, d.saidas_achadas)]
    caminho = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    svg.append(f'<path d="{caminho}" fill="none" stroke="{COR[quem]}" stroke-width="{ESPESSURA[quem]}" stroke-linejoin="round"/>')
    fim = d.iloc[-1]
    svg.append(f'<text x="{px(fim.tamanho) + 8:.1f}" y="{py(fim.saidas_achadas) + 4:.1f}" fill="#1b2333" font-weight="{600 if quem == "modelo" else 400}">{NOME_LINHA[quem]}</text>')
for quem, p in [("modelo", m1800), ("regra", r1800), ("sorteio", s1800)]:
    x, y = px(1800), py(p.saidas_achadas)
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{COR[quem]}" stroke="#f6f5f1" stroke-width="2"/>')
    dy = 20 if quem == "sorteio" else -8
    svg.append(f'<text x="{x - 9:.1f}" y="{y + dy:.1f}" text-anchor="end" fill="#1b2333" font-family="Space Grotesk" font-weight="600" font-size="15">{br(p.saidas_achadas)}</text>')
svg.append("</svg>")
GRAFICO_CURVA = "\n".join(svg)

# ---------- gráfico 2: o que pesa ----------
LB, BW, LH = 300, 330, 34
escala = BW / top.max()
barras = [f'<svg width="{LB + BW + 70}" height="{LH * len(top) + 4}" font-family="Inter" font-size="14">']
for i, (var, val) in enumerate(top.items()):
    y = i * LH
    larg = max(val * escala, 2)
    barras.append(f'<text x="{LB - 12}" y="{y + 20}" text-anchor="end" fill="#1b2333">{ROTULO[var]}</text>')
    barras.append(f'<path d="M{LB},{y + 7} h{larg - 4:.1f} a4,4 0 0 1 4,4 v10 a4,4 0 0 1 -4,4 h-{larg - 4:.1f} z" fill="{"#c8372d" if i < 3 else "#1b2333"}"/>')
    barras.append(f'<text x="{LB + larg + 8:.1f}" y="{y + 20}" fill="#1b2333" font-family="Space Grotesk" font-weight="500">{br(val, 3)}</text>')
barras.append("</svg>")
GRAFICO_PESO = "\n".join(barras)

# ---------- página ----------
CSS = """
@page{size:1440px 810px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#f6f5f1;color:#1b2333;font-family:Inter,sans-serif}
.s{position:relative;width:1440px;height:810px;padding:0 96px;break-after:page;overflow:hidden}
.eyebrow{position:absolute;left:96px;top:52px;font-size:15px;letter-spacing:2.4px;color:#c8372d;font-weight:600}
h1{position:absolute;left:96px;top:82px;width:1250px;font-family:"Space Grotesk";font-weight:600;font-size:34px;line-height:42px;letter-spacing:-.3px}
.foot{position:absolute;left:96px;bottom:28px;width:1248px;font-size:12.5px;line-height:17px;color:#4d5565}
.box{border-top:1.5px solid #d6d2cb;padding-top:10px}
.box h3{font-size:13.5px;letter-spacing:2.2px;color:#c8372d;font-weight:600;margin-bottom:7px}
.box p,.box li{font-size:14.5px;line-height:20.5px;color:#2b3242}
.box ul{padding-left:16px;display:grid;gap:5px}
.small{font-size:12.5px;line-height:17px;color:#4d5565}
.cap{font-size:13.5px;color:#4d5565;margin-bottom:6px}
table{border-collapse:collapse;width:100%}
th{font-size:12.5px;font-weight:500;color:#4d5565;text-align:left;padding:0 8px 6px 0;border-bottom:1.5px solid #d6d2cb;vertical-align:bottom}
td{font-size:14.5px;line-height:19px;padding:6px 8px 6px 0;border-bottom:1.5px solid #e3dfd8;vertical-align:top}
td.n{font-family:"Space Grotesk";font-size:18px;font-weight:500;white-space:nowrap}
.mc{display:grid;grid-template-columns:110px 1fr 1fr;gap:4px;font-size:13px}
.mc div{padding:7px 9px}
.mc .h{color:#4d5565;font-size:12.5px;padding:2px 9px}
.mc .c{background:#fff;border:1.5px solid #e3dfd8;border-radius:8px}
.mc .c b{display:block;font-family:"Space Grotesk";font-size:21px;font-weight:600;color:#1b2333}
.mc .c.acerto b{color:#c8372d}
.big{font-family:"Space Grotesk";font-size:30px;font-weight:600;line-height:34px}
.passo{display:grid;grid-template-columns:34px 1fr;gap:10px;padding:9px 0;border-bottom:1.5px solid #e3dfd8}
.passo .k{font-family:"Space Grotesk";font-weight:600;font-size:22px;color:#c8372d;line-height:24px}
.passo b{font-size:15px}
.passo p{font-size:13.5px;line-height:19px;color:#2b3242;margin-top:2px}
.shot{width:100%;border:1.5px solid #e3dfd8;border-radius:10px;background:#fff}
"""

FONTE_DADOS = ("Saída = encerrar a assinatura ou chegar ao fim de 60 dias com a renovação desligada, entre quem "
               "assinava com a renovação ligada na data da foto.")

p1 = f"""
<div class="s">
<div class="eyebrow">TECNOLOGIA · PARTE 2 · 1 DE 3 · O MODELO</div>
<h1>Com 1.800 contatos, o modelo encontra {VP} saídas, 81% a mais que a regra simples “quem está há mais dias sem treinar”. Ainda deixa passar 2 de cada 3</h1>

<div style="position:absolute;left:96px;top:186px;width:700px">
  <p class="cap">Saídas encontradas no teste de 31/07, conforme o tamanho da lista ({br(TESTE_SAIDAS)} saídas entre {br(TESTE_CONTAS)} assinantes)</p>
  {GRAFICO_CURVA}
</div>

<div style="position:absolute;left:850px;top:186px;width:494px">
  <div class="box"><h3>ACERTOS E ERROS NA LISTA DE 1.800</h3>
    <div class="mc">
      <div class="h"></div><div class="h">Saiu</div><div class="h">Não saiu</div>
      <div class="h" style="padding-top:12px">Na lista</div>
      <div class="c acerto"><b>{br(VP)}</b>{br(m1800.precisao * 100, 1)}% da lista</div>
      <div class="c"><b>{br(FP)}</b>contatados que não saíram</div>
      <div class="h" style="padding-top:12px">Fora da lista</div>
      <div class="c"><b>{br(FN)}</b>{br(FN / TESTE_SAIDAS * 100)}% das saídas escapam</div>
      <div class="c"><b>{br(VN)}</b>ficaram sem contato</div>
    </div>
    <p class="small" style="margin-top:7px">Uma lista sorteada, também sem Inativos e Esfriando, acerta {br(s1800.precisao * 100, 1)}%; a do modelo acerta {br(m1800.precisao / s1800.precisao, 1)} vezes isso. Na base toda, {br(TAXA_TESTE * 100, 1)}% saem.</p>
  </div>
  <div class="box" style="margin-top:16px"><h3>O CORTE: PRECISÃO NO CARO, RECALL NO BARATO</h3>
    <table>
      <tr><th>Nível (custo por contato)</th><th>Pessoas</th><th>Saem de fato</th><th>Saídas que pega</th></tr>
      <tr><td>CS (R$ 18)</td><td class="n">300</td><td class="n">{br(m300.precisao * 100, 1)}%</td><td class="n">{br(m300.recall * 100, 1)}%</td></tr>
      <tr><td>+ WhatsApp (R$ 0,40)</td><td class="n">1.800</td><td class="n">{br(m1800.precisao * 100, 1)}%</td><td class="n">{br(m1800.recall * 100, 1)}%</td></tr>
      <tr><td>Push e e-mail (R$ 0,01)</td><td class="n">30%</td><td class="n">19,1%</td><td class="n">45,6%</td></tr>
    </table>
    <p class="small" style="margin-top:7px">O corte é o tamanho da lista que a operação aguenta: a nota 0,25 sugerida em aula marcaria 2.250 pessoas em 30/09, 450 além do teto. Nos Recém-chegados, o desafio custa quase nada, e a lista de 30% pega 74,0% das saídas.</p>
  </div>
</div>

<div style="position:absolute;left:96px;top:600px;width:700px" class="box">
  <h3>QUANTO ELE SEPARA</h3>
  <p>AUC de <b>{br(AUC, 2)}</b> no teste (regressão logística de referência: {br(AUC_LOG, 2)}; acaso: 0,50). Na validação cruzada, 0,76: o teste é um mês depois do treino, e a queda mostra que o comportamento muda de um mês para o outro. Por isso a nota é refeita todo mês.</p>
</div>

<div class="foot">Random Forest com 29 variáveis, treinado nas fotos de 31/03, 30/04 e 31/05 e testado em 31/07, com pessoas e meses que ele não viu. Listas sem Inativos e Esfriando, como no plano. {FONTE_DADOS} Fontes: notebook 59 (modelo e AUC) e notebook 60, seções 2 a 5 (listas, níveis e Recém-chegados); custos do slide 5.</div>
</div>
"""

p2 = f"""
<div class="s">
<div class="eyebrow">TECNOLOGIA · PARTE 2 · 2 DE 3 · O QUE O MODELO OLHA E ONDE ERRA</div>
<h1>O que mais pesa é o sinal de que a pessoa tem um evento: quem anuncia uma prova ou posta uma conquista tende a sair logo depois dela</h1>

<div style="position:absolute;left:96px;top:186px;width:720px">
  <p class="cap">Quanto a AUC do teste cai quando a variável é embaralhada (as 8 que mais pesam, de 29)</p>
  {GRAFICO_PESO}
  <p class="small" style="margin-top:10px;width:680px">As três primeiras foram criadas nesta parte, a partir de texto livre, com regras escritas e amostras conferidas à mão. Sem o anúncio no feed, a AUC do teste cai de {br(AUC, 3)} para {br(AUC_SEM_ANUNCIO, 3)}; sem a conquista, para {br(AUC_SEM_CONQUISTA, 3)}. {NAO_AJUDAM} das 29 variáveis não ajudam no teste. A que mais atrapalha é o plano ({br(PLANO, 3)}), embora o mensal saia três vezes mais que o anual: fica como ponto a testar na próxima versão.</p>
</div>

<div style="position:absolute;left:870px;top:186px;width:474px;display:grid;gap:16px">
  <div class="box"><h3>O PONTO CEGO QUE ACHAMOS</h3>
    <p><span class="big">722</span> das {br(TESTE_SAIDAS)} saídas do teste eram de quem treinou nos 3 dias antes de sair: gente que não esfriou. Na pesquisa de saída, esse grupo diz “objetivo cumprido” (33%) ou cita uma prova, um casamento, uma viagem.</p>
  </div>
  <div class="box"><h3>O QUE FIZEMOS</h3>
    <p>Lemos a data do evento no cadastro (“dia 7/01”, “daqui 13 semanas”) e no feed, e os posts de conquista (“medalha no peito”). Quem tem evento nos próximos 30 dias sai 42%, contra 11,5% de quem não informou.</p>
  </div>
  <div class="box"><h3>O QUE AINDA ESCAPA</h3>
    <ul>
      <li>Quem não escreve nem posta nada sobre o evento: o modelo não tem como ver.</li>
      <li>O sinal do evento enfraquece de foto em foto (de 42,9% para 24,3% de saída), e por isso o modelo é retreinado.</li>
      <li>Inativos e Esfriando têm nota, mas saem da lista por regra: na campanha de agosto, o contato elevou a saída deles.</li>
    </ul>
  </div>
</div>

<div class="foot">Importância por permutação no teste de 31/07 (queda da AUC, 5 repetições). 722 saídas: teste de qualidade v1, 08/12. Saída por faixa do evento: teste de 31/07 (162 contas com evento nos próximos 30 dias, 9.675 sem data). {FONTE_DADOS} Fontes: notebook 59 (importância e modelos sem cada variável), notebook 58 (faixas), src/evento.py, src/evento_feed.py e src/conquista.py; decisões de 08/12 e 12/12 no decisoes.md.</div>
</div>
"""

p3 = f"""
<div class="s">
<div class="eyebrow">TECNOLOGIA · PARTE 2 · 3 DE 3 · O APLICATIVO</div>
<h1>O app liga as duas partes: o modelo dá a nota na hora, a regra decide quem recebe e a IA escreve a mensagem, que é conferida antes de sair</h1>

<div style="position:absolute;left:96px;top:180px;width:640px">
  <div class="passo"><div class="k">1</div><div><b>Nota na hora.</b><p>O app carrega o modelo e calcula a nota do assinante escolhido. Não lê uma lista pronta.</p></div></div>
  <div class="passo"><div class="k">2</div><div><b>Recebe contato? Por quê?</b><p>Inativos e Esfriando ficam fora; o nível sai da posição na lista (CS, WhatsApp, push e e-mail); 10% de cada nível são controle. Quem não recebe vê o motivo, e a IA não é chamada.</p></div></div>
  <div class="passo"><div class="k">3</div><div><b>O que a IA recebe.</b><p>Segmento, canal, oferta, nota de risco, treino mais comum, frequência, dias sem treinar e objetivo. Sem nome nem código. A nota entra no pedido e nunca no texto.</p></div></div>
  <div class="passo"><div class="k">4</div><div><b>O Gemini 3.5 Flash-Lite escreve.</b><p>Instruções fixas com o tom, o que não dizer e exemplos aprovados.</p></div></div>
  <div class="passo" style="border-bottom:none"><div class="k">5</div><div><b>Conferência.</b><p>Até 10 checagens automáticas: tamanho, termos proibidos, valor da nota, dados de uso, frases de propaganda, oferta, canal e acentos. Se uma falhar, a IA tenta de novo. Depois, uma pessoa lê.</p></div></div>
</div>

<div style="position:absolute;left:810px;top:182px;width:534px">
  <p class="cap">Recém-chegado, risco alto, WhatsApp: a mensagem e a conferência na tela do app</p>
  <img class="shot" src="img/app_mensagem_conferida.png">
</div>

<div style="position:absolute;left:96px;top:600px;width:1248px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:28px">
  <div class="box"><h3>A REVISÃO HUMANA MUDOU A REGRA</h3>
    <p>Rodada 1: 17 de 20 passaram nas checagens; 16 foram aprovadas na leitura, que criou uma regra: não dizer à pessoa quantas vezes nem onde ela treina. Rodada 2: <b>20 de 20</b> passaram de primeira e foram aprovadas.</p></div>
  <div class="box"><h3>CUSTO</h3>
    <p>Cerca de {br(TOK_IN, 0)} tokens de entrada e {br(TOK_OUT, 0)} de saída por mensagem: US$ {br(CUSTO_MSG, 4)}. As {br(MSG_MES)} mensagens de um mês custam cerca de <b>US$ {br(CUSTO_MES, 2)}</b> no nível pago (o grupo usou o gratuito). O ROI do Board Deck usa US$ 7,27, da primeira rodada, o valor mais conservador.</p></div>
  <div class="box"><h3>COMO RODAR</h3>
    <p>Do repositório, sem publicar nada: <span style="font-family:monospace;font-size:13px">streamlit run app/app.py</span>. A nota também sai por API (FastAPI) e há 83 testes automáticos, nenhum chamando a IA. Passo a passo no README.</p></div>
</div>

<div class="foot">Mensagens: saidas/app_20_mensagens.csv (rodada final de 18/12, 5 por canal) e as duas revisões em saidas/. Custo pelo preço do nível pago do Gemini 3.5 Flash-Lite; mensagens por mês pela lista de 30/09, sem o controle. Código: app/, src/nota_risco.py, src/regras_mensagem.py e src/mensagem_ia.py; regras da mensagem v4 do grupo.</div>
</div>
"""

HTML = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<!-- Gerado por deck/montar_apresentacao_tecnologia.py: edite o script, não este arquivo. -->
<title>Vitaliza · Tecnologia · parte 2</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
{p1}{p2}{p3}
</body></html>
"""
DESTINO.write_text(HTML, encoding="utf-8")
print(f"Gravado {DESTINO.relative_to(RAIZ)}. Matriz na lista de 1.800: {VP} / {FP} / {FN} / {VN}. "
      f"Variáveis que não ajudam: {NAO_AJUDAM}. Custo por mês: US$ {CUSTO_MES:.2f}.")
