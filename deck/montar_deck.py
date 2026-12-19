"""Junta os slides do Board Deck da parte 2 num PDF só e confere números entre os slides.

Cada dono mantém o próprio HTML (slides 1, 2 e 6: João; 3 e 5: Luca; 4: Fernanda).
O script imprime cada HTML com o Chrome headless, pega as páginas certas e junta na ordem
do deck. Se só a imagem PNG do slide está no repositório, a imagem entra como página.
Se não há nem HTML nem imagem, entra uma página "FALTA" no lugar.

Rodar da raiz do repositório:
    python deck/montar_deck.py

Saída: deck/board_deck_grupo11.pdf. Precisa do Chrome e do pacote pypdf.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter

RAIZ = Path(__file__).resolve().parent.parent
DECK = RAIZ / "deck"
SAIDA = DECK / "board_deck_grupo11.pdf"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# (nome no deck, arquivo HTML, página dentro do PDF desse arquivo, começando em 0)
# Ajustar os nomes dos slides 3 e 5 quando o Luca subir os arquivos.
ORDEM = [
    ("Slide 1", "board_slides_1_2_6.html", 0),
    ("Slide 2", "board_slides_1_2_6.html", 1),
    ("Slide 3", "slide3_apostas.html", 0),
    ("Slide 4", "slide4_recomendacao.html", 0),
    ("Slide 5", "slide5_roi.html", 0),
    ("Slide 6", "board_slides_1_2_6.html", 2),
    ("Anexo do slide 4 (três clientes)", "slide4_recomendacao.html", 1),
]
ANEXOS_A4 = ["anexo_a_diario_decisoes.html", "anexo_b_uso_de_ia.html"]

# Números que já foram corrigidos e não podem voltar a aparecer, com o valor certo.
NAO_PODE = {
    "17,2%": "nota média do modelo v2 é 17,4% (notebook 59, com a conquista)",
    "14,2%": "Esfriando sem contato é 14,3% nos slides (notebook 57, seção 2)",
    "Sete riscos": "o slide 6 tem quatro riscos",
    "540 saídas": "sem Inativos e Esfriando, o modelo pega 470 e a regra 259 (notebook 60, seção 2)",
    "24,8": "risco de contatar quem não devia é R$ 24,7 mil (planilha do ROI, aba Riscos em R$)",
    "3,7 a 11,7": "risco do modelo envelhecer é R$ 7,4 a 13,8 mil (planilha do ROI)",
    "169 dos 494": "188 dos 494 Inativos teriam nota para entrar (notebook 60, seção 5)",
    "R$ 53": "nível só de push e e-mail custa R$ 35 por mês (planilha do ROI, com o custo de IA medido)",
    "359%": "ROI base é 363% com o custo de IA medido (planilha do ROI de 18/12)",
    "R$ 5.517": "custo total é R$ 5.475 com o custo de IA medido (planilha do ROI de 18/12)",
}


def imprimir(html: Path, destino: Path) -> None:
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
         "--virtual-time-budget=5000", f"--print-to-pdf={destino}", html.as_uri()],
        check=True, capture_output=True,
    )


def pagina_falta(nome: str, destino: Path) -> None:
    html = destino.with_suffix(".html")
    html.write_text(
        "<!doctype html><meta charset='utf-8'><style>@page{size:1440px 810px;margin:0}"
        "body{margin:0;width:1440px;height:810px;display:flex;align-items:center;"
        "justify-content:center;font:600 40px sans-serif;color:#c8372d;background:#fde9e7}"
        f"</style><body>FALTA: {nome}</body>", encoding="utf-8")
    imprimir(html, destino)


def pagina_imagem(png: Path, destino: Path) -> None:
    """Plano B: quando só a imagem do slide está no repositório, a imagem vira a página."""
    html = destino.with_suffix(".html")
    html.write_text(
        "<!doctype html><meta charset='utf-8'><style>@page{size:1440px 810px;margin:0}"
        "body{margin:0}img{display:block;width:1440px;height:810px}</style>"
        f"<img src='{png.as_uri()}'>", encoding="utf-8")
    imprimir(html, destino)


def main() -> int:
    escritor = PdfWriter()
    faltando = []
    imagens = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        cache = {}
        for nome, arquivo, pagina in ORDEM:
            html = DECK / arquivo
            png = next((p for p in (DECK / f"{arquivo}.png", html.with_suffix(".png")) if p.exists()), None)
            if not html.exists() and png is not None:
                imagens.append(f"{nome} ({png.name})")
                pdf = tmp / f"imagem_{len(imagens)}.pdf"
                pagina_imagem(png, pdf)
                escritor.add_page(PdfReader(pdf).pages[0])
                continue
            if not html.exists():
                faltando.append(f"{nome} ({arquivo})")
                pdf = tmp / f"falta_{len(faltando)}.pdf"
                pagina_falta(nome, pdf)
                escritor.add_page(PdfReader(pdf).pages[0])
                continue
            if arquivo not in cache:
                pdf = tmp / (html.stem + ".pdf")
                imprimir(html, pdf)
                cache[arquivo] = PdfReader(pdf)
            escritor.add_page(cache[arquivo].pages[pagina])
        for arquivo in ANEXOS_A4:
            html = DECK / arquivo
            if not html.exists():
                faltando.append(arquivo)
                continue
            pdf = tmp / (html.stem + ".pdf")
            imprimir(html, pdf)
            for p in PdfReader(pdf).pages:
                escritor.add_page(p)
        with open(SAIDA, "wb") as f:
            escritor.write(f)

    leitor = PdfReader(SAIDA)
    print(f"{SAIDA.relative_to(RAIZ)}: {len(leitor.pages)} páginas")
    for item in faltando:
        print(f"  FALTA: {item}")
    for item in imagens:
        print(f"  SÓ A IMAGEM (sem o HTML, o texto não é conferido): {item}")

    problemas = 0
    for i, p in enumerate(leitor.pages, start=1):
        texto = re.sub(r"\s+", " ", p.extract_text() or "")
        for errado, certo in NAO_PODE.items():
            if errado in texto:
                problemas += 1
                print(f"  página {i}: aparece '{errado}', mas {certo}")
    print("Conferência dos números: " + ("ok" if problemas == 0 else f"{problemas} problema(s)"))
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
