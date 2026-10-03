# 02/10/2026 — Ciclo de verificação: o texto de 20 páginas contra os dados

Pedido: melhorar o texto a partir do relatório anterior do revisor, rodar o revisor
com o prompt atualizado, verificar se cada mudança é necessária e repetir o ciclo,
respeitando o limite de 20 páginas e o prazo de dois meses, sem afirmação que os
dados não sustentem.

O relatório completo está em
`Revisor/Relatório de revisão do TCC_2026-10-02_ciclo_de_correcao.md`.

---

## 1. Resultado em números

- **29 passagens** do texto estavam em desacordo com os dados, o código ou os PDFs
  citados. Todas corrigidas. A maioria havia sido introduzida na redação assistida
  das versões anteriores.
- **7 capítulos com 1, 2, 5, 2, 6, 3 e 1 páginas**, exatamente o orçamento do
  orientador, total 20, com 5,2 linhas de folga.
- **2 simulações leves**, ambas salvas no repositório.

## 2. Os erros de maior consequência

1. **Tabela 2 fabricada por escala.** Os valores 1,50 → 1,06 Hz vinham da raiz de
   um oscilador isolado, apresentados como solução do problema de autovalores. A
   análise modal real, que a própria versão longa já continha, dá 1,60 → 1,36 Hz
   no modo 2 e 9,30 → 8,54 Hz no salto da roda.
2. **Tabela de comparação de modelos com números de antes da correção do
   simulador.** A Ridge tem F1 0,949 e erro 0,51 p.p., não 0,904 e 0,96.
3. **Paráfrases bibliográficas sem base.** Băicoianu (2022) não diagnostica estado:
   constrói modelo substituto. Ott (2025) classifica por velocidade de roda e
   valida em veículo real. Folz e Menegazzo usam MFCC, o que o texto omitia.
4. **Passo de integração justificado por critério que ele não atende.** O modo mais
   alto, a 237 Hz, recebe 4,2 pontos por período. Substituído por medição direta.
5. **Referência de dois sensores apresentada como usando a classe predita.** Usa a
   classe verdadeira; a comparação continua válida porque o Estágio 1 não erra no
   teste.

## 3. Arquivos novos de dados e código

| Arquivo | Conteúdo | Sustenta |
|---|---|---|
| `01_CODIGO/analise/Analise_Modal.py` | autovalores, rastreio por MAC, ζ por modo complexo, efeito da massa do ocupante | Tabela 2, Seções 3.3 e 3.4 |
| `03_RESULTADOS/metricas/analise_modal.csv` | saída do anterior | idem |
| `01_CODIGO/analise/Sensibilidade_Passo.py` | saúde estimada com passo de 1 e de 0,1 ms, dez casos | Seção 3.3 |
| `03_RESULTADOS/metricas/sensibilidade_passo.csv` | saída do anterior: máximo 0,54 p.p., média 0,25 | idem |

A razão de amortecimento do modo 4 sai como não definida (`NaN`) em
`analise_modal.csv`: o modo é fortemente complexo (MAC 0,69 a 0,75) e a
associação por frequência mais próxima dava valores enganosos.

## 4. Ferramentas de verificação criadas

- **Harness com citações reais.** O harness de paginação passou a renderizar cada
  `\cite` e `\citeonline` no comprimento ABNT lido do `.bib`. Antes usava
  marcadores curtos e subestimava o corpo em cerca de 8 linhas.
- **Medida de folga real.** A folga é medida pela posição da última linha de texto
  na página, excluindo o número de página, e não pela contagem de linhas.

## 5. Decisões de não fazer

Amortecedor não linear, outro veículo, curvas, agregação por mediana e refazer o
estudo de comprimento de quadro foram avaliados e descartados: cada um exige novo
modelo ou novo treinamento, incompatível com o prazo, e o texto foi ajustado para
declarar a limitação em vez de depender do resultado.

## 6. Pendências do autor

O resumo, escrito à mão, diverge do corpo em quatro pontos listados no relatório do
revisor, Seção 5: amplitude "sem alterar", smartphone sem acoplamento rígido,
99,9 % aplicado ao conjunto de teste, e a forma "todas as predições dentro de uma
faixa". Falta também a conclusão qualitativa exigida pela norma. O abstract
acompanha o resumo.
