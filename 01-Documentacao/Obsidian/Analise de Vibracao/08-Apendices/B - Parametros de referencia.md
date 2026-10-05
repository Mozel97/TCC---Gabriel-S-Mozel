---
tipo: apendice
apendice: B
fonte: 01-Documentacao/LaTeX/3-pos-texto/02-apendices.tex
doc: 01-Documentacao/Markdown/metodo/01_modelo_fisico_e_simulacao.md
aliases:
  - Apêndice B
  - Parâmetros de referência da implementação
  - Parâmetros do modelo
tags:
  - tcc/apendice
---

> [!abstract] TCC, Apêndice B
> **Parâmetros de referência da implementação**
> `3-pos-texto/02-apendices.tex`

## O que o TCC diz

O modelo de vinte graus de liberdade usa cerca de sessenta parâmetros concentrados, entre massas, rigidezes, coeficientes de amortecimento e distâncias geométricas, todos herdados da implementação de origem ([[2019 - Fedatto - Dinamica Vertical de Veiculos com Modelos Biodinamicos|Fedatto, 2019]]). A tabela completa, as matrizes montadas e os registros de verificação da conversão estão no repositório. O ocupante tem massa total de 91,3 kg distribuída entre os treze graus de liberdade do modelo biodinâmico ([[2006 - Liang - Biodynamic Models of Seated Human Subjects|Liang e Chiang, 2006]]).

## Os parâmetros (do repositório)

Copiados de `metodo/01_modelo_fisico_e_simulacao.md`, Seção 1.1. A fonte de verdade é `02-Scripts/Python/1_simulacao/DoE_Simulacoes.py`.

### Graus de liberdade e massas

| Índice (MATLAB) | Sinal em Python | Grau de liberdade | Massa ou inércia |
|---|---|---|---|
| 1 | `at[0]` | translação vertical da carroceria (chassi) | $m_c$ = 2160 kg |
| 2 | `at[1]` | rolagem | $I_x$ = 946 kg·m² |
| 3 | `at[2]` | arfagem | $I_y$ = 4140 kg·m² |
| 4 a 7 | `at[3]` a `at[6]` | massas não suspensas (dianteira esquerda, traseira esquerda, dianteira direita, traseira direita) | 85, 60, 85 e 60 kg |
| 8 | `at[7]` | assento, ponto do acelerômetro do sistema final | $m_a$ = 25 kg |
| 9 a 20 | `at[8]` a `at[19]` | ocupante, 12 massas da pelve à cabeça | 91,308 kg no total |

Massas do ocupante (`m9` a `m20`): 27,230; 5,906; 0,454; 1,362; 32,697; 5,470; 5,297; 2,002; 4,806; 1,084; 3,500; 1,500 kg. O valor de `m13` (32,697 kg) é o corrigido em 10/09 ([[4.1 Verificacao do simulador]]).

### Geometria, rigidezes e amortecimentos

| Grandeza | Valor |
|---|---|
| distâncias do centro de massa aos eixos, $a$ e $b$ | 1,524 m e 1,156 m |
| bitola, $l$ | 1,450 m |
| posição do assento, $(x_a, y_a)$ | (0,234; 0,375) m |
| rigidez das molas dianteiras, $k_{1,\mathrm{nom}}$ e $k_3$ | 87 500 N/m |
| rigidez das molas traseiras, $k_2$ e $k_4$ | 51 000 N/m |
| rigidez do assento, $k_a$ | 105 000 N/m |
| rigidez dos pneus, $k_t$ | 200 000 N/m |
| amortecimento das suspensões, $c_{1,\mathrm{nom}}$ a $c_4$ | 1937,5 N·s/m |
| amortecimento do assento, $c_a$ | 50 N·s/m |
| amortecimento dos pneus | nulo |

Condição inicial: equilíbrio estático sob o peso próprio, com velocidades nulas. A via entra pelos pneus.

## Ligações

- Modelo: [[3.1 Modelo de 20 GL]]
- Frequência do salto da roda calculada com $k_{1,\mathrm{nom}}$, $k_t$ e $m_1$: Equação 5, em [[3.4 Degradacao e assinatura espectral]]

> [!warning] Apontamentos da banca
> Item 27: o Apêndice B não é citado no texto e não traz os parâmetros, só remete ao repositório sem endereço; sem $k_{1,\mathrm{nom}}$, $c_{1,\mathrm{nom}}$, $k_t$ e $m_1$ a banca não confere os 9,26 e 8,52 Hz da Equação 5. Item 36: pede também os hiperparâmetros dos modelos neste apêndice.
