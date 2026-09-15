# 14/09/2026 (2) — Tutorial, exemplos, espectro por grau e todos os métodos por condição

Pedidos da sessão: revisar e melhorar o tutorial de execução; criar uma pasta de
exemplos e colocar exemplos de uso nos apêndices; um gráfico da FFT de cada grau
de degradação na mesma velocidade; gráficos de erro de todos os métodos por
velocidade, por degradação e por classe de via; uma figura dos graus de
liberdade do veículo; um fluxograma da pipeline proposta, com a implementação
em campo. Tudo foi feito e entrou no relatório (Versão 10). No caminho
apareceram **sete defeitos no próprio trabalho** — seção 3.

---

## 1. O que foi produzido

| arquivo | o que é |
|---|---|
| `06_EXEMPLOS/diagnosticar.py` | diagnóstico autocontido: arquivo ou pasta, formatos de celular e de intercâmbio, modelos genérico e final |
| `06_EXEMPLOS/gerar_exemplos.py`, `rodar_exemplos.sh`, `README.md` | 18 entradas em 5 exemplos, sementes 910 001+, saídas reais anotadas |
| `01_CODIGO/features/mfcc_generico.py` | extrator invariante copiado para o pacote, caminhos relativos a `01_CODIGO` |
| `03_RESULTADOS/modelos_treinados/modelo_generico/` e `so_assento_mfcc_vcont/` | os dois modelos que o diagnóstico usa |
| `analise/Figura_FFT_Degradacao.py` | FFT por grau, mesma via e velocidade, com modos e zeros de entre-eixos |
| `analise/Figura_Graus_Liberdade.py` | os 20 GL lidos de `[K]` e `[M]`; tabela dos 20 modos |
| `analise/Robustez_Aquisicao.py` | taxa de 200–1000 Hz × ruído de 0–300 µg/√Hz |
| `analise/Erro_por_Condicao.py` + `Figuras_Erro_por_Condicao.py` | campanha fatorial de 484 simulações, oito métodos em cascata |
| `analise/Figura_Fluxograma_Campo.py` | fluxograma do treinamento à operação em campo |

## 2. Resultados novos

### 2.1 Espectro por grau (via C, 80 km/h, 5 vias iguais entre graus)

| saúde | RMS [m/s²] | modo de carroceria | salto da roda 1 | centroide 0,8–2,8 Hz |
|---|---|---|---|---|
| 100 % | 1,1895 | 1,60 Hz | 9,30 Hz | 1,715 Hz |
| 50 % | 1,0609 | 1,36 Hz | 8,54 Hz | 1,470 Hz |

- A degradação muda a forma do espectro entre **1 e 5 Hz**: +2,7 dB na banda mel
  de 1 Hz, até −4,7 dB entre 1,6 e 4 Hz e **−6,9 dB na banda de 4,3 Hz**. Acima de
  8 Hz, menos de ~2 dB.
- A banda de 4,3 Hz coincide com o primeiro **zero do filtro de entre-eixos**
  (f = (2k+1)·v/2(a+b) = 4,15 Hz a 80 km/h). Ali o movimento vertical não é
  excitado e a arfagem é máxima — plausivelmente por isso a degradação aparece
  mais forte nessa banda.
- O pico de salto da roda **não se desloca** no assento (9,60 Hz em todos os
  graus): a faixa é dominada pelas três rodas íntegras (9,33–10,31 Hz).
- A primeira versão do painel (c) dividia espectros raia a raia e mostrava picos
  falsos nos zeros de entre-eixos. Passou a comparar **energia por banda mel** —
  o que o MFCC vê — e os artefatos sumiram.

### 2.2 Os modos que a degradação desloca (`modos_20gl.csv`)

Só três dos vinte se movem de forma apreciável: modo 2 (rolagem e arfagem,
1,60 → 1,36 Hz, −15,0 %), modo 4 (−2,7 %) e modo 8 (salto da roda 1,
9,30 → 8,54 Hz, −8,1 %). O salto da roda varia 8 % e não os 29 % de √d porque o
pneu não degrada: `f ≈ √((d·k1 + kt)/m1)/2π` dá 9,26 e 8,52 Hz — confere.

### 2.3 Graus de liberdade (`fig_graus_de_liberdade.png`)

Lidos da própria matriz de rigidez: roda 1 dianteira do mesmo lado do assento;
assento 0,234 m à frente do CG e 0,375 m fora do plano médio — **o sensor fica
sobre o lado da roda degradada**. A cadeia do ocupante **ramifica**: do GL 9 saem
9→10→11→12→13→17 e 9→16→17; o 13 sustenta 14→15; do 17 em diante é linear até a
cabeça (GL 20). A Figura 1 do relatório, com cinco blocos empilhados, é uma
simplificação.

### 2.4 Robustez à aquisição (via B, 80 km/h, 6 registros por condição)

| taxa | ruído µg/√Hz | sistema final | genérico |
|---|---|---|---|
| 1000 / 500 / 200 Hz | 0 | 1,64 p.p. | 1,93–1,96 p.p. |
| qualquer | 100 | 8,7–8,9 p.p. | 2,4–2,5 p.p. |
| qualquer | 300 | 14,6–14,8 p.p. (pior 17,8) | 2,9–3,0 p.p. (pior 5,5) |

**A taxa não importa; o ruído derruba o sistema final.** Ele nunca viu ruído no
treino. Para telefone, o genérico. Cobre em parte o teste R3 do catálogo.

### 2.5 Todos os métodos por condição (484 simulações, 30 s, cascata completa)

| método | treino | erro geral | vel. da grade | vel. fora | viés |
|---|---|---|---|---|---|
| Ridge MFCC, chassi + assento | contínuo | **2,54** | 2,66 | 2,41 | +0,35 |
| só assento (sistema final 5.5.1) | contínuo | **3,12** | 3,20 | 3,02 | +0,35 |
| genérico | contínuo + ruído | **3,36** | 3,53 | 3,16 | +0,27 |
| PINN MFCC | grade | 6,76 | 5,11 | 8,73 | −0,02 |
| Ridge MFCC referência | grade | 7,84 | 2,37 | **14,41** | −1,77 |
| LSTM PhysicsAux | grade, pré-correção | 13,91 | 13,98 | 13,82 | −1,56 |
| Ridge estatístico | grade, pré-correção | 16,30 | 18,39 | 13,78 | +5,79 |
| só assento (Tabela 10) | grade | 23,70 | 2,80 | **48,78** | +14,39 |
| prever 75 % | — | 13,64 | | | |

1. **O defeito da grade de velocidades atinge também a configuração de
   referência**, não só o sistema final: o Ridge de dois sensores vai de 2,37 para
   14,41 p.p. fora da grade, com 45,7 p.p. a 50 km/h. As Tabelas 8, 9 e 14 não o
   detectam porque testam dentro da grade.
2. Com o delineamento corrigido, **o segundo sensor ainda compra 0,58 p.p.**
   (2,54 contra 3,12) — muito acima da dispersão de 0,04 entre dobras.
3. Ridge estatístico e LSTM PhysicsAux **não foram retreinados** depois das
   correções de 10/09 (arquivos de 01–02/09) e respondem quase uma constante
   (viés da LSTM de +23 a −26 p.p.). Erram mais que prever a média. Isso mede
   descasamento de domínio, não a capacidade das famílias.
4. Compressão de escala nos modelos bons: superestima 60–75 % em ~2 p.p. e
   subestima 100 % em 3–4 p.p.
5. Graus fora da grade de 10 p.p. **não** erram mais que os da grade, em nenhum
   modelo contínuo — a interpolação em degradação se confirma, agora fora da
   grade **nos dois eixos ao mesmo tempo** (teste D5 do catálogo: feito).
6. O Estágio 1 acertou a via em 484/484 para todos os métodos.

## 3. Defeitos encontrados no próprio trabalho

1. **O "efeito de borda a 20 km/h" do diário desta manhã tinha causa errada.** A
   varredura usou registros de 20 s; o modelo foi treinado com 30 s.

   | 20 km/h, mesmas vias | 20 s | 30 s |
   |---|---|---|
   | sistema final | 33,5 p.p. | 11,6 p.p. |
   | genérico | 4,8 p.p. | 4,4 p.p. |

   A 60 km/h a duração quase não importa (3,4 × 2,9). Refeita com 30 s, a
   varredura dá 3,15 p.p. a 20 km/h. **O sistema final é sensível à duração do
   registro em baixa velocidade** — achado real, mas diferente do publicado.
   Corrigido no relatório (5.6.3), na entrada de 14/09 e em `14_resultados_finais.md`.
2. **Tabela 5 e Figuras 8 e 9 eram da campanha B pré-correção.** RMS −3,1 % e
   "saturação" viraram −7,5 % monotônico; pico de 2 valores virou 3; centroide
   −17,0 % virou −15,3 %. O argumento da Seção 5.1 foi reescrito: o RMS não
   satura, mas concorre com a amplitude da via (um degrau de classe = ×2).
3. `Figuras_Espectro_MFCC.py` escrevia "e satura" e marcava modos em 1,2/1,8 Hz
   **como texto fixo** — continuava dizendo isso com os dados novos. Agora lê os
   picos dos dados.
4. **O `Teste_Final.py` do pacote `01_CODIGO/interop` não roda** (sem
   `gerar_dataset_mfcc` no caminho, sem `models/`). Todo o pacote `01_CODIGO`
   resolve `dados/` e `models/` ao lado de cada script — só funciona em `Python/`.
5. **Os exemplos de `05_INTERCAMBIO/exemplos` são pré-correção**: com os modelos
   atuais dão 15–20 p.p. de erro. O exemplo 4 de `06_EXEMPLOS` os substitui.
6. **O `Teste_Final.py` quebra com graus fora da grade** (`KeyError: 55` na matriz
   de confusão). As predições já estão gravadas; contornado com modo cego.
7. No meu `diagnosticar.py`: o resumo misturava arquivo cego com arquivo com
   gabarito, e a resposta gravada **dentro** da pasta era lida depois pelo
   `Teste_Final` como entrada. Corrigidos.

## 4. O que entrou no relatório (Versão 10)

| onde | o quê |
|---|---|
| 2.1 | Figura dos 20 GL e texto sobre a estrutura real |
| 2.3 | Filtro de entre-eixos: duas equações e as consequências |
| 2.4 / 2.4.1 | "experimentalmente" → "numericamente"; tabela dos modos; equação do salto da roda |
| 5.1 | Tabela 5, Figuras 8 e 9 regeradas; três observações reescritas; nota sobre a versão anterior |
| 5.1.2 | FFT por grau: figura, tabela e interpretação |
| 5.4.2 | Campanha fatorial: tabela e três figuras (velocidade, degradação e viés, via) |
| 5.6.3 | Refeita com 30 s; correção do efeito de borda |
| 5.6.4 | Robustez à taxa e ao ruído |
| 6.2.3 | Fluxograma e implementação em campo proposta |
| 6.4 / 6.5 | Ruído agora quantificado; trabalho futuro reescrito |
| Apêndice A | Roteiro rápido; onde executar; ferramentas novas; três cuidados com o `Teste_Final`; **A.7 com os seis exemplos e saídas reais**; A.8 rastreamento ampliado; A.9 exportar; A.10 problemas comuns |
| B.7 | registro desta passada |

## 5. Pendências que esta sessão acrescenta

1. Retreinar Ridge estatístico e LSTM PhysicsAux no simulador corrigido, ou
   retirá-los das comparações.
2. Refazer a comparação sistemática (Tabelas 8, 9 e 14) sob delineamento contínuo,
   para todas as famílias — hoje só o Ridge foi verificado assim.
3. Retreinar o sistema final com ruído e duração sorteados (ou adotar o genérico
   como sistema final, que é o que a Seção 6.2.3 já recomenda para campo).
4. Tornar `01_CODIGO/` executável no lugar, ou declará-lo só arquivo.
5. Corrigir a matriz de confusão do `Teste_Final.py` para graus fora da grade.
6. Investigar por que a duração pesa tanto a 20 km/h (hipótese: transitório de
   partida e componentes de período longo ocupam mais dos poucos quadros).

---

## 6. Conflito de publicação e junção com uma versão paralela

Ao publicar a Versão 10, o artefato recusou: outra sessão havia publicado às
23:41 UTC (versão `1789429307-30f1`) sobre a Versão 9. No momento da junção
nenhuma outra sessão estava ativa na máquina. A versão paralela alterava só o
Apêndice A: uma frase na introdução, uma linha `06_EXEMPLOS/` na tabela de
pastas e uma Seção A.7 própria.

Essa A.7 descrevia uma organização da pasta de exemplos (`01_diagnostico_assento/`,
`02_diagnostico_cego/`, `03_comparacao_espectral/` com `plotar_espectro_degradacao.py`)
**que não existe no repositório**, mandava rodar o `Teste_Final.py` a partir de
`01_CODIGO/` — que não funciona, seção 3 item 4 — e trazia uma Figura A.1
declaradamente *reconstruída e calibrada* pela Tabela 5 anterior à correção
(migração 1,8 → 1,2 Hz, hoje 1,8 → 1,4 Hz).

Decisão: **incorporar o texto válido e preservar o resto fora do relatório.**

- Incorporados: a frase da introdução, na íntegra; a descrição da pasta, fundida
  com a minha; o enquadramento dos três tipos de caso (resposta conhecida, cego,
  assinatura espectral), o título da A.7 e o da A.7.6; a ligação do teste cego
  com a operação em campo (Seção 6.2.2). Tudo aponta para os arquivos que existem.
- Não incorporados ao relatório: as instruções para arquivos inexistentes e a
  Figura A.1 sintética.
- Preservado na íntegra, com a figura: `LATEX_TCC/apendice_A7_versao_paralela_2026-09-14.html`.
  A cópia completa da versão paralela também está no diretório de resultados da
  sessão. Se a intenção era de fato criar aquela estrutura de pastas, dá para
  fazê-lo e reintroduzir a seção.
