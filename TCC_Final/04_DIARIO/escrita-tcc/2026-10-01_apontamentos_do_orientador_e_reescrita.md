# 01/10/2026 — Apontamentos do orientador sobre o artefato e plano de reescrita

Registro dos comentários recebidos do orientador sobre o artefato de 85 páginas,
convertidos em ações. Complementa `2026-09-28_estrutura_final_20_paginas.md`,
que já trazia o orçamento de páginas e os achados da pasta `Revisor/`.

---

## 1. Achado que muda o alvo: o limite oficial é 15 páginas, não 20

O modelo do departamento, `TCC-Mecanica-RELATORIO-2026-1(1).docx`, estabelece:

> "O limite máximo de 15 páginas deve ser respeitado para o texto (vermelho),
> compreendido da INTRODUÇÃO à CONCLUSÃO, seguidos de no máximo mais 5 páginas
> para o pós-texto (verde)."

O orçamento por capítulo enviado pelo orientador soma **20 páginas de corpo**
(1 + 2 + 5 + 2 + 6 + 3 + 1), o que excede o limite oficial em cinco páginas. As
duas leituras possíveis:

1. "20 páginas" significa o documento pelo padrão da norma, 15 de corpo mais 5 de
   pós-texto, e o orçamento por capítulo foi escrito sem conferir a soma;
2. o orientador autoriza 20 páginas de corpo, acima da norma.

**Pendente de confirmação.** A primeira versão foi escrita na proporção do
orçamento dele. Se valer o limite de 15, a redução é proporcional, por fator
0,75: introdução 0,75 · revisão 1,5 · fundamentação 3,75 · metodologia 1,5 ·
resultados 4,5 · discussões 2,25 · conclusão 0,75.

### Formato oficial, extraído do modelo

Times New Roman 12 · espaçamento 1,0 linha · tabulação de 1 cm · texto
justificado · A4 · margens superior e esquerda de 3 cm, demais de 2 cm · títulos
de capítulo separados do texto por um espaço simples · redação sempre impessoal.

---

## 2. Linguagem e alcance das afirmações

| # | Apontamento | Ação |
|---|---|---|
| 1 | Linguagem causal ou operacional mais forte do que o estudo demonstra. O trabalho trata de degradação simulada, não de antecipação de falhas reais | Adotar a formulação sugerida: "contribuindo para estratégias de manutenção preditiva e para a identificação de degradações antes de níveis críticos" |
| 2 | "Sem instalar sensores no veículo" é incorreto: o telefone contém o acelerômetro usado na medição | Adotar: "dispensa a instalação de sensores dedicados no chassi ou na suspensão, utilizando apenas o acelerômetro de um telefone posicionado no assento e a informação de velocidade" |
| 3 | A conclusão deve responder à questão de pesquisa e qualificar o alcance | Usar "nos cenários numéricos avaliados". Não afirmar viabilidade em campo sem validação experimental com veículo real, ocupantes diversos, sensores reais e perfis medidos |
| 4 | Acurácia de 100 % descrita como "perfeita" | Adotar: "não foram observados erros no conjunto de teste (acurácia de 100,00 %)". A formulação não extrapola para casos não testados |
| 5 | "Todas as predições dentro de uma faixa" confunde regressão com classificação | Adotar: "nenhuma estimativa, após discretização, ficou a mais de uma faixa da classe correspondente" |

---

## 3. Estrutura

| # | Apontamento | Ação |
|---|---|---|
| 6 | Seis objetivos específicos são muitos para 20 páginas | Consolidar em quatro: implementar e verificar o modelo; gerar o banco de dados e extrair atributos; treinar e comparar os modelos; avaliar a capacidade de estimar a degradação |
| 7 | "Organização do trabalho" ocupa espaço | Suprimir |
| 8 | Falta seção claramente identificada como revisão bibliográfica, separada da fundamentação teórica | Capítulo 2 próprio, com no máximo três páginas |
| 9 | Seção 2.10, delineamento experimental, é conteúdo metodológico | Mover para a Metodologia, condensado nos princípios aplicados: agrupamento por semente, separação treino e teste, linha de base, permutação e validação cruzada |
| 10 | "Caso de Estudo" se sobrepõe à Metodologia | Fundir. Fluxo único: modelo, geração das vias, degradações e velocidades, atributos, treino e teste, métricas |
| 11 | Resultados ocupam cerca de 28 páginas | Selecionar seis blocos: justificativa do domínio espectral, Estágio 1, Estágio 2, sensor único contra dois sensores, um ou dois estudos de robustez, validação final. Depuração, versões anteriores e modelos excluídos vão ao apêndice |
| 12 | Notas sobre versões anteriores no corpo | Retirar. O texto final apresenta apenas a versão validada |
| 13 | Seção 5.9, modelos excluídos | Reduzir a uma tabela curta de modelos avaliados com a justificativa da escolha |
| 14 | Conclusão ocupa cerca de 9 páginas | Reduzir a uma ou duas: objetivo, quatro a seis resultados quantitativos, resposta sobre viabilidade no âmbito simulado, limitações principais, três a cinco trabalhos futuros |
| 15 | Seção 6.2, sistema do treinamento à operação, está na conclusão | Mover para Metodologia ou apêndice. Na conclusão, resumir a arquitetura em três ou quatro frases |
| 16 | Numeração duplicada: duas subseções 6.2.3 | Resolvido pela reorganização |
| 17 | Implementação em campo apresentada como validada | Apresentar como trabalho futuro ou protocolo proposto |
| 18 | Subsubseções por contribuição | Condensar em um parágrafo único |
| 19 | Limitações extensas | Selecionar de quatro a seis: dados exclusivamente simulados, hipótese de degradação conjunta de rigidez e amortecimento, ocupante único, ausência de validação experimental, faixa de degradação e velocidade, sensibilidade a ruído e taxa de amostragem |

---

## 4. Fundamentação teórica

| # | Apontamento | Ação |
|---|---|---|
| 20 | Figura 2, dos graus de liberdade, precisa ser refeita, e a explicação deve estar nos parágrafos | Refazer a figura. Descrever os vinte graus no texto corrido, não só na legenda |
| 21 | Seção 2.2, Newmark, detalhada demais | Manter a equação de movimento, os parâmetros de Newmark, o passo de integração e justificativa breve. A convergência em um parágrafo e uma figura, ou no apêndice |
| 22 | Modelo de degradação: reduzir rigidez e amortecimento na mesma proporção é hipótese de modelagem, não representação geral. Defeitos reais, como vazamento, perda de gás, mola danificada, folga e bucha, afetam parâmetros distintos | Declarar o defeito idealizado explicitamente e tratar a generalização como limitação. **É o apontamento mais importante desta leitura**, e converge com o achado da sabatina: com só o amortecedor a 50 %, o sistema lê 97,2 % de saúde |
| 23 | A compensação entre rigidez e amortecimento apresentada como resultado geral | Qualificar como previsão para a hipótese adotada |
| 24 | Seção 2.5, MFCC, extensa | Conservar motivação, fluxo de cálculo e a adaptação de 0,5 a 50 Hz. Normalização do periodograma, dependência de hardware e derivação vão ao apêndice |
| 25 | Seção 2.8, aprendizado informado pela física, com espaço equivalente ao método final | Resumir em poucas linhas, já que foi testado e não escolhido |

---

## 5. Redação, item por item

| # | Apontamento | Ação |
|---|---|---|
| 26 | **Travessões em todo o texto, indicativo de uso de IA** | Eliminar todos. Vírgula, ponto, dois pontos ou parênteses no lugar |
| 27 | "através de" em sentido instrumental | "por meio de" ou "com". Caso citado: "é modelado por meio de uma abordagem de massas concentradas" |
| 28 | Maiúscula depois de equação | Minúscula: "onde [M], [C] e [K] são". Verificar em todas as equações |
| 29 | "onde N é a frequência espacial" | Minúscula, pois dá continuidade sintática à equação |
| 30 | Pronome "ela" ambíguo | "Essa verificação não foi apenas uma formalidade: durante esse processo identificou-se..." |
| 31 | Frase nominal isolada | Integrar ao parágrafo: "Cabe ressalvar o alcance desta verificação: ..." |
| 32 | "14 400 simulações independentes" | Incorreto em sentido estatístico: os seis níveis de degradação de um mesmo par de classe e velocidade compartilham a realização de via, constituindo experimento pareado. Retirar "independentes" e descrever o pareamento |
| 33 | "acima de 50 Hz não há dinâmica relevante" | Afirmação absoluta. Usar "acima de 50 Hz a dinâmica de interesse deste estudo é considerada desprezível" |
| 34 | Matriz de confusão em problema de regressão | Deixar explícito que erro absoluto médio, R² e ρ são as métricas principais, e que matriz de confusão e F1 após discretização são complementares, para interpretação por faixas |
| 35 | Figura 16, matriz de confusão | Boa figura. Explicar em duas ou três frases como ler linhas, colunas, diagonal e erros adjacentes, sem repetir a tabela de métricas no corpo |

---

## 6. O que fica preservado conforme pedido

O **resumo** e a **abertura da introdução** foram escritos manualmente pelo autor
e entram no documento sem alteração. Duas observações a levar ao orientador:

1. O resumo atual encerra em "a cascata supera Random Forest, LSTM, NARX e redes
   informadas pela física", sem a **conclusão qualitativa** que a norma do resumo
   exige. Falta uma frase final, e ela precisa trazer a condição: nos cenários
   numéricos avaliados.
2. A abertura da introdução tem erros de digitação a conferir: "contates
   evoluções", "automatização dos meios automotivos buscam por mais sistemas de
   transporte mais inteligentes", e "(full car)integrado" sem espaço.

---

## 7. Estado da primeira versão

Gerada em `TCC_Final/LATEX_TCC/TCC_Gabriel_Mozel_20paginas.docx`, no formato oficial
do departamento, na proporção do orçamento do orientador.

### Conformidade de formato

Página A4, margens superior e esquerda de 3 cm e demais de 2 cm, Times New Roman
12, espaçamento simples, recuo de primeira linha de 1 cm, texto justificado,
redação impessoal.

### Estrutura entregue

| Capítulo | Palavras | Figuras | Tabelas | Alvo do orientador |
|---|---|---|---|---|
| 1 Introdução | 658 | 0 | 0 | 1 pág. |
| 2 Revisão bibliográfica | 751 | 0 | 1 | 2 pág. |
| 3 Fundamentação teórica | 2 118 | 2 | 2 | 5 pág. |
| 4 Metodologia | 1 062 | 1 | 1 | 2 pág. |
| 5 Testes numéricos e comparação | 2 069 | 4 | 5 | 6 pág. |
| 6 Discussões | 1 793 | 0 | 0 | 3 pág. |
| 7 Conclusão | 630 | 0 | 0 | 1 pág. |
| **Corpo** | **9 081** | **8** | **9** | **20 pág.** |

Estimativa de 19 a 20 páginas de corpo. A paginação exata precisa ser conferida
no Word, pois o ambiente de geração não dispõe de renderizador.

### Verificações automatizadas aprovadas

- **Zero travessões** em todo o documento, incluindo células de tabela.
- Ausentes: "através de", "merece registro", "Registre-se", "determinante",
  "decisiva", "perfeita", "simulações independentes", "custo marginal",
  "segurança ativa".
- Presentes as treze formulações exigidas pelo orientador, entre elas "dispensa a
  instalação de sensores dedicados", "nos cenários numéricos avaliados", "não
  foram observados erros", "a mais de uma faixa da classe correspondente", "antes
  de níveis críticos", "por meio de", "onde [M], [C] e [K] são", "é uma hipótese
  de modelagem", "pareado dentro de cada grupo".
- Numeração sequencial e sem órfãs: 8 figuras, 9 tabelas, 8 equações; todas as
  chamadas no texto têm destino.
- **25 valores numéricos conferidos** contra os artefatos de treinamento, entre
  eles 3,19 · 0,949 · 0,979 · 82,52 · 2,26 · 0,973 · 0,985 · 92,94 · 99,91 ·
  3,29 · 18,66 · 15,08 · 6,53 · 2,70 · 3,00 · 47,16 · 3,81 · 97,2 · 2,57.

### Decisões de conteúdo tomadas na redação

- Os estudos de robustez foram alocados no **Capítulo 5**, como Seção 5.8, por
  serem testes numéricos; o Capítulo 6 discute a implicação do delineamento sem
  repetir os números.
- O **Caso de Estudo** foi fundido à Metodologia, e o delineamento experimental
  saiu da Fundamentação para a Seção 4.4.
- A Seção 6.3 traz a verificação exploratória de mola e amortecedor separados,
  rotulada como verificação de mecanismo e não como campanha, com os valores de
  97,2 % e 95,4 % de saúde lida para amortecedor a 50 % e a 75 %.
- A Seção 6.6 compara com a literatura e declara explicitamente que o resultado
  **não estabelece superioridade** sobre os métodos existentes, por ser obtido em
  simulação e sob hipótese de degradação mais favorável.
- O limite de 15 páginas do modelo oficial, discutido na Seção 1 desta entrada,
  **não foi aplicado**: o documento segue o orçamento de 20 páginas do orientador.

### Trechos preservados conforme pedido

O resumo entra com 193 palavras, igual ao texto escrito manualmente, com acréscimo
apenas do ponto final. A abertura da introdução é preservada, com dois ajustes
mínimos: o espaço ausente em "(full car)integrado" e a conclusão da frase que
terminava em "Este", interrompida no texto enviado.

### Pendências que dependem de terceiros

- confirmar se o limite é de 15 ou de 20 páginas de corpo;
- refazer a figura dos graus de liberdade (apontamento 20); no documento atual os
  vinte graus são descritos nos parágrafos da Seção 3.1, e a figura esquemática do
  conjunto entra como Figura 1;
- preencher coordenador, orientador, comissão de avaliação e área de concentração
  na capa e na folha de dados;
- atualizar o sumário no Word, que entra como campo automático;
- conferir os erros de digitação da abertura da introdução: "contates evoluções" e
  "automatização dos meios automotivos buscam por mais sistemas de transporte mais
  inteligentes";
- acrescentar ao resumo a conclusão qualitativa que a norma exige, com a condição
  "nos cenários numéricos avaliados";
- decidir o destino de `main.tex`, que segue intitulado "Processo de Dados e BI".
