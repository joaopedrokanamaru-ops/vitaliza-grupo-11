# Correção · G11 · Case Vitaliza (entrega parcial, semana 5)

**Integrantes:** Fernanda Tiemi Mori, João Pedro Capelli Kanamaru, Luca Tavares Gerin
**Entrega:** pasta no Google Drive (análise exploratória, mini deck e relatório de negócios em PDF) e [github.com/joaopedrokanamaru-ops/vitaliza-grupo-11](https://github.com/joaopedrokanamaru-ops/vitaliza-grupo-11), indicado no LEIA-ME da pasta, versão da branch `artefato-tech` de 15/11/2026
**Escopo avaliado:** preparação, análise exploratória e clusterização

| Critério | Conceito |
| --- | --- |
| 1.1 Ambiente e contribuição | Não atende |
| 1.2 Documento executivo | Atende parcialmente |
| 1.3 Documentação técnica | Atende parcialmente |
| 2.1 Conteúdo | Atende parcialmente |
| 2.2 Storytelling | Atende |
| 2.3 Conexão com o módulo | Atende |
| 3.1 Limpeza e preparação dos dados | Atende |
| 3.2 Análise exploratória de dados | Atende parcialmente |
| 3.3 Técnicas de segmentação | Atende |
| 3.4 Caracterização dos segmentos e contexto de negócio | Atende parcialmente |
| 3.5 Interpretação dos resultados e insights | Atende |

---

## 1. Formato e organização

### 1.1 Ambiente e contribuição (Não atende)

O critério não atende por causa da contribuição. O ambiente está bem montado, mas o repositório mostra uma integrante fazendo quase toda a entrega com o agente, um integrante sem nenhum registro e nenhuma revisão entre colegas.

As pastas têm papel claro, os dados ficam fora do Git, e os notebooks estão numerados e versionados com as saídas, o que permite a outra pessoa entender o trabalho. Três pontos atrapalham quem chega depois. O README manda rodar os notebooks na ordem dos números, mas o 11 lê uma tabela que só o 13 grava, e a execução para no 11. A versão entregue ficou numa branch que não voltou para a `main`, e quem abre a `main` não encontra a análise consolidada, o mini deck nem o relatório. O mini deck existe só em PDF, sem a fonte, e o slide 3 acabou alterado no próprio PDF.

| Integrante | Commits | Linhas adicionadas | PRs abertos | Revisões em PRs de colegas | Período |
| --- | ---: | ---: | --- | --- | --- |
| Fernanda | 27, todos em coautoria com o Claude | 71.172 | 1, integrado por ela mesma, sem revisão | nenhuma | 31/10 a 15/11 |
| João Pedro | 4, todos em coautoria com o Claude | 616 | nenhum | nenhuma | 22/10 e 15/11 |
| Luca | 0 | 0 | nenhum | nenhuma | sem registro |

A contribuição não atende por três motivos.

1. O trabalho não foi dividido. Fernanda assina 27 dos 31 commits e as 87 decisões do registro, sempre como "Fernanda (Claude Code)". João Pedro criou a estrutura inicial e voltou na noite da entrega, entre 21h e 22h, para alterar o slide 3, incluir o relatório de negócios e montar a pasta do Drive. Luca não aparece no repositório nem no Drive, e o único registro dele é o envio no AdaLove.
2. Ninguém revisou o trabalho de um colega. O único PR foi aberto e integrado pela própria autora em três minutos, sem revisão nem comentário, e o resto entrou direto na `main` ou na branch da entrega. Os erros apontados em 1.3 chegaram à entrega sem que outro integrante os visse.
3. Mudanças e decisões foram feitas sem conversa registrada. A conferência de João Pedro encontrou problemas reais, como a ordem dos notebooks, mas ficou no relatório de negócios, e a ordem do README continua errada. As prioridades do slide 3 foram trocadas direto no PDF da colega, e o registro chama de "decisão do grupo" escolhas como o k, sem rastro de discussão.

Sete commits saíram com o nome "Seu Nome", o valor-modelo do Git, e o histórico não mostra quem os fez. A avaliação considera o que está registrado na entrega.

**Para ajustar**

- Dividir as frentes entre os três integrantes, com um dono por parte e commits de cada um ao longo da etapa.
- Revisar o PR do colega antes de integrar, com comentários, conferência dos números e pedido de mudança quando for o caso.
- Levar a conferência para o PR e combinar a mudança antes de alterar a peça de outro integrante.
- Registrar as decisões do grupo onde elas acontecem (no PR ou numa ata curta) antes de assiná-las como do grupo.
- Corrigir a ordem de execução no README, integrar a entrega na `main`, versionar a fonte do mini deck e configurar nome e e-mail do Git em cada máquina.

### 1.2 Documento executivo (Atende parcialmente)

O mini deck atende em parte porque gasta dois de três slides com o método e mostra os segmentos sem dizer quem são as pessoas. Está certo que os títulos digam o achado e que um slide junte os segmentos, o tamanho e o que fazer. Os problemas são três.

1. Os slides 1 e 2 mostram o que saiu da base, o tratamento dos extremos e a escolha do k, com termos como log(1 + x), z-score, silhueta, Rand e o comando do scikit-learn no rodapé. Quem decide não usa essa informação, e o espaço falta para os segmentos.
2. No slide 3, cada grupo aparece só pelo nome, pelo tamanho, pela saída e por uma prioridade de contato. Sem o perfil, quem lê não sabe quem está em cada grupo nem o que oferecer a ele.
3. As prioridades vêm da campanha de agosto, que é assunto de uma etapa posterior, e mudam conforme a definição de saída usada (ver 2.1).

**Para ajustar**

- Abrir o mini deck com quem são os assinantes da Vitaliza em cinco grupos, com uma linha de perfil por segmento (como treina, há quanto tempo assina, em que plano, por onde chegou).
- Levar o método para a documentação técnica e colocar a saída por segmento depois do perfil, como leitura adicional.

### 1.3 Documentação técnica (Atende parcialmente)

A documentação atende em parte. O registro de decisões é completo, mas nenhum texto passou pela revisão de outro integrante, e isso deixou na entrega os quatro erros listados abaixo.

Está certo que cada uma das 87 decisões tenha o problema, o critério, as linhas afetadas e o notebook que a executa, porque isso permite refazer e conferir cada passo, inclusive as mudanças de rumo da segmentação.

1. A justificativa do engajamento está errada. A análise exploratória diz que ele fica no K-Means porque "é a régua que a operação já usa", mas a régua foi criada pelo grupo nesta etapa (`src/engajamento.py` a chama de "definição do grupo"), e a descrição do PR dá outro motivo, o de isolar o grupo Esfriando. Quem lê aceita a variável por um motivo falso (ver 3.3).
2. O roteiro da entrega e o registro de decisões dão regras diferentes para a situação do assinante numa data, e quem segue o roteiro não sabe qual regra produziu os números (ver 3.1).
3. A ordem de execução do README falha no notebook 11 (ver 1.1).
4. A análise exploratória imprime 12 vezes a linha "confere com o resultado oficial", que é a checagem interna do agente e confunde quem lê.

**Para ajustar**

- Pedir a revisão de outro integrante em cada documento antes de entrar na `main`, com os comentários no PR.
- Corrigir a justificativa do engajamento e escrever a mesma regra da situação do assinante no roteiro, no registro e nos notebooks.
- Tirar as conferências automáticas do texto de análise e deixá-las no código.

---

## 2. Qualidade da entrega

### 2.1 Conteúdo (Atende parcialmente)

O conteúdo atende em parte. Os números estão certos, mas a exploração trata de quem sai, quando a etapa pedia conhecer quem são os assinantes, e o mini deck mistura definições de saída.

Os números conferem com o enunciado, inclusive a ponte das contas retiradas, a preparação achou problemas que mudariam a análise (como as contas repetidas e a falha de GPS), e a segmentação veio antes do valor, que ficou para o relatório de negócios.

O foco na saída aparece em três lugares.

- A seção central da análise exploratória, "Padrões ligados à saída", ocupa cerca de 8 das 19 páginas, e seis dos onze gráficos do documento medem a saída.
- Os notebooks de exploração olham cada recorte (canal, plano, tipo de treino, relógio, rede social) sempre por ativos, engajamento e churn.
- No mini deck e no README, os segmentos aparecem pela saída e pela prioridade de contato.

Com isso, a entrega responde quem sai e por quê, assunto de uma etapa posterior, e deixa sem descrição a base de assinantes, que é o pedido desta etapa.

No slide 3, o tamanho dos grupos é o de 30/09, a saída é a de quem tinha o mesmo perfil em 30/06, e o quadro da campanha conta como saída encerrar a assinatura ou desligar a renovação. A definição muda a conclusão. Pela definição do quadro, os Inativos com renovação ligada que receberam contato saíram em 31,7% a 36,1% dos casos, contra 7,0% no controle. Pela definição da tabela, o próprio relatório de negócios registra 16,2% contra 15,5% a 21,6%, sem diferença significativa. A recomendação de não contatar os Inativos depende, então, da definição escolhida, e o slide não avisa isso.

**Para ajustar**

- Refazer a exploração na ordem da etapa, com a base primeiro, depois os assinantes e por fim os segmentos, usando a saída só como leitura dos grupos, depois do perfil.
- Indicar, em cada número do mini deck, a população (30/06 ou 30/09) e a definição de saída usada.

### 2.2 Storytelling (Atende)

O storytelling atende porque o documento leva o leitor de uma parte à outra. Os títulos dizem o achado, a leitura vem logo abaixo de cada gráfico, e a seção que fecha a exploração diz o que os padrões pedem da segmentação, de modo que quem lê entende por que cada variável entrou no K-Means.

O ponto a corrigir é o enquadramento. O README, o `AGENTS.md` e a abertura da análise exploratória apresentam o projeto como um estudo da saída de assinantes. Por isso as variáveis do K-Means são justificadas pelo que antecede a saída, e a história não apresenta quem são os assinantes antes dos segmentos (ver 3.2).

**Para ajustar**

- Reescrever a abertura do README, do `AGENTS.md` e da análise exploratória a partir de quem são os assinantes e de como usam o app, com a saída como uma das leituras.

### 2.3 Conexão com os conteúdos do módulo (Atende)

A conexão com o módulo atende porque os conteúdos das aulas estão aplicados no trabalho. As dimensões de qualidade organizam o diagnóstico de cada arquivo, a skill do grupo padroniza esse diagnóstico com plano e aprovação, e o K-Means é avaliado por inércia, silhueta, estabilidade e uso.

Falta mostrar o ciclo de uso da IA que o módulo ensina, em que uma pessoa pede, confere e decide. A skill pede plano e aprovação, mas não há registro de plano aprovado nem de conferência por outro integrante, e não dá para saber se alguém conferiu o que o agente produziu.

**Para ajustar**

- Registrar no repositório o plano aprovado de cada etapa e a conferência feita por outro integrante.

---

## 3. Qualidade da análise de dados e segmentação

### 3.1 Aplicação das técnicas de limpeza e preparação dos dados (Atende)

A preparação atende porque cada armadilha da base foi encontrada e tratada com teste, com as linhas afetadas e sem alterar o dado bruto. Dois exemplos mostram por que isso importa.

- A tabela de uso mensal deixa de fora 372.769 treinos sincronizados do relógio, e o grupo passou a medir o uso de 2026 pelo arquivo de atividades. Sem isso, quem treina com relógio pareceria menos ativo do que é.
- Os 14.779 treinos com falha de GPS foram marcados, sem apagar nem preencher a distância. Isso evitou distâncias inventadas e permitiu depois ligar a falha à saída (ver 3.5).

Fusos, contas de teste e repetidas, nascimentos-padrão, cobranças duplicadas e tipos de treino em inglês também foram tratados, e nada posterior ao corte entra. A tabela por usuário mede quem saiu no período anterior à saída, o que impede que um ex-assinante pareça parado só porque já saiu.

Ficaram dois pontos a corrigir.

1. A contagem no corte usa o retrato de `assinaturas.csv`, com justificativa e conferência contra o case em várias datas, mas o roteiro da entrega (notebook 00) diz que a situação numa data vem do log de eventos, "não do retrato". Quem lê o roteiro não sabe qual regra produziu a contagem de ativos.
2. 14 das 87 decisões deixam pontos em aberto "com o dono do dado", como o significado de `tentativa = 2` em `pagamentos.csv`, sem dizer se isso afeta algum número da análise.

**Para ajustar**

- Escrever a mesma regra da situação do assinante no roteiro, no registro de decisões e nos notebooks.
- Fechar as pendências deixadas "com o dono do dado" ou dizer, em cada uma, que ela não afeta a análise.

### 3.2 Análise exploratória de dados (Atende parcialmente)

A análise exploratória atende em parte. O método é cuidadoso, mas ela foi guiada pela saída (ver 2.1) e não descreve a base de assinantes nem lê as variáveis do K-Means, que é o que prepara a segmentação.

Está certo que ela compare em taxa, diga a população de cada recorte e não afirme causa. Há também achados sobre o uso do app. No plano anual, a parcela com engajamento alto cai de 87,2% no primeiro mês de casa para 47,1% no décimo segundo, muito antes da renovação.

1. Faltou descrever a base de assinantes. O perfil (idade, sexo, região, sistema, canal, relógio) está no notebook 26 só em tabelas, sem gráfico nem leitura, e não chegou ao documento entregue. Sem isso, o leitor chega aos segmentos sem saber quem são os assinantes da Vitaliza.
2. Faltou ler as variáveis do K-Means antes de usá-las. O documento mostra a distribuição de só uma das cinco, os dias sem treinar, e os notebooks de exploração não têm gráficos. Na porcentagem de treinos ao ar livre, um quarto dos 13.999 assinantes agrupados está abaixo de 17%, metade está acima de 71%, e só um quarto ocupa todo o trecho entre 17% e 71%, com 691 assinantes em 0% e 1.087 em 100%. É essa forma, com pouca gente no meio da escala, que o K-Means depois separa em Ativos ao ar livre (mediana de 81%) e Ativos em ambiente fechado (15%). Sem o gráfico, quem lê não sabe que essa divisão já estava na variável antes do modelo.

**Para ajustar**

- Descrever a base de assinantes antes de cruzar com a saída (quem são, como treinam, por onde chegam), com gráfico e leitura.
- Mostrar e ler a distribuição de cada variável do K-Means, com gráfico, na população que será agrupada, começando pela porcentagem de treinos ao ar livre.

### 3.3 Aplicação das técnicas de segmentação (Atende)

A segmentação atende porque o K-Means foi aplicado com critério e cada escolha está justificada com números.

- Quem não treinou nos 90 dias forma um segmento por regra, o que evita dar a essas pessoas valores inventados para variáveis que só existem para quem treina.
- As variáveis de cauda longa passaram por log e todas foram padronizadas, o que impede que uma delas domine as distâncias só pela escala.
- O k foi testado de 2 a 8. O k = 2 tinha a silhueta maior (0,35), mas só separava quem tem engajamento alto de quem não tem. O k = 4 escolhido tem silhueta de 0,30 e índice de Rand de 0,999 com outras sementes e de 0,984 a 0,990 em reamostragens, ou seja, os grupos se repetem quando os dados mudam um pouco.
- Seis versões de variáveis foram testadas, com o motivo de cada troca. No caso do km por treino, quem só treina em ambiente fechado recebeu 0 km, e com k = 5 esse valor formou um quinto grupo de 700 assinantes, 686 deles com 0 km. O grupo existia só por causa do valor atribuído, e a variável foi retirada.

A silhueta de 0,30 é fraca, e o grupo a lê corretamente como fronteiras difusas.

Fica um ponto técnico a corrigir, a recência contada duas vezes. O nível de engajamento é uma faixa dos dias sem treinar (correlação de −0,83) e entra no modelo como número de 0 a 3 ao lado da própria variável, e o grupo sabe disso. Por isso o engajamento é a variável que mais separa os grupos (R² de 0,69, contra 0,62 dos dias sem treinar), e o Esfriando é, na prática, a regra de engajamento, sem nenhum assinante com engajamento alto, contra 92% a 99% nos outros três grupos. É o mesmo corte que o grupo descartou no k = 2 por repetir a regra. A versão sem o engajamento foi testada junto com variáveis que depois saíram, e por isso ainda não se sabe que grupos aparecem sem a dupla contagem.

**Para ajustar**

- Rodar o K-Means sem o engajamento ordinal, só com os dias sem treinar e as outras variáveis da versão final, e comparar os grupos com os atuais.
- Se o grupo decidir manter o peso maior da recência, dar esse peso de forma explícita e justificar a escolha.

### 3.4 Caracterização dos segmentos e contextualização com o negócio (Atende parcialmente)

A caracterização atende em parte. Os segmentos estão bem descritos pelo modo de treinar, mas o perfil para nas variáveis do modelo, no plano e na renovação, e o leitor não sabe quem são as pessoas de cada grupo.

Está certo que cada segmento tenha nome, tamanho e medianas nas unidades originais, o que permite ler os grupos sem conhecer o modelo. O Esfriando, por exemplo, tem 2.876 assinantes, mediana de 18 dias sem treinar, 78,1% no plano anual e 52,2% com a renovação desligada.

1. Faltou descrever os segmentos pelo que fica fora do modelo. A tabela por usuário tem 119 colunas, entre elas canal de cobrança, relógio, idade, objetivo declarado, rede social e suporte, e nenhuma delas entra no perfil. Do canal de aquisição, só aparece a parcela que veio por influenciador, e ela já mostra diferença (26,6% nos Recém-chegados, contra 15,0% a 15,6% nos outros grupos). Sem essas variáveis, a Vitaliza não sabe que oferta ou mensagem usar com cada grupo.
2. Faltou dizer o que não diferencia os grupos, o que evita usar uma variável igual em todos para direcionar uma ação.
3. No mini deck e no README, os segmentos aparecem só pela saída e pela prioridade de contato, e quem lê só esses documentos não conhece o perfil dos grupos.

**Para ajustar**

- Descrever cada segmento também pelo canal de cobrança, relógio, idade, objetivo, rede social e suporte, que já estão na tabela por usuário.
- Dizer quais variáveis não diferenciam os segmentos.
- Escrever, para cada segmento, o que o perfil significa para produto, conteúdo e comunicação, além da retenção.

### 3.5 Interpretação dos resultados e insights (Atende)

A interpretação atende porque tira dos dados conclusões que não estavam dadas e diz até onde cada uma vale.

- Só 26% de quem saiu por ter desligado a renovação tinha treinado na semana anterior à saída, contra 82% de quem saiu por falha de pagamento e 82% dos ativos com renovação ligada. Isso separa a saída por desinteresse da saída por problema de cobrança, que pedem ações diferentes.
- O plano anual perde o hábito ao longo do primeiro ano, muito antes de poder sair (ver 3.2), o que deixa tempo para agir antes da renovação.
- Entre os assinantes mensais, saíram em junho e julho 25,1% dos usuários de Android com falha de GPS, contra 18,3% dos de Android sem falha e 13,8% dos de iOS que treinaram ao ar livre. O grupo lê isso como associação, sem afirmar causa, o que está correto.

A saída foi medida depois dos segmentos, aplicando os mesmos centros a quem estava ativo em 30/06. Como ela não entrou na formação dos grupos, a comparação não é circular.

Ficam dois pontos a melhorar. Quase todos os insights são sobre a saída, e para nenhum segmento o texto diz o que a Vitaliza aprende sobre as pessoas. As prioridades de contato vêm de uma única campanha, com grupos pequenos nos Inativos (de 117 a 164 assinantes em cada grupo do teste, entre os que tinham a renovação ligada), e ainda não sustentam uma regra.

**Para ajustar**

- Escrever, para cada segmento, o que a Vitaliza aprende sobre as pessoas e o que muda além da retenção.
- Tratar as prioridades de contato como hipótese a testar na próxima etapa, antes de virarem regra.

---

## Resumo

A preparação e o K-Means estão bons, com tratamentos testados e escolhas justificadas com números. Na análise, há três pontos a rever.

- A exploração foi guiada pela saída e não descreveu a base de assinantes nem as variáveis do modelo.
- A recência entra duas vezes no K-Means, e o grupo Esfriando depende disso.
- No executivo, os segmentos aparecem pela saída e pela prioridade de contato, sem o perfil das pessoas.

Os problemas maiores estão na forma de trabalho do grupo. Uma integrante produziu quase tudo com o agente, outro só aparece no início e na noite da entrega, o terceiro não tem registro, e o único PR foi integrado sem revisão. Para a entrega final, dividam o trabalho entre os três, revisem cada PR antes de integrar e registrem as decisões onde forem tomadas. Na análise, comecem pelos assinantes e usem a saída só como leitura dos segmentos.

## Nota

| Bloco | Pontos |
| --- | ---: |
| 1. Formato e organização (até 2,0) | 0,50 |
| 2. Qualidade da entrega (até 3,0) | 2,50 |
| 3. Qualidade da análise de dados e segmentação (até 5,0) | 4,00 |
| **Nota final** | **7,00** |

---

*Avaliação conduzida pelo professor, com apoio de Inteligência Artificial Generativa na organização e na compilação.*
