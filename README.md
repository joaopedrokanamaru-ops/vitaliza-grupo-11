# Vitaliza · grupo 11

**Integrantes:** João Pedro Capelli Kanamaru, Luca Tavares Gerin e Fernanda Tiemi Mori

Projeto de análise de dados do case Vitaliza (MBA Inteli, Módulo 2): entender a saída de
assinantes de um app de assinatura para quem treina. Data de corte: 30/09/2026.

## Por onde começar

**Análise exploratória (código e gráficos):**
[`notebooks/analise_exploratoria.ipynb`](notebooks/analise_exploratoria.ipynb), também em
[PDF](saidas/analise_exploratoria.pdf) e [HTML](saidas/analise_exploratoria.html). Um documento só, que
limpa a base, mostra os padrões ligados à saída e monta a segmentação, conferindo cada resultado contra
os notebooks de origem.

**Roteiro dos notebooks:** [`notebooks/00_artefato_tech.ipynb`](notebooks/00_artefato_tech.ipynb) resume
a entrega em quatro partes e aponta para os notebooks onde cada conta está feita.

**Mini deck:** [`saidas/mini_deck_vitaliza_grupo11.pdf`](saidas/mini_deck_vitaliza_grupo11.pdf).

| Parte | O que responde | Notebooks |
|---|---|---|
| Limpeza | O que foi corrigido, removido ou marcado em cada arquivo | 01 a 25 e [`decisoes.md`](decisoes.md) |
| Base única | Uma linha por usuário (63.929 contas, 119 colunas) | 39 a 43 |
| Padrões de saída | Onde, quando e com que sinais os assinantes saem | 26 a 38 |
| Segmentação | Cinco segmentos, com perfil, tamanho e saída histórica | 44 a 51 |
| Mini deck | Gráficos dos slides técnicos (logaritmo, escolha do k, os quatro grupos) | 52 |

## Principais resultados

- Dos 14.059 assinantes ativos em 30/06/2026, 16,7% saíram até 30/09. Quase todas as saídas (93%)
  são por renovação desligada.
- O plano mensal sai cerca de três vezes mais que o anual: cerca de 11% contra 3% ao mês em 2026.
- Quem desliga a renovação já treinava menos: 26% tinham treinado na semana antes da saída, contra
  82% dos ativos com renovação ligada.
- Segmentação oficial (k-means com k = 4, mais um grupo por regra), nos 14.753 ativos do corte:

| Segmento | Assinantes em 30/09 | Saída em três meses (jul a set/2026) |
|---|---|---|
| Esfriando | 2.876 | 26,6% |
| Inativos em 90 dias (regra) | 754 | 25,8% |
| Recém-chegados | 2.092 | 19,0% |
| Ativos ao ar livre | 5.001 | 12,6% |
| Ativos em ambiente fechado | 4.030 | 10,4% |

A saída de cada segmento é medida em quem tinha o mesmo perfil em 30/06/2026 (notebook 51), porque
depois do corte não há dado. Limitações e ressalvas estão no fim do notebook 00.

## Pastas
- `docs/`: enunciado do case, dicionário de dados e premissas.
- `dados/brutos/`: arquivos originais do data room (somente leitura, fora do Git).
- `dados/processados/`: tabelas intermediárias geradas pelo grupo (fora do Git).
- `notebooks/`: notebooks Jupyter de análise, numerados na ordem de execução.
- `src/`: código Python reutilizável (`engajamento.py`: níveis de engajamento; `nota_risco.py`, `regras_mensagem.py` e
  `mensagem_ia.py`: o aplicativo).
- `app/`: aplicativo da parte 2 (tela, API e arquivos que ele usa).
- `testes/`: testes automáticos do aplicativo.
- `saidas/`: resultados (tabelas e gráficos).
- `deck/`: fonte dos slides (HTML; o PDF sai pelo Chrome com "imprimir em PDF").
- `docs/atas/`: decisões do grupo, com data e quem combinou o quê.

## Arquivos
- `AGENTS.md`: regras do projeto, lidas pelo agente (Claude Code ou Codex) ao começar.
- `CLAUDE.md`: aponta para o AGENTS.md.
- `docs/entregas.md`: o que foi enviado para avaliação em cada parte, com o link e a tag do código entregue.
- `decisoes.md`: registro das decisões de limpeza e de análise, com motivo, critério e linhas afetadas.
- `requirements.txt`: versões das bibliotecas Python.

## Como rodar
Os dados não vão para o GitHub. Cada integrante copia o data room para `dados/brutos/`, instala as
bibliotecas de `requirements.txt` e roda os notebooks na ordem dos números, com uma exceção: o 11 lê
`dados/processados/pagamentos_limpo.parquet`, que só o 13 grava, então rode o 13 antes do 11. A sequência
01 a 10, 12, 13, 11, 14 a 51 foi rodada do zero em 05/12/2026 e reproduz os perfis e a saída histórica
publicados. O notebook 00 lê só os arquivos de `saidas/`, que estão no repositório, e roda sem o data room.

## Como rodar o aplicativo
O aplicativo calcula a nota de risco de um assinante na hora, decide por regra se ele recebe contato e mostra a
mensagem escrita pela IA, com as checagens e o custo. Ele não envia nada a ninguém.

**1. Instalar (uma vez).** Precisa do Python 3.11 ou mais novo. Na pasta do projeto:

| | Windows (PowerShell) | Mac |
|---|---|---|
| Criar o ambiente | `python -m venv .venv` | `python3 -m venv .venv` |
| Ativar | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Instalar | `pip install -r app/requirements.txt` | `pip install -r app/requirements.txt` |

**2. Os arquivos já vêm no repositório.** A pasta `app/dados/` traz `modelo_final_30set.joblib.xz` (o modelo do
notebook 59, comprimido, 12 MB) e `base_app_30set.parquet` (os 12.498 assinantes de 30/09: código, data de início,
as 29 variáveis do modelo e o segmento, sem nome, e-mail nem texto livre). Não é preciso gerar nada. Quem tem
`dados/processados/` completo pode refazer a tabela com `python app/preparar_dados.py`, mas não deve trocar o modelo
por um retreino: as notas mudam um pouco (474 saídas contra 470 na lista de 1.800, no teste do João) e 5 dos 83 testes,
que conferem a nota exata, falham.

**3. Abrir a tela.** `python -m streamlit run app/app.py`, em http://127.0.0.1:8501. Os exemplos da barra lateral
cobrem cada caso: WhatsApp, push e e-mail, atendimento (CS), risco baixo, Inativo, Esfriando e grupo controle. A tela segue de cima para baixo: quem é a pessoa, o risco, se recebe contato e por quê, a mensagem e a conferência; o que é técnico fica nas partes "Por dentro" e "Detalhes técnicos".

**4. Ligar a IA (opcional).** Sem chave, a tela mostra mensagens de exemplo. Para gerar na hora, crie um arquivo
`.env` na pasta do projeto com a linha `GEMINI_API_KEY=` seguida da sua chave, criada em https://aistudio.google.com/apikey. O `.env`
fica fora do Git. No nível gratuito não há cobrança, mas há limite de uso, e o Google pode usar os textos enviados para
melhorar os produtos dele; por isso, só vão dados do case, sem nome nem código. O custo na tela é o do nível pago. O modelo padrão é o Gemini 3.5 Flash-Lite; os outros dois ficam na barra lateral. Quando uma mensagem não passa nas checagens, o app pede outra uma vez.

**5. Abrir a API (opcional).** `python -m uvicorn app.api:api --port 8000`, com teste no navegador em
http://127.0.0.1:8000/docs. `POST /prever` recebe as 29 variáveis e devolve a probabilidade e a faixa de risco;
`GET /saude` diz se o modelo abriu. A tela e a API usam a mesma função.

**6. Rodar os testes.** `python -m pytest testes`. Nenhum teste chama a IA.

| Arquivo | O que faz |
|---|---|
| `src/nota_risco.py` | Abre o modelo do notebook 59, prepara as variáveis e calcula a nota |
| `src/regras_mensagem.py` | Lista, níveis, grupo controle, canal, oferta, o que a IA pode saber e as checagens. Sem IA |
| `src/mensagem_ia.py` | Instruções da IA, chamada ao Gemini e custo |
| `app/app.py` e `app/api.py` | Tela e API |
| `app/gerar_20_mensagens.py` | Rodada de 20 mensagens para leitura humana. Só chama a IA com `--confirmo` |
