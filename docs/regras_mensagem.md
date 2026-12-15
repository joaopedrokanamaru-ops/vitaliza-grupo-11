# Regras da mensagem de retenção com IA

**Autor:** Luca Gerin · **Status:** versão 4, para revisão do grupo · **Data:** 15/12/2026

## Para que serve

O app de Tecnologia pega a nota de risco, o segmento e algumas variáveis de cada assinante e pede a um LLM uma mensagem de retenção. Este arquivo define cinco coisas:

- quem recebe contato, e por qual canal;
- qual oferta cada segmento recebe;
- o que a mensagem pode e não pode dizer;
- o formato da resposta da IA;
- o que o app confere antes de enviar.

A divisão de papéis é esta: **o app escolhe a pessoa, o canal e a oferta, por regra; o LLM só escreve o texto.** Assim a IA não inventa desconto nem contata quem não deve.

## Definições (as mesmas do deck e do modelo)

- **Saída:** cancelar a assinatura ou desligar a renovação em até 60 dias, contando só quem tinha a renovação ligada no início da janela. É a definição B da ata de 05/12, escrita como no slide 2 do deck (PR #7).
- **Segmentos:** versão sem engajamento (notebook 54, decidida em 07/12). São 5: Recém-chegados, Esfriando, Inativos em 90 dias, Ativos ao ar livre e Ativos em ambiente fechado.
- **Evidência do efeito das mensagens:** campanha sorteada de 10/08, medida de 31/07 a 29/09 (notebook 57, seção 2b, e notebook 60, seção 3b).
- **Lista de contato:** pela posição no ranking da nota de risco do modelo, não por um corte fixo de nota (slide 4, PR #15). O ranking só conta quem pode receber contato: Inativos e Esfriando saem antes, e as vagas vão para as notas seguintes.

## 1. Níveis de contato (por mês)

| Nível | Quem | Pessoas | Custo unitário | Custo do mês (teto) | O que a IA escreve |
| --- | --- | --- | --- | --- | --- |
| CS | Posições 1 a 300 do ranking | 300 | R$ 18,00 | R$ 5.400 | Um roteiro curto para o atendente, não uma mensagem |
| WhatsApp | Posições 301 a 1.800 | 1.500 | R$ 0,40 | R$ 600 | Mensagem de WhatsApp |
| Push e e-mail | Posições 1 a 3.749 (inclui as 1.800 de cima) | 3.749 | push sem custo; e-mail R$ 0,01 | R$ 37 | Push e e-mail |
| Nenhum contato | Inativos e Esfriando | 1.840 | — | — | Nada |

Custos e tetos do enunciado, seção 03: WhatsApp até 1.500 por mês, CS até 300 por mês, no máximo um push por semana por pessoa. Em cada nível, 10% são sorteados para o grupo controle e não recebem nada (seção 2). O custo com o controle descontado e o custo de IA estão na planilha do ROI (slide 5).

## 2. Quem não recebe contato

| Caso | Por quê | Fonte |
| --- | --- | --- |
| Inativos em 90 dias (494 com a renovação ligada) | Toda mensagem elevou a saída: de 8,9% (controle) para 33,3% a 35,9% (+24 a +27 pp) | Notebook 57, seção 2b |
| Esfriando (1.346 em 30/09) | Desafio e conteúdo elevaram a saída do segmento de 14,2% para 20,4% e 20,3% (+6 pp). O dano está no Esfriando de nota baixa, que já ficaria fora da lista: de 6,2% para 14,6%. No Esfriando que estaria na lista, o contato não reduziu a saída (25,7% contra 28,0%), enquanto nos outros segmentos da lista reduziu cerca de 7 pp. Reabrir o segmento só com um teste pequeno e mensagem diferente, depois da semana 11 | Notebook 60, seção 3b (PR #15) |
| Fora da lista | Abaixo da posição 3.749 do ranking | Slide 4 |
| Grupo controle | 10% de cada nível, sorteados, sem contato, para medir se a ação funciona. No CS (cerca de 30 por mês), o controle é lido somando 2 ou 3 meses | Slide 4; combinado pelos três |

## 3. Oferta por segmento (o app escolhe, o LLM não muda)

Saída em 60 dias, entre quem tinha a renovação ligada; entre parênteses, a diferença para o controle do mesmo segmento.

| Segmento | Oferta | Controle | Desafio | Cupom | Conteúdo |
| --- | --- | --- | --- | --- | --- |
| Recém-chegados | Convite ao desafio de 6 semanas | 19,9% | **9,9% (−10,0 pp)** | 13,6% (−6,3) | 14,9% (−5,0) |
| Ativos ao ar livre | Desafio | 12,6% | **8,3% (−4,3)** | 8,3% (−4,3) | 10,1% (−2,5) |
| Ativos em ambiente fechado | Desafio | 10,3% | **6,7% (−3,6)** | 9,0% (−1,3) | 9,7% (−0,6) |

- **Por que o desafio e não o cupom:** o desafio foi melhor ou igual ao cupom em todos os segmentos em que o contato ajudou, e não custa desconto (é "plano de treino ou conteúdo personalizado, sem custo direto", no enunciado). Pela decisão 3 da ata de 05/12, o grupo recomenda o desafio e usa o cupom só como comparação no slide 3.
- **Força da evidência:** o efeito do desafio é claro nos três segmentos (p < 0,01 em cada um, num teste de duas proporções). Dentro da lista, o contato reduziu a saída em cerca de 7 pp nos três (notebook 60, seção 3b).
- **Ressalva de canal:** a campanha de agosto foi por push e e-mail. O efeito do WhatsApp e do CS nunca foi medido. O grupo controle de cada nível (seção 2) é o que vai medir.
- **Se o cupom voltar a ser usado:** o desconto vai escrito em reais (ex.: "R$ 11,97 de desconto por mês"), nunca em porcentagem. Assim a trava do "%" da seção 7 continua valendo.

## 4. O que entra no prompt

| Variável | Uso |
| --- | --- |
| Segmento | Tom e contexto |
| Canal | Formato e tamanho do texto (seção 6) |
| Oferta permitida | Vem da seção 3; é a única oferta que o texto pode citar |
| Tipo de treino mais comum e parte ao ar livre | Personalizar (corrida, pedal, caminhada, treino em ambiente fechado) |
| Frequência: treinos por semana nos últimos 90 dias; **para Recém-chegados, treinos desde que entrou** | Ajustar o tom (incentivo, retomada). A métrica de 90 dias subestima quem tem menos de 90 dias de casa |
| Frequência declarada no cadastro (dias por semana) | Ajustar o convite ao ritmo da pessoa |
| Dias sem treinar | Ajustar o tom (retomada), sem cobrar |
| Objetivo declarado no onboarding | Só se for de desempenho ou social (ex.: prova, correr com amigos) |
| Nota de risco | Só contexto: não muda canal nem oferta, e nunca aparece no texto |

- **Sem nome:** a base não tem campo de nome, só e-mail. A mensagem cumprimenta sem nome ("Oi!"). O e-mail serve só para o envio e não entra no prompt.
- **Nota de risco:** entra no prompt porque os guias do case pedem, mas o texto nunca a cita (combinado no grupo em 15/12). A conferência da seção 7 bloqueia.
- **Saúde:** objetivos de saúde e de bem-estar mental **não entram no prompt**: são dado de saúde, sensível na LGPD. Nesses casos, a mensagem fala do treino e da rotina, sem citar o objetivo.

## 5. O que a mensagem pode e não pode dizer

**Pode:**

- cumprimentar sem nome;
- citar o tipo de treino, a frequência declarada e um objetivo de desempenho declarado;
- convidar para a oferta permitida, com o prazo real dela;
- usar um tom positivo e curto.

**Não pode:**

- citar a nota de risco ou o valor dela, score, cancelamento ou renovação;
- usar idade ou sexo para escolher oferta ou tom (LGPD, art. 6º, IX: não discriminação). Esses dados também não diferenciam os segmentos (notebook 56);
- mencionar saúde, bem-estar mental, peso ou condição física, porque dado de saúde é dado sensível (LGPD, art. 5º, II, e art. 11);
- mencionar locais, rotas ou dados de GPS;
- oferecer desconto, prazo ou benefício que não esteja no campo "oferta";
- prometer resultado ("você vai perder X kg");
- culpar ou pressionar ("você sumiu", "não desista agora").

## 6. Formato da saída

O LLM responde só com este JSON:

```json
{
  "enviar": true,
  "canal": "whatsapp",
  "assunto": "",
  "texto": "Oi! Montamos um desafio de 6 semanas de corrida no seu ritmo. É só abrir o app e tocar em Desafios. Bora?",
  "oferta": "desafio_6_semanas"
}
```

| Canal | Limite | Observação |
| --- | --- | --- |
| Push | 120 caracteres | Sem assunto |
| WhatsApp | 300 caracteres | Sem assunto; uma chamada para ação só |
| E-mail | 600 caracteres | Com assunto de até 60 caracteres |
| CS | 3 tópicos curtos | Roteiro para o atendente: contexto do treino, oferta, o que não dizer |

Limites fechados pelo grupo em 15/12.

## 7. Conferência antes de enviar

1. **Antes do LLM:** o app não chama o modelo para quem está na seção 2 (Inativos, Esfriando, fora da lista e grupo controle).
2. **Depois do LLM:** o app confere se o campo "oferta" é igual à oferta permitida, se o canal é o do nível, se o texto respeita o limite do canal e se não contém termos proibidos: cancel, score, risco, nota, renovação, idade, peso, saúde, % e o próprio valor da nota da pessoa (ex.: "0,328"). O "%" fica bloqueado em toda mensagem, porque um eventual desconto vem escrito em reais.
3. **Leitura humana:** uma pessoa do grupo lê 20 mensagens geradas antes do uso, pelo menos 5 de cada canal.
4. **Custo:** medir os tokens dessas 20 mensagens, multiplicar pelo número de mensagens do mês e aplicar a tabela de preços do provedor escolhido. O resultado substitui o custo de IA provisório da planilha do ROI (slide 5).

## 8. Teste com o cliente da captura do app (u_8bd9b831)

A Fernanda vai usar este assinante na captura da mensagem do app. Dados dele em 30/09 (notebook 60, seção 6, e revisão da Fernanda no PR #5): Recém-chegado, plano mensal, 1,1 mês de casa, corrida (75% ao ar livre), 4 treinos desde que entrou, declarou 2 dias por semana, 9 dias sem treinar, objetivo de performance ("treinar com planilha de verdade"), nota 0,328.

| Regra | Situação | Resultado |
| --- | --- | --- |
| Está na seção 2 (não recebe)? | Recém-chegado, não é Inativo nem Esfriando | Recebe contato |
| Nível | Nota 0,328, dentro das 1.800 primeiras posições da lista nova | WhatsApp (e também push e e-mail) |
| Oferta | Recém-chegado | Convite ao desafio de 6 semanas |
| Formato | Canal WhatsApp | Até 300 caracteres, sem assunto |
| Objetivo | Performance | Entra no texto |
| Frequência | Recém-chegado | Usa "4 treinos desde que entrou", não a média de 90 dias |

**Mensagem esperada, para comparar com a captura** (205 caracteres; nenhum termo proibido):

```json
{
  "enviar": true,
  "canal": "whatsapp",
  "assunto": "",
  "texto": "Oi! Você fez 4 treinos no seu primeiro mês. Que tal treinar com planilha de verdade? Montamos um desafio de 6 semanas de corrida no seu ritmo, 2 dias por semana. É só abrir o app e tocar em Desafios. Bora?",
  "oferta": "desafio_6_semanas"
}
```

## Pendências para o grupo

- [x] Decisão 2, definição de saída: B (ata de 05/12, confirmada pelos três no PR #3)
- [x] Decisão 3, cupom: o grupo recomenda o desafio e usa o cupom só como comparação (ata de 05/12; notebook 57, seção 2b)
- [x] Decisão 4, canais: push e e-mail para a lista ampla; WhatsApp e CS só para o topo do ranking (ata de 05/12)
- [x] Tamanho da lista por nível: 300, 1.500 e 3.749 por mês (slide 4)
- [x] Grupo controle de 10% por nível; no CS, lido somando 2 ou 3 meses (os três concordaram)
- [x] Esfriando fora da lista (notebook 60, seção 3b; decidido em 14/12)
- [x] Limites de caracteres: 120, 300 e 600 (15/12)
- [x] Nota de risco no prompt, nunca no texto (15/12)
- [x] Variáveis do u_8bd9b831 (Fernanda, 15/12)
- [ ] Qual LLM o app vai usar e o custo de IA das 20 mensagens de teste (Fernanda, com o app)
- [ ] Leitura humana das 20 mensagens (seção 7)

## Histórico

- **v1 (05/12):** rascunho com os números da parte 1 (segmentação oficial, saída como assinatura encerrada).
- **v2 (11/12):** números da régua nova (versão sem engajamento, definição B, notebook 57, seção 2b). Esfriando passou para a lista de quem não recebe. Cupom saiu da mensagem padrão. Objetivo de bem-estar mental entrou na lista de dados que não vão para o prompt. Incorpora a revisão da Fernanda no PR #5.
- **v3 (13/12):** níveis de contato do plano da Fernanda (CS, WhatsApp, push e e-mail), com custos do enunciado; lista por ranking; grupo controle de 10% por nível; formato de WhatsApp e roteiro de CS; teste com o cliente u_8bd9b831.
- **v4 (15/12):** Esfriando fora da lista com o achado do notebook 60 (1.840 sem contato); sem nome no prompt; treinos desde que entrou para Recém-chegados; nota de risco no prompt, nunca no texto; limites de caracteres fechados; dados e mensagem esperada do u_8bd9b831; pendências atualizadas. Incorpora a revisão da Fernanda de 15/12 no PR #5 e as decisões do grupo de 15/12.

## Fontes

Enunciado do case, seção 03 (custos e tetos dos canais e ofertas); notebook 57, seção 2b (PR #7); notebook 60, seções 3b e 6, e slide 4 (PR #15); notebooks 54 e 56 (PR #6); ata de 05/12 (`docs/atas/`); `decisoes.md` (07/12 e 14/12); revisão da Fernanda no PR #5 (15/12). Os valores de p da seção 3 vêm de um teste de duas proporções contra o controle do mesmo segmento.
