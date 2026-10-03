# 02/10/2026 — Ajuste às 15 páginas e revisão do texto contra os dados

Pedido: ajustar o texto ao limite oficial (15 páginas da Introdução à Conclusão,
até 5 de pós-texto) com a distribuição 1, 1, 4, 1, 5, 2 e 1 páginas, e revisar o
que foi escrito, sem afirmação que os dados não sustentem.

---

## 1. Resultado em números

Medido no PDF real, compilado com XeLaTeX (TeX Live 2026) e Times New Roman, a
mesma cadeia do Overleaf:

| capítulo | páginas | alvo |
|---|---|---|
| Introdução | 0,87 | 1 |
| Revisão bibliográfica | 0,96 | 1 |
| Fundamentação teórica | 4,11 | 4 |
| Metodologia | 1,10 | 1 |
| Testes numéricos | 4,96 | 5 |
| Discussões | 2,06 | 2 |
| Conclusão | 0,74 | 1 |
| **corpo** | **14,82** | **15** |

- Folga: 8,6 linhas ao pé da página 15.
- Pós-texto: 3 páginas (referências e apêndices A e B).
- Nenhuma linha estourando a margem (overfull) e nenhuma referência indefinida.
- Toda figura e tabela fica no capítulo que a cita, na ordem de citação.

## 2. Correções de conteúdo

Cada uma foi conferida no arquivo indicado.

1. **Varredura de velocidade (5.8).** O texto dizia "3,69 com níveis de saúde
   também inéditos". Na verdade, 3,69 é a média nas nove velocidades fora da grade,
   e a saúde da varredura é 70 e 90 %, níveis de treino. A varredura tem quatro
   registros por ponto, nas vias B e C. O texto agora dá 3,24 p.p. sobre a grade e
   76,44 entre os pontos para o modelo de grade, e 3,69 e 3,81 para o contínuo.
   Fontes: `varredura_velocidade.csv` e `Python/herbert/figuras_fundamentacao.py`.
2. **Robustez à aquisição (5.8).** O texto dizia que a verificação "sustenta a
   variante genérica", mas omitia o principal: com ruído branco de 100 e 300 µg/√Hz,
   o erro do sistema final sobe de 1,64 para 8,7 e 14,6 p.p. A variante genérica
   fica em 2,4 e 2,9. Agora isso está no texto, nas limitações e na conclusão.
   Fonte: `robustez_aquisicao.csv`.
3. **Buraco na via (6.6).** O "−7 p.p." era uma média que escondia o caso
   relevante: em 2 de 18 registros (via B, saúde 100 %), o Estágio 1 trocou a
   classe e o erro foi de 89 e 101 p.p. Nos demais, o deslocamento foi de +1 a
   +6 p.p. Fonte: `sabatina_confundidores.csv`.
4. **Figura do sistema final (Figura 5).** A legenda e o texto falavam em "saúde
   estimada contra verdadeira e histograma dos resíduos, sem saturação nas
   extremidades", mas a imagem são duas matrizes de confusão. A figura passou a
   ter só a matriz do Estágio 2, porque a do Estágio 1 já é a Tabela 3. O texto
   agora descreve o que a matriz mostra: 47 dos 144 registros de 100 % caem na
   faixa de 90 %, e a estimativa média nesse nível é 96,8 %. Fonte nova:
   `vies_por_nivel_vcont.csv`, gerado por `01_CODIGO/analise/Vies_por_Nivel.py`,
   que confere o erro médio contra o JSON do modelo.
5. **Figura da cascata (Figura 4).** A imagem antiga mostrava a referência com LSTM
   no Estágio 1, erros de 2,58 e 4,06 p.p. (anteriores à correção do simulador) e
   o título "a classe da via é predita, nunca informada", sendo que a referência da
   Tabela 7 usa a classe informada. A figura foi redesenhada com a cascata vigente.
6. **Figura fora da grade (Figura 6).** Os eixos diziam "Degradação" para valores de
   saúde. A legenda agora diz que são modelos de dois acelerômetros e de grade
   fixa, e o texto diz que a comparação usa a versão original do teste.
7. **Campanhas (4.2).** As 14 400 simulações já incluem as 432 fora da grade; o
   texto dizia "acrescenta". A campanha C do banco é a de seis velocidades fixas.
   A C e o teste fora da grade foram refeitos com velocidades contínuas, versões
   que sustentam o sistema final. Fonte: `08_catalogo_de_dados.md`.
8. **Tabela 5.** O sobreajuste da Ridge é −0,018, e não −0,017
   (`comparacao_modelos.csv`). Em 5.4, a frase "a mesma ordenação" foi trocada por
   "a ordenação por acerto exato": no erro discretizado, os dois Random Forest
   trocam de posição na configuração de sensor único.
9. **Modelo (3.1).** "Cabeça, tronco e membros" passou a "doze massas da pelve à
   cabeça", como em `02_fundamentacao_modelo_fisico.md`.
10. **MFCC (3.5).** "50 Hz corresponde ao limite superior da banda de áudio" passou
    a "eixo multiplicado por 160, 50 Hz ↔ 8 kHz", como está em `mfcc.py`. "Deriva"
    passou a "deriva e desvio de zero do sensor".
11. **Introdução.**
    - "Qualquer telefone mede a algumas centenas de hertz" passou a "da ordem de
      100 Hz ou mais".
    - A velocidade não é desconhecida, porque é entrada do modelo; só a classe de
      via é.
12. **Afirmações sem teste.**
    - "A restrição decorre da hipótese e não do método" (6.2) virou a constatação
      de que um modelo treinado só com amortecimento degradado não foi avaliado.
    - "Por três fatores" passou a "três fatores contribuem".
    - "Nada acrescenta" passou a "pouco acrescenta".
    - "Mais de uma ordem de grandeza" passou a "mais de vinte vezes"
      (76,44 / 3,24).
13. **Conclusão.**
    - "Pressão dos pneus" passou a "rigidez dos pneus", que é o que foi testado.
    - O telefone aparece como exemplo de acelerômetro rigidamente acoplado.
    - A contribuição da escala mel foi escrita sem relação causal forte.
    - O ruído do sensor foi incluído entre as dependências.

## 3. Figuras

`Python/Figuras_LaTeX.py` regera as sete figuras do LaTeX a partir dos dados
gravados, sem simular de novo, e grava direto em `0-figuras/` do template:

- sem título dentro da imagem, porque o título é a legenda;
- vírgula decimal e sinal de menos tipográfico;
- sem travessões;
- "saúde" onde o valor é saúde;
- notação `s/100` no esquema do modelo.

A cascata, a matriz e a varredura foram desenhadas com fonte de cerca de 6 a 7 pt
na largura impressa. O script confere que as médias da Figura 6 batem com
`teste_fora_da_grade.csv`: a diferença foi de 3·10⁻¹⁴.

## 4. O que fica para o autor

1. **Resumo**, escrito à mão (abstract igual):
   - "desloca a resposta em frequência **sem alterar sua amplitude**": o valor
     eficaz cai 7,5 % (Figura 3).
   - "a via é identificada com **99,9 %**" nas 864 simulações: no teste foram
     100 %; 99,9 % é da validação cruzada.
   - "**todas** as predições dentro de uma faixa de 10 p.p.": o maior erro é
     10,22 p.p., e 99,88 % ficam até 10. A afirmação correta é "nenhuma a mais de
     uma faixa após discretização".
   - Falta a conclusão qualitativa: âmbito simulado e sensor rigidamente acoplado.
   - "**qualquer** smartphone" contrasta com a sensibilidade ao ruído MEMS.
2. Corrigir "contates evoluções" na abertura da Introdução.
3. Preencher `dados.tex` (orientador, banca, data) e os agradecimentos.
4. Redesenhar a figura dos graus de liberdade: a notação foi corrigida, o desenho
   não.
5. Nas referências, os títulos oficiais das ISO 2631-1 e 8608 têm travessões.
   Mantidos por serem o título oficial.
6. As figuras do relatório (espectro, MFCC, modelo, fora da grade) ficam com fonte
   de 4 a 5 pt na largura usada. Para ampliar, seria preciso redesenhá-las mais
   estreitas.
