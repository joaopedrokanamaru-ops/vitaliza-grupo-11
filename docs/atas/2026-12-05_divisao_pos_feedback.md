# Ata · 05/12/2026 · divisão do trabalho depois do feedback da parte 1

**Status:** proposta do João Pedro, enviada no grupo do WhatsApp em 05/12. Precisa da concordância da Fernanda e do Luca, registrada neste PR.

## Contexto
- A Fernanda mandou em 04/12 o plano "onde estamos e o que falta", com quatro decisões. O feedback de Tecnologia da parte 1 (Prof. Cesar, nota 7,0) chegou em 05/12 e está em `docs/feedback_tecnologia_parte1.md`, no branch `feedback-tecnologia-parte1`.
- O critério 1.1 (ambiente e contribuição) ficou em "Não atende": o trabalho não foi dividido, nenhum PR foi revisado e o slide 3 foi alterado direto no PDF de outra integrante.

## Respostas do João Pedro às decisões do plano de 04/12
1. **Quem faz o quê:** concorda com a divisão. Fernanda faz o modelo e o slide 4, João Pedro os slides 1, 2 e 6, e Luca os slides 3 e 5 e as regras da mensagem com IA.
2. **O que o modelo prevê:** opção B, cancelar ou desligar a renovação nos próximos 60 dias. É a definição das aulas, e assim deck, modelo e mensagem usam a mesma régua (pedido do feedback, item 2.1).
3. **Duas apostas do slide 3:** concorda em comparar cupom e engajamento e recomendar engajamento, apresentando o desafio como hipótese a testar (feedback, item 3.5). Na campanha de agosto, o desafio foi igual ou melhor que o cupom em todos os segmentos.
4. **Recém-chegados:** concorda em errar para mais (recall), desde que o canal seja push ou e-mail. Se for WhatsApp, o teto de 1.500 mensagens por mês limita o tamanho da lista.

**Correção de texto:** nos Inativos, o que subiu com o contato foi desligar a renovação. Cancelar até 30/09 não teve diferença significativa (feedback, item 2.1).

## Propostas novas
5. Rodar o k-means sem o `engajamento_ord` e comparar com os grupos atuais antes de começar o modelo (feedback, item 3.3). Responsável: João Pedro, em um PR próprio (#6, em rascunho), que só entra depois da EDA da Fernanda.
6. Forma de trabalho:
   - cada integrante trabalha no próprio branch e abre PR;
   - outro integrante revisa antes de integrar, em roda: João revisa a Fernanda, a Fernanda revisa o Luca e o Luca revisa o João;
   - decisões do grupo ficam registradas no PR ou nesta pasta `docs/atas/`.

## O que o grupo combinou no WhatsApp em 05/12
- **11h10:** Fernanda propôs ligar a proteção da `main` (integrar só com 1 aprovação de outra pessoa). João Pedro concordou às 11h16.
- **11h12:** Fernanda vai refazer a análise exploratória olhando a base inteira, no próprio branch, com revisão dos colegas. Sugeriu esperar essa parte antes de mexer no k-means, porque pode afetá-lo.
- **11h15:** Luca concordou com a divisão dos slides e fica com os slides 3 e 5. Concordou também em esperar a EDA antes do k-means, para não enviesar a análise.
- **11h16:** João Pedro vai revisar o branch da EDA da Fernanda. O PR do k-means sem engajamento espera a EDA entrar.

## Pendente
- Confirmar no PR, como comentário de aprovação, as decisões 2, 3 e 4 do plano de 04/12.
