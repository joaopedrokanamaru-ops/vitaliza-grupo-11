# Regras da mensagem de retenção com IA

**Autor:** Luca Gerin · **Status:** rascunho para revisão do grupo · **Data:** 05/12/2026

## Para que serve

O app de Tecnologia pega o score, o segmento e algumas variáveis de cada assinante e pede a um LLM uma mensagem de retenção. Este arquivo define quatro coisas:

- quem recebe mensagem;
- qual oferta cada segmento recebe;
- o que a mensagem pode e não pode dizer;
- o que o app confere antes de enviar.

A divisão de papéis é esta: **o app escolhe a oferta, por regra; o LLM só escreve o texto.** Assim a IA não inventa desconto nem contata quem não deve.

As definições são as mesmas do deck e do modelo, como pediu o Prof. Fábio:

- **Saída:** renovação desligada ou sem assinatura em 60 dias (decisão 2, a confirmar pelo grupo).
- **Segmentos:** os 5 da parte 1 (Recém-chegados, Esfriando, Inativos em 90 dias, Ativos ao ar livre, Ativos em ambiente fechado).
- **Threshold:** o do slide 4. *[a preencher quando o modelo estiver pronto]*

## 1. Quem não recebe mensagem

| Caso | Por quê | Fonte |
| --- | --- | --- |
| Inativos em 90 dias | Com a renovação ligada, o contato elevou a saída de 7,0% para 31,7–36,1% | Campanha de 10/08, relatório da parte 1 |
| Score abaixo do threshold | Decisão de negócio do slide 4 | Slide 4 |
| Esfriando com a renovação já desligada | Nenhuma mensagem de agosto mudou a saída; antes, medir quantos religam sozinhos | Relatório da parte 1 |
| Grupo controle sorteado | Sem controle não dá para medir o uplift do slide 5 | Aula 5 de Negócios; correção 3.5 |

Tamanho do grupo controle: *[a definir pelo grupo]*.

## 2. Oferta por segmento (o app escolhe, o LLM não muda)

| Segmento | Oferta | Canal | Evidência (renovação ligada, campanha de 10/08) |
| --- | --- | --- | --- |
| Recém-chegados | Convite ao desafio de 6 semanas na primeira semana | Push e e-mail | Controle 18,5% → desafio 8,2% |
| Ativos ao ar livre | Desafio, sem cupom | Push e e-mail | 10,9% → 6,3% |
| Ativos em ambiente fechado | Desafio, sem cupom | Push e e-mail | 8,7% → 4,8% |
| Esfriando (renovação ligada) | Pausa de até 60 dias, como teste com controle | Push e e-mail | Nenhuma mensagem de agosto funcionou |

- **Cupom:** só no plano mensal e só se o grupo decidir usar (decisão 3). Nos Recém-chegados, o cupom levou a saída de 18,5% para 10,3%, efeito menor que o do desafio e com custo de desconto.
- **WhatsApp e CS:** só para os scores mais altos, dentro do teto de 1.500 WhatsApps e 300 atendimentos por mês (decisão 4).

## 3. O que entra no prompt

| Variável | Uso |
| --- | --- |
| Primeiro nome | Saudação |
| Segmento | Tom e contexto |
| Oferta permitida | Vem da tabela da seção 2; é a única oferta que o texto pode citar |
| Tipo de treino mais comum | Personalizar (corrida, pedal, caminhada, treino em casa) |
| Treinos por semana e dias sem treinar | Ajustar o tom (incentivo, retomada) |
| Objetivo declarado no onboarding | Só se for de desempenho ou social (ex.: prova, correr com amigos) |
| Plano (mensal ou anual) | Decide se o cupom é permitido |

O **score não entra no texto**. Ele serve só para o app decidir se envia e qual oferta usar.

## 4. O que a mensagem pode e não pode dizer

**Pode:**

- chamar pelo primeiro nome;
- citar o tipo de treino e um objetivo de desempenho declarado;
- convidar para a oferta permitida, com o prazo real dela;
- usar um tom positivo e curto.

**Não pode:**

- citar score, risco, cancelamento ou renovação;
- usar idade ou sexo para escolher oferta ou tom (LGPD, art. 6º, IX: não discriminação);
- mencionar saúde, peso ou condição física, porque dado de saúde é dado sensível (LGPD, art. 5º, II, e art. 11);
- mencionar locais, rotas ou dados de GPS;
- oferecer desconto, prazo ou benefício que não esteja no campo "oferta";
- prometer resultado ("você vai perder X kg");
- culpar ou pressionar ("você sumiu", "não desista agora").

## 5. Formato da saída

O LLM responde só com este JSON:

```json
{
  "enviar": true,
  "canal": "push",
  "assunto": "Seu próximo desafio começa segunda",
  "texto": "Ana, que tal fechar o mês com o desafio de 6 semanas de corrida? Começa segunda, é só entrar.",
  "oferta": "desafio_6_semanas"
}
```

Limites propostos: push com até 120 caracteres; e-mail com até 600 caracteres. *[a validar pelo grupo]*

## 6. Esqueleto do prompt (CREATE, Aula 1)

```
[Character] Você escreve mensagens curtas de retenção para a Vitaliza, um app de treino por assinatura.
[Request] Escreva uma mensagem para {primeiro_nome}, do segmento {segmento}, convidando para: {oferta}.
[Examples] Exemplo de push bom: "Ana, que tal fechar o mês com o desafio de 6 semanas de corrida? Começa segunda."
[Additions] Tom positivo e direto, em português do Brasil. Mencione o treino favorito: {tipo_treino}.
            Se houver objetivo de desempenho, cite: {objetivo}.
[Type of output] Responda só com o JSON do formato definido, com texto de até {limite} caracteres para o canal {canal}.
[Extras] Nunca cite score, risco, cancelamento, renovação, idade, sexo, saúde, peso ou localização.
         Não ofereça nada além de {oferta}.
```

## 7. Conferência antes de enviar

1. **Antes do LLM:** o app não chama o modelo para quem está na lista de supressão da seção 1.
2. **Depois do LLM:** o app confere se o campo "oferta" é igual à oferta permitida, se o texto respeita o limite de caracteres e se não contém termos proibidos (cancel, score, risco, renovação, idade, peso, %).
3. **Leitura humana:** uma pessoa do grupo lê 20 mensagens geradas antes do uso.
4. **Custo:** medir os tokens dessas 20 mensagens e multiplicar pelo tamanho da lista. O resultado entra no slide 5 como custo da IA.

## Pendências para o grupo

- [ ] Confirmar a definição de saída (decisão 2)
- [ ] Decidir se o cupom entra e em que caso (decisão 3)
- [ ] Threshold e tamanho da lista (slide 4)
- [ ] Tamanho do grupo controle
- [ ] Limites de caracteres por canal
- [ ] Qual LLM o app vai usar (Claude, GPT ou Gemini)

## Fontes

Relatório de Negócios da parte 1 (seções 4, 5 e 7); correção de Tecnologia da parte 1; Aulas 1 e 5 das trilhas de Negócios e Tecnologia.
