# 15/09/2026 (2) — Versão definitiva dos resultados: uma execução só no Resumo, no Abstract, nas tabelas e na conclusão

Ponto levantado na sabatina da manhã (Seção 4 da entrada anterior): **o Resumo
dizia 3,21 p.p. e o Abstract, 4,06 p.p.** Pedido: conferir qual é a execução
definitiva e fazer o Resumo, o Abstract, as tabelas e a conclusão usarem
exatamente a mesma versão dos resultados.

---

## 1. Diagnóstico: três execuções do mesmo sistema misturadas no texto

| execução | gerada em | erro | ±1 faixa | onde aparecia |
|---|---|---|---|---|
| campanha em grade de velocidades, **antes** da correção do simulador | 03/09 18:15 | 4,06 p.p. | 99,88 % | **Abstract**, **Figura 16**, e o `so_assento_mfcc.json` que estava em `03_RESULTADOS/metricas/` |
| campanha em grade, depois da correção | 10/09 08:49 | 3,21 p.p. | 100,00 % | Resumo, Tabelas 13, 20, 24 e 25, Seção 6.1, Apêndice B.2 — arquivo só em `Python/models/` |
| **campanha de velocidades contínuas**, depois da correção | 10/09 13:05 | **3,19 p.p.** | 100,00 % | Tabela 14 e validação cruzada (5.5.1) |

A causa do 4,06 no Abstract é de rastreabilidade: os arquivos de métricas em
`TCC_Final/03_RESULTADOS/` nunca foram atualizados depois de 10/09. Quem lia o
arquivo que o Apêndice A.9 indicava encontrava a execução anterior à correção. O
mesmo valia para `regressao_regressao_mfcc.json` (2,58 p.p. em disco, 2,25 no
texto) e para os dois arquivos da grade de 5 p.p.

Havia ainda duas inconsistências internas às tabelas:
- **Tabela 22**: a linha Total (2,83 / 5,85 / 3,98) era anterior à correção; as
  linhas por nível, as Figuras 22 e 23 e o `teste_fora_da_grade.csv` são de 10/09
  e dão 2,47 / 5,86 / 3,00.
- **Seção 5.6.2 e Tabela B.2**: "2,23 p.p., 45,90 %, F1 0,463" combinava o
  erro **após arredondamento** da execução de 10/09 (2,23) com a acurácia e o F1
  da de 03/09. A execução de 10/09 dá 2,66 p.p. de erro contínuo, 58,65 % e F1
  0,588.

## 2. Decisão: a execução definitiva é a de velocidades contínuas

`so_assento_mfcc_vcont`, gerada em 10/09 às 13:05. Três razões, todas do
próprio trabalho:

1. **É o sistema que o texto descreve.** A Tabela 26 (Seção 6.2.1) define o
   treinamento do sistema final como "6 velocidades sorteadas em 20 a 120 km/h…
   nenhuma velocidade do teste aparece no treinamento imediato". Isso é a
   campanha contínua, não a grade.
2. **É o modelo que o sistema usa.** `06_EXEMPLOS/diagnosticar.py --modelo final`
   carrega `so_assento_mfcc_vcont`.
3. **O modelo da grade é o que a Seção 5.6.3 mostra falhar** entre as próprias
   velocidades de treino (23,70 p.p. na campanha fatorial; 48,78 fora da grade de
   velocidades). Reportar o erro dele como resultado principal contradiz a seção
   que justifica a mudança de delineamento.

A diferença numérica é pequena (3,19 contra 3,21), menor que o desvio entre
dobras (0,04 p.p.), e não muda nenhuma conclusão. O que muda é que cada número
passa a ter uma origem só.

## 3. Números da versão definitiva

Todos sobre o conjunto de teste da campanha contínua (sementes 3400 a 3900,
864 simulações), salvo indicação:

| grandeza | sistema final (assento) | referência (chassi + assento) | arquivo |
|---|---|---|---|
| Estágio 1, teste | 100,00 %, F1 1,0000 | — | `so_assento_mfcc_vcont.json` |
| Estágio 1, treino | 99,96 % (1 erro em 2592) | — | idem |
| Estágio 1, validação cruzada | 99,91 ± 0,15 % | — | `linhas_de_base.json` |
| erro absoluto médio | **3,19 p.p.** | **2,26 p.p.** | `so_assento_mfcc_vcont.json`, `regressao_mfcc_vcont.json` |
| erro em validação cruzada (classe predita) | 3,29 ± 0,11 p.p. | — | `linhas_de_base.json` |
| R² / Spearman | 0,949 / 0,979 | 0,973 / 0,985 | idem |
| acerto exato (6 faixas) | 82,52 % | 92,94 % | idem |
| dentro de ±1 faixa | 100,00 % (nenhuma erra por mais de uma) | 100,00 % | idem |
| F1 após discretização | 0,827 | 0,930 | idem |
| **fora da grade em saúde e velocidade** (432 sim.) | **3,00 p.p.** | **2,38 p.p.** | `teste_fora_da_grade_vcont.csv` (novo) |

O teste fora da grade foi **refeito hoje** com os dois modelos definitivos
(`01_CODIGO/analise/Teste_ForaDaGrade_vcont.py`), sobre a campanha
`Python/dados/mfcc_offgrid_vcont` (sementes 8000–8200): graus de 55 a 95 % e
velocidades sorteadas continuamente, ausentes do treino. Os dois modelos usam a
mesma cascata, com a classe predita pelo Estágio 1 do sistema final, como em
`Erro_por_Condicao.py`. Resultado: via 100 % certa, 432 valores distintos em
cada modelo. É um teste mais exigente que o da Tabela 22, que é fora da grade
só em saúde.

O chassi compra **0,93 p.p.** de erro e **10,4 p.p.** de acerto exato, e não
mais 1,5 p.p. e 19 p.p. A comparação antiga opunha o sistema final numa campanha
à referência noutra.

## 4. O que foi alterado

**Relatório** (`LATEX_TCC/TCC_artefato_revisado.html`, cópia anterior em
`.bak-antes-v11`; 40 substituições, cada uma exigindo o trecho exato; PDF e DOCX regerados com `Python/herbert/exportar_documento.py`):

| onde | antes | depois |
|---|---|---|
| Resumo | 3,21 p.p.; 100,00 % | 3,19 p.p. (3,29 ± 0,11 em validação cruzada); 100,00 % (99,91 ± 0,15 %) |
| Abstract | **4,06 p.p.; 99,88 %** | igual ao Resumo, palavra por palavra |
| Tabela 13 e texto da 5.5 | 3,21 / 0,946 / 0,977 / F1 0,826; "uma única erra por mais de uma faixa" | 3,19 / 0,949 / 0,979 / 0,827; "nenhuma erra" |
| Figura 16 | regerada de `so_assento_mfcc_vcont.json` | antes vinha da execução de 03/09 (71 % de acerto exato) |
| 5.5 | "A cascata não introduz erro algum" | "propriedade da partição", com remissão a 5.5.1 |
| 5.5.1 | "3,19 contra os 3,21 da Tabela 13" | a Tabela 13 é a mesma campanha; 3,21 citado como campanha em grade |
| Tabela 16 | legenda sem campanha | "campanha em grade; na contínua, 2,26 p.p. (Tabela 20)" |
| 5.6.2 | 2,23 / 45,90 % / 0,463 / ρ 0,965; 71,4 → 45,9 % | 2,66 / 58,65 % / 0,588 / ρ 0,980; 82,5 → 58,6 % |
| Tabela 20 e 5.7 | 3,21 × 2,25 em campanhas diferentes; "compra 1,5 p.p., de 4,06 para 2,25"; "Não há perda por cascata: o Estágio 1 acerta 100 %" | 3,19 × 2,26 na mesma campanha; 0,93 p.p.; frase da cascata reescrita |
| Tabela 22 e 5.8.2 | Total 2,83 / 5,85 / 3,98; "2,83 contra 2,25, diferença de 0,25"; fator 2,1 | 2,47 / 5,86 / 3,00; "2,47 contra 2,25, diferença de 0,22"; fator 2,4; legenda da Figura 23 corrigida (a linha é da referência, não do final) |
| Tabela 24 e 5.8.4 | 3,21 / 3,44\* / 3,00 × 2,25 / 2,43 / 2,47; "4,06 e 3,00, diferença de 0,08" | 3,19 / 3,00 / não executada × 2,26 / 2,38 / 2,43 (histórico); "3,19 e 3,00" |
| 6.1 | 3,21; "uma única em 864"; "3,98 contra 3,21, diferença de 0,08"; referência 2,25 / 2,43 / 2,47; "1,5 p.p. e 19 p.p." | 3,19 com intervalos; "nenhuma"; "3,00 contra 3,19"; referência 2,26 / 2,38; "0,93 p.p. e 10,4 p.p." |
| 6.3.3 | (2,83 contra 2,25) e 5,85 | (2,47 contra 2,25) e 5,86 |
| Tabela 25 | "classifica sem erro em todos os conjuntos"; 3,21 | "não erra em validação e teste, 1 em 2592 no treino"; 3,19 e intervalos |
| A.9, B.2, B.4, B.7 | rastreamento para o arquivo de 03/09 | rastreamento para os arquivos de 10/09; B.4 passa a registrar a versão definitiva; B.7 registra esta passada |
| Apêndice A, tabela de programas | "Sistema final — 3,21 p.p." | 3,19 p.p. |
| Apêndice B, parágrafo do erro após arredondamento | "Na Tabela 13, o erro contínuo é de 3,21 p.p." | 3,19 p.p. (1,75 após arredondamento, igual nas duas execuções) |
| 5.8.1 | "2,43 p.p. externos consistente com os 2,25 p.p. do teste interno" — versões diferentes | comparado aos 2,58 p.p. dos mesmos modelos anteriores à correção |

**Arquivos de resultados** — substituídos pelas cópias de `Python/models/`
geradas em 10/09 (conferidas com `diff -rq`):

- `03_RESULTADOS/metricas/`: `so_assento_mfcc.json`, `so_assento_mfcc_5pp_f10.json`,
  `regressao_regressao_mfcc.json`, `regressao_regressao_mfcc_5pp_f10.json`;
  novos `so_assento_mfcc_vcont.json`, `regressao_mfcc_vcont.json`,
  `teste_fora_da_grade_vcont.csv`.
- `03_RESULTADOS/modelos_treinados/`: `so_assento_mfcc`, `so_assento_mfcc_5pp_f10`,
  `regressao_mfcc`, `regressao_mfcc_5pp_f10`; novo `regressao_mfcc_vcont`.
- `Python/Figura_ModeloFinal_SoAssento.py` passa a ler `so_assento_mfcc_vcont.json`.

## 5. O que não mudou, e por quê

- **Tabelas 8 a 11, 17 e a Seção 5.6.** São estudos feitos sobre a campanha em
  grade (comparação entre famílias, resolução da grade, comprimento do quadro).
  Comparam configurações **dentro** de uma mesma campanha e continuam
  internamente consistentes; o texto já as identifica como campanha em grade.
  Refazê-las sobre a campanha contínua é o item "regeração das campanhas
  restantes" dos trabalhos futuros.
- **Tabela 21 (validação externa, 48 simulações).** Continua como registro
  histórico: anterior à correção, sem o sistema final, sem os arquivos em disco.
  Na Tabela 24 aparece marcada assim, fora da versão definitiva.
- **Tabela 15 (validação cruzada).** Já era da campanha contínua. O 3,21 ± 0,04
  dela é a média das dobras com a classe real — coincidência numérica com o
  3,21 da grade, não o mesmo número.
- **`main.tex` e `sections/*.tex`.** Continuam desatualizados em relação ao
  HTML, como já registrado; o HTML é a fonte do PDF e do DOCX.
- **A Seção 2.2.1 (Δt)**, item 3 da sabatina, não é uma questão de versão dos
  resultados e fica para outra passada.

## 6. Como conferir

```bash
# nenhum valor de execução anterior deve restar no texto do sistema final
grep -o "4,06\|4.06\|99.88\|2,83 contra\|3,98 contra\|uma única erra" TCC_Final/LATEX_TCC/TCC_artefato_revisado.html
# o Resumo e o Abstract devem trazer 3,19 / 3.19
python TCC_Final/01_CODIGO/analise/Teste_ForaDaGrade_vcont.py     # 3,00 e 2,38 p.p.
```
