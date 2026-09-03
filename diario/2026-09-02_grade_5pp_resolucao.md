# Diário de Desenvolvimento — 02/09/2026 (parte 2)

## Refinamento da grade de degradação: 5 em 5 pontos percentuais

Continuação de `2026-09-02_pinn_mfcc_degradacao.md`. Pergunta investigada:

> O sistema consegue resolver a degradação em passos de 5 pontos percentuais
> (50, 55, 60, …, 95, 100) em vez de 10?

**Logs:** `Python/logs/PINN_Degradacao_Pipeline/` (execuções de 02/09, 07:23 e 07:55)
**Dados:** `Python/dados/mfcc_5pp/` — 30 rodadas × 264 sims = **7.920 simulações**

---

## 1. Alterações de código

### `gerar_dataset_mfcc.py` — passo de degradação parametrizável

Terceiro argumento opcional de linha de comando:

```bash
python gerar_dataset_mfcc.py <seed_base> <seed_idx> [passo]   # default 10
python gerar_dataset_mfcc.py 5000 100 5                        # grade de 5 pp
```

Com `passo=5`, a grade vira `[100, 95, …, 50]` (11 níveis) e o DoE passa de 144
para **264 simulações por rodada**. A saída vai para `dados/mfcc_5pp/`, separada
da grade original.

O delineamento pareado é preservado automaticamente: o seed do perfil de via
agrupa por `len(doe.degradacoes)`, então as 11 degradações de um mesmo
(pista, velocidade) continuam compartilhando exatamente a mesma via. Verificado:
sims 1–11 → seed 2, sims 12–22 → seed 3.

### `PINN_Degradacao_Pipeline.py` — número de classes derivado dos dados

`DEG_LEVELS`, `N_CLASSES` e `PASSO_PP` passaram a ser deduzidos do dataset
carregado, de modo que o mesmo pipeline serve às duas grades. O diretório de
dados virou argumento de linha de comando:

```bash
python PINN_Degradacao_Pipeline.py            # dados/mfcc      (6 classes)
python PINN_Degradacao_Pipeline.py mfcc_5pp   # dados/mfcc_5pp (11 classes)
```

**Bug encontrado no caminho:** `IndexError: Target 9 is out of bounds`. Causa —
`PINNDegradacao.__init__` tinha `n_classes=N_CLASSES` como valor default, e
defaults em Python são avaliados **na definição da função**, não na chamada. O
modelo ficava congelado com 6 saídas mesmo depois de `N_CLASSES` virar 11.
Corrigido com `n_classes=None` resolvido dentro do `__init__`. Teste de regressão
confirmou que a grade de 6 classes continua funcionando.

### Métrica nova: erro ordinal em pontos percentuais

"±1 classe" significa 5 pp numa grade e 10 pp na outra, então a métrica antiga
não permitia comparação. Passou-se a reportar também

```
erro_pp = erro_ordinal_em_classes × PASSO_PP
```

que é a mesma grandeza física nas duas grades.

---

## 2. Resultados

### Matriz de confusão — teste (1.584 sims, 6 rodadas inéditas, 30 rodadas totais)

```
 real ↓ \ pred →   50   55   60   65   70   75   80   85   90   95  100
       50          95   31   13    4    0    1    0    0    0    0    0
       55          45   41   42   13    2    0    1    0    0    0    0
       60          14   25   57   34   12    1    0    1    0    0    0
       65           3    6   33   53   34   12    2    1    0    0    0
       70           0    1   10   30   56   28   16    2    1    0    0
       75           0    0    2   12   32   48   30   15    5    0    0
       80           0    0    0    2   10   35   48   25   19    5    0
       85           0    0    0    0    1   10   42   36   31   18    6
       90           0    0    0    0    0    1   13   38   38   30   24
       95           0    0    0    0    0    1    1   15   34   34   59
      100           0    0    0    0    0    0    1    3   16   30   94
```

| Métrica | Treino | Teste |
|---|---|---|
| Acurácia | 66,65 % | 37,88 % |
| ±1 classe (±5 pp) | 99,18 % | 81,31 % |
| Erro ordinal | 0,342 classe = 1,71 pp | 0,845 classe = **4,22 pp** |
| F1 macro | 0,6636 | **0,3735** |

### Comparação entre as grades, em pontos percentuais

| Configuração | Exato | ±5 pp | ±10 pp | ±15 pp | Erro médio | Ganho s/ acaso | Spearman |
|---|---|---|---|---|---|---|---|
| 10 pp / 6 classes (432 sims/classe) | **64,93 %** | 64,93 % | **99,07 %** | 99,07 % | **3,60 pp** | **5,40×** | 0,935 |
| 5 pp / 11 classes (288 sims/classe) | 30,40 % | 69,51 % | 86,74 % | 94,13 % | 6,03 pp | 3,02× | 0,861 |
| 5 pp / 11 classes (432 sims/classe) | 37,88 % | **81,31 %** | 96,97 % | **99,56 %** | 4,22 pp | 4,30× | 0,933 |

A terceira linha é a comparação limpa: **mesmo número de simulações de treino por
classe** (432) da grade de 10 pp.

---

## 3. Análise

### O passo de 5 pp não é resolvido de forma confiável…

Apenas 37,9 % de acerto exato. A distância entre classes vizinhas (5 pp) é da
mesma ordem da incerteza do próprio estimador, então o modelo raramente crava o
nível certo. Pela Equação (7), 5 pp de degradação deslocam a ressonância em
apenas ≈0,04 Hz na faixa central — abaixo da resolução de 0,2 Hz dos quadros de
5 s usados no MFCC. **A grade fina esbarra na resolução espectral da própria
feature**, não em falta de capacidade do modelo.

### …mas a informação fina existe e é aproveitada

Comparando na mesma tolerância física, a grade de 5 pp é **melhor** onde importa
para precisão: **81,3 % dentro de ±5 pp**, contra 64,9 % da grade de 10 pp (que,
por construção, só pode acertar dentro de 5 pp quando crava exatamente). Ou seja,
o modelo fino localiza a degradação com mais precisão na maior parte dos casos —
ele só erra mais quando erra.

Isso aparece também no erro médio: 4,22 pp contra 3,60 pp. A grade fina perde na
média por causa das caudas (erros grandes nas classes centrais 85–95 %), não por
falta de resolução no grosso da distribuição.

### A ordenação é equivalente

Spearman entre real e predito: **0,933** (5 pp) contra **0,935** (10 pp). As duas
grades **ordenam a degradação igualmente bem** — que era o objetivo declarado do
trabalho. A diferença está só na calibração do valor absoluto.

### Dados ainda são o gargalo dominante

Passar de 288 para 432 simulações por classe melhorou tudo de forma expressiva:

| | 288/classe | 432/classe | Variação |
|---|---|---|---|
| Erro médio | 6,03 pp | 4,22 pp | **−30 %** |
| Spearman | 0,861 | 0,933 | +0,072 |
| ±10 pp | 86,74 % | 96,97 % | +10,2 p.p. |

A curva continua sem saturar. Com o dobro de dados é plausível que a grade de
5 pp alcance ou supere a de 10 pp também no erro médio.

### Confirmação da hipótese sobre a perda ordinal

Na grade de 6 classes com 30 rodadas, a varredura havia escolhido **λ_ord = 0** —
a ordenação emergia sozinha da entropia cruzada. Levantei então a hipótese de que
o termo ordinal voltaria a ser útil quando o problema ficasse mais difícil.

Confirmado nas duas rodadas desta grade:

| Grade / dados | λ_ord escolhido | Melhor configuração |
|---|---|---|
| 10 pp, 30 rodadas | 0,0 | C (empatada com A) |
| 5 pp, 20 rodadas | 0,3 | **B (CE + ordinal)** |
| 5 pp, 30 rodadas | **0,6** | **C (PINN completa)** |

Quanto mais difícil o problema, maior o peso ordinal selecionado. Na grade de
5 pp com 30 rodadas, tanto o termo ordinal quanto os físicos ajudam, e a PINN
completa vence a ablação (val F1 0,3767 contra 0,3708 do baseline). O *a priori*
estrutural — classes ordenadas, física conhecida — vale mais quanto menos o dado
sozinho resolve.

---

## 4. Conclusão prática

Para o TCC, a recomendação é **reportar as duas grades**:

- **Grade de 10 pp** como configuração de operação: F1 = 0,650, 99,1 % dentro de
  ±10 pp, erro médio 3,60 pp. É o resultado mais forte e mais simples de defender.
- **Grade de 5 pp** como estudo de resolução: mostra que o limite de resolução do
  método está entre 5 e 10 pp, e que esse limite decorre da resolução espectral
  do MFCC (quadros de 5 s → 0,2 Hz), não do classificador. É uma análise de
  sensibilidade que fortalece o trabalho.

O F1 macro de 0,3735 na grade fina **não deve ser lido como piora**: são 11
classes (acaso = 9,1 %), e o modelo está 4,1× acima do acaso, ordenando com
Spearman 0,933.

---

## 5. Próximos passos

1. **Quadros mais longos no MFCC** (10 s em vez de 5 s → 0,1 Hz de resolução) para
   testar diretamente a hipótese de que o limite é a resolução espectral. É o
   experimento de maior valor científico aqui.
2. Mais rodadas na grade de 5 pp — a curva não saturou.
3. Tratar o problema como **regressão** na grade fina, em vez de 11 classes: com
   passo de 5 pp o alvo já é quase contínuo, e a métrica natural passa a ser o
   erro em pontos percentuais, que é o que interessa na prática.

---

## Referências

- Código: `Python/gerar_dataset_mfcc.py`, `Python/PINN_Degradacao_Pipeline.py`
- Dados: `Python/dados/mfcc_5pp/` (30 rodadas, 7.920 sims)
- Modelos: `Python/models/pinn_degradacao_mfcc_5pp/`
- Análise anterior: `2026-09-02_pinn_mfcc_degradacao.md`
