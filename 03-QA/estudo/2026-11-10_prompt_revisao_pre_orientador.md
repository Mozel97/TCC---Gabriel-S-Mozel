# Revisão do TCC antes do envio ao orientador

Você vai revisar o meu Trabalho de Conclusão de Curso antes de eu enviá-lo ao orientador.
Quero um relatório dos problemas, cada um com a correção pronta. Não reescreva o texto.

## Contexto

- **Trabalho:** TCC de Engenharia Mecânica da UFRGS, "Análise de vibrações utilizando machine
  learning para detecção de degradação de suspensão veicular", de Gabriel Silva Mozel.
- **Pergunta:** estimar a saúde da suspensão, de 50 a 100 %, só com um acelerômetro no assento
  e a velocidade, sem conhecer a classe de rugosidade da via.
- **Sistema final:** cascata de dois estágios.
  - Estágio 1: regressão logística multinomial, que prevê a classe de via da ISO 8608 (A a
    D). Tem 22 entradas: média e desvio padrão de 10 coeficientes cepstrais do assento, mais
    v e v².
  - Estágio 2: regressão de Ridge com α = 0,01, que prevê a saúde contínua. Tem 26 entradas:
    as 22 do Estágio 1 mais a classe de via em 4 colunas.
- **Treino:** campanha C com velocidades contínuas, de 4.320 simulações, dividida 18/6/6 por
  semente. O teste tem 864 simulações.
- **Dados:** todos de simulação, com um modelo de 20 graus de liberdade.
- **Limite:** 15 páginas de corpo (da Introdução à Conclusão) e 5 de pós-texto.

## Onde estão as coisas

- **Texto:** `01-Documentacao/LaTeX/`, com `main.tex`, os capítulos `2-capitulos/01` a `07` e
  o pós-texto `3-pos-texto/`.
- **Compilação:** compile numa cópia fora da pasta original, com
  `latexmk -r _latexmkrc main.tex`. O TeX Live está em `~/texlive/bin/x86_64-linux`, e a saída
  sai em `build/main.pdf`.
- **Marcas de revisão:** `\apagado{}` é o texto removido (riscado), e `\novo{}` (amarelo) e
  `\azul{}` (azul) são o texto novo.
  - Revise a versão limpa: na cópia, troque `\revisaotrue` por `\revisaofalse` no `main.tex`.
  - Use a versão com marcas só para entender o que mudou.
- **Métricas:** CSV e JSON em `03-QA/metricas/`.
- **Sistema final:** `02-Scripts/Python/pipeline_final/`, com as métricas em
  `modelo/resultados.json`. O Python está em `.venv/`.

## Regras

- **Não altere nada:** não edite nenhum arquivo do TCC, dos scripts ou dos modelos, e não
  retreine modelos. Se precisar rodar algo, desvie as saídas (`TCC_MODELOS`, `TCC_METRICAS`,
  `TCC_LOGS`) para uma pasta temporária.
- **Relatório:** grave em `03-QA/estudo/<data de hoje>_revisao_pre_orientador.md`.
- **Evidência:** todo erro apontado precisa de prova (arquivo e linha, o valor no PDF e o valor
  na fonte). Se não conseguir confirmar, marque como "a verificar" em vez de afirmar.
- **Nada inventado:** não invente referências nem números.

## Decisões já tomadas (não reabrir)

- **Referência retirada:** a configuração de referência, com acelerômetros no assento e no
  chassi, saiu do trabalho. Aponte sobras dela, mas não sugira trazê-la de volta.
- **Dados contínuos:** a comparação entre modelos (Tabela 4) e o teste fora da grade (Figura 6)
  usam a campanha contínua. A grade fixa aparece só no estudo de delineamento (Seções 5.5 e
  6.3).
- **Ott et al. (2026):** não é citado, por decisão do autor.
- **Ponto e vírgula:** o ";" foi trocado por vírgula ou ponto em todo o texto, por um problema
  de codificação no PDF. Não sugira ";".
- **Fator 2 da densidade espectral:** o do gerador de perfis herdado de Fedatto está tratado de
  forma neutra, como pediu o orientador.

## O que revisar, em ordem de prioridade

1. **Números.**
   - Confira cada número do Resumo, do Abstract e dos capítulos 5 a 7 com a fonte em
     `03-QA/metricas/` ou `pipeline_final/modelo/`.
   - O mesmo resultado precisa ter o mesmo valor e a mesma unidade em todo o texto (por
     exemplo, 3,186 p.p., 3,002 p.p. e 6,530 p.p.).
2. **Referências cruzadas e citações:**
   - "??" no PDF;
   - rótulos comentados;
   - remissões a apêndices que não existem mais;
   - citações sem entrada na bibliografia, e entradas nunca citadas.
3. **Coerência.**
   - As Discussões e a Conclusão só podem afirmar o que os Resultados mostram.
   - A Conclusão não pode citar nada que não apareça antes.
   - Grade e contínuo não podem se misturar.
   - Os termos precisam ser uniformes: saúde ou integridade da suspensão, *Ridge* em itálico,
     p.p.
4. **Lógica.** A pergunta da Introdução é respondida? As limitações estão completas e de acordo
   com os testes mostrados?
5. **Figuras e tabelas.**
   - Cada uma deve ser citada no texto antes de aparecer.
   - Confira legendas completas, numeração e unidades.
6. **Clareza.** Aponte:
   - frases longas;
   - frases emendadas por vírgula;
   - repetições;
   - termos técnicos sem definição.

   Proponha versões mais simples.
7. **Língua:** ortografia, concordância e espaços (por exemplo, "Anormalização").
8. **Páginas.** Conte as páginas do corpo na versão limpa. Se passar de 15, proponha cortes
   concretos que não façam perder nenhum resultado.

## Pendências conhecidas

Confirme cada uma e proponha a correção, sem reexplicar o problema.

- "ISO 8606" aparece na Conclusão e no item da via das Limitações (6.6). O certo é ISO 8608.
- Na Fundamentação:
  - `\ref{ap:iso8608}` está quebrado;
  - "A normalização… está no Apêndice A" aponta para um apêndice comentado.
- Na Seção 5.4, "com sensor único" é sobra da configuração de referência.
- No Resumo:
  - o total de 14.400 simulações não inclui as campanhas contínuas;
  - a afirmação sobre o NARX está desatualizada.
- Na última compilação, o corpo tinha 16 páginas.

## Formato do relatório

Comece com um resumo de cinco linhas: o estado geral, o número de problemas por gravidade e as
páginas do corpo.

Depois, três seções:
- **Bloqueadores:** número errado, referência quebrada ou afirmação falsa.
- **Importantes:** coerência, clareza e limite de páginas.
- **Menores:** língua e forma.

Para cada item:
- **Local:** arquivo:linha e seção (por exemplo, `07-conclusao.tex:75`, Conclusão,
  3º parágrafo).
- **Problema:** uma frase.
- **Evidência:** o que está no texto e o que está na fonte.
- **Correção:** o trecho em LaTeX pronto para colar, com o texto antigo em `\apagado{}` e o
  novo em `\azul{}`.

Termine com a lista do que você conferiu e estava correto, para eu saber o que foi coberto.

Escreva em português, com frases curtas.
