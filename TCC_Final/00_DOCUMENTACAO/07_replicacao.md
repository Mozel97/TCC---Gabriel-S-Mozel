# 07 — Guia de Replicação, Uso dos Dados e Melhorias

> **ATUALIZADO EM 10/09/2026.** `DoE_Simulacoes.py` foi corrigido nas linhas
> 113 e 141; qualquer dado gerado antes disso é incompatível com os modelos
> atuais. Para regerar tudo: `python Python/herbert/regerar_tudo.py` (14 400
> simulações, ~145 min em 4 processos). Para a campanha de velocidades
> contínuas, que substitui a grade de seis:
> `python Python/herbert/gerar_campanha_vcont.py 30 4`.
> Os scripts de conferência, conversão e diagnóstico estão em
> `Python/herbert/` — ver o README de lá.

> Material de base para **APÊNDICE** do relatório.
> Objetivo: permitir que um terceiro reproduza integralmente os resultados e
> construa sobre eles.

---

## 7.1 Ambiente

```bash
cd 01_CODIGO
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# torch em versão CPU é suficiente — os modelos são pequenos e a GPU
# não traz ganho relevante em matrizes 20x20 e MLPs de 64 unidades
pip install --index-url https://download.pytorch.org/whl/cpu torch
pip install -r requirements.txt
```

Testado com Python 3.14, numpy 2.5, pandas 3.0, scipy 1.18, scikit-learn 1.9,
torch 2.14 (CPU), em Linux com 4 núcleos.

Verificação rápida:

```bash
python -c "import torch, sklearn, scipy, pandas; print('ok')"
```

---

## 7.2 Reprodução completa a partir do zero

### Passo 1 — Simulações com features estatísticas

```python
import DoE_Simulacoes as doe

# Campanha de fase VARIÁVEL (comportamento padrão, usado no Estágio 1)
doe.run_doe("dados/resultados_10", seed_base=10)

# Campanha de fase FIXA por (via, velocidade) — recomendado para degradação
doe.run_doe("dados/resultados_fixedphase", seed_base=700, seed_group_size=6)
```

Saída por campanha: 144 arquivos `.npz` (2,1 GB), `dataset_ML.csv`, `doe_log.csv`.
Tempo: ≈6 min.

> `seed_group_size=6` é a correção descrita em `03_metodologia_geracao_dados.md`,
> Seção 3.3. **Use sempre 6 para experimentos de degradação.** O padrão 1 mantém
> compatibilidade com as campanhas geradas anteriormente.

### Passo 2 — Campanha de MFCC

Uma rodada por vez (`seed_base`, `seed_idx`):

```bash
python features/gerar_dataset_mfcc.py 1000 0
```

As 30 rodadas usadas no trabalho, com 4 processos em paralelo:

```bash
for i in $(seq 0 29); do echo "$((1000 + i*100)) $i"; done | \
  xargs -P 4 -n 2 env OMP_NUM_THREADS=1 python features/gerar_dataset_mfcc.py
```

Tempo: ≈35 min com 4 processos. Saída: `dados/mfcc/mfcc_seed<N>.csv` (≈110 kB
cada). **Os `.npz` não são gravados** nesta etapa, por decisão de projeto
(`03_metodologia_geracao_dados.md`, Seção 3.4).

Um terceiro argumento opcional define o **passo da grade de degradação** (default
10 pp). Com 5 pp, a grade vira 11 níveis (50, 55, …, 100), o DoE passa de 144 para
264 simulações por rodada e a saída vai para `dados/mfcc_5pp/`:

```bash
python features/gerar_dataset_mfcc.py 5000 100 5      # uma rodada, grade de 5 pp
```

O delineamento pareado é preservado automaticamente para qualquer passo — o seed
do perfil de via agrupa por `len(doe.degradacoes)`.

`OMP_NUM_THREADS=1` é importante: as matrizes são pequenas e a paralelização
interna do BLAS gera contenção entre os processos.

### Passo 3 — Treinamento

```bash
python modelos/PINN_Degradacao_Pipeline.py            # modelo final (≈8 min)
python modelos/PINN_Degradacao_Pipeline.py mfcc_5pp   # grade de 5 pp, 11 classes
python modelos/Degradacao_Classificador_Pipeline.py   # Ridge, campanha B
python modelos/LSTM_Pipeline.py                       # Estágio 1
python modelos/LSTM_PhysicsAux_Pipeline.py            # perdas auxiliares (Ott et al.)
python modelos/NARX_Pipeline.py                       # linha de base NARX
```

O pipeline PINN aceita o subdiretório de dados como 1º argumento (default
`mfcc`), usa automaticamente **todas** as rodadas ali presentes e divide 60/20/20
por campanha. O número de classes é **derivado dos dados**, então o mesmo script
serve às duas grades. Cada execução grava log completo em
`logs/<script>/<script>_<data>.log` e métricas em `models/<modelo>/*.json`.

---

## 7.3 Usar os dados já gerados, sem re-simular

Os dados desta pasta permitem reproduzir os resultados de treinamento **sem
executar nenhuma simulação**.

| Objetivo | Arquivo a usar |
|---|---|
| Treinar/avaliar o modelo final | `02_DADOS/processados/features_mfcc/campanha_C_mfcc/mfcc_seed*.csv` |
| Treinar com features estatísticas | `02_DADOS/processados/features_janela/*.csv` |
| Reanalisar sinais brutos, novas features | `02_DADOS/brutos/campanha_A_*/seed_*/sim_*.npz` |
| Consultar parâmetros de cada simulação | `02_DADOS/metadados/*_doe_log.csv` |

Exemplo — carregar um sinal bruto:

```python
import numpy as np
d = np.load("02_DADOS/brutos/campanha_B_fase_fixa/seed_700/"
            "sim_001_pistaA_vel020_deg100.npz")
print(d.files)                 # at, vt, xt, Ub, Ubp, afloor, rms_*, ...
a_chassi  = d["at"][0, :]      # aceleração do chassi   (GL 1)
a_assento = d["at"][7, :]      # aceleração do assento  (GL 8)
fs = float(d["fs"])            # 1000 Hz
```

Exemplo — carregar as features de MFCC:

```python
import pandas as pd, glob
df = pd.concat([pd.read_csv(p) for p in
                glob.glob("02_DADOS/processados/features_mfcc/"
                          "campanha_C_mfcc/mfcc_seed*.csv")])
print(df.shape)                # (4320, 46)
```

Estrutura completa dos arquivos: `08_catalogo_de_dados.md`.

---

## 7.4 Sobre os *symlinks*

Os dados brutos foram **movidos** para `TCC_Final/02_DADOS/` e a pasta original
`Python/dados/` contém *symlinks* apontando para os novos locais. Assim, os
scripts em `Python/` continuam funcionando sem alteração de caminho, sem duplicar
25 GB.

Ao copiar esta pasta para outra máquina, use `cp -rL` ou `rsync -L` para
**resolver os symlinks**, ou copie apenas `TCC_Final/` (que contém os dados
reais) e ajuste os caminhos no código.

---

## 7.5 Melhorias prioritárias

Ordenadas por relação retorno/esforço.

### 1. Ruído de sensor sintético *(alto retorno, baixo esforço)*

A simulação não tem ruído de medição (`02_fundamentacao_modelo_fisico.md`,
Seção 2.6). Antes de extrair o MFCC, somar ruído representativo de um
acelerômetro real:

```python
# em gerar_dataset_mfcc.py, após simular():
rng = np.random.default_rng(road_seed)
dens_ruido = 300e-6 * 9.81          # 300 µg/√Hz  ->  m/s²/√Hz (típico de MEMS)
sigma = dens_ruido * np.sqrt(fs / 2)
a_assento = a_assento + rng.normal(0, sigma, size=a_assento.shape)
a_chassi  = a_chassi  + rng.normal(0, sigma, size=a_chassi.shape)
```

Isso torna os resultados defensáveis como estimativa de desempenho em campo, e
provavelmente **devolve utilidade à perda ordinal** (que ajuda quando o problema
é mais difícil — ver `06_resultados_e_validacao.md`, Seção 6.5).

### 2. Mais campanhas *(alto retorno, esforço moderado)*

A curva de escala não saturou. Gerar as rodadas 4000–5900 (mais 20 campanhas,
≈70 min com 4 processos) e re-treinar. Expectativa, por extrapolação da
Seção 6.4: F1 macro entre 0,70 e 0,75.

### 3. Deltas dos MFCCs *(retorno moderado, baixo esforço)*

Acrescentar as derivadas temporais de primeira e segunda ordem (Δ e ΔΔ), padrão
em reconhecimento de fala, que capturam a variação do envelope espectral:

```python
delta  = np.diff(mf, axis=0, prepend=mf[:1])
delta2 = np.diff(delta, axis=0, prepend=delta[:1])
```

### 4. MFCC por quadro alimentando uma LSTM *(retorno incerto)*

Atualmente os quadros são agregados por média e desvio. Uma LSTM sobre a
sequência dos 11 quadros preservaria a evolução temporal. Atenção: com uma
amostra por simulação, o número efetivo de exemplos cai — exige o item 2 antes.

### 5. Degradação independente de rigidez e amortecimento *(alto valor científico)*

Hoje `k1` e `c1` degradam pelo mesmo fator, Equação (6), o que faz *ω*n e *ζ*
escalarem ambos com √*d*. No desgaste real o amortecedor deteriora mais rápido
que a mola. Parametrizar `run_doe` com dois fatores independentes (*d*k, *d*c)
tornaria o problema mais realista — e mais difícil, pois desacopla os dois efeitos
espectrais.

### 6. Corrigir a anomalia em K_v *(baixo retorno, alto custo)*

Trocar `c3`, `c4` por `k3`, `k4` na linha 2 de `Kv` (`03_metodologia_geracao_dados.md`,
Seção 3.2). Exige **regerar todas as campanhas** e refazer todos os resultados.
Avaliar se compensa antes de executar.

### 7. Validação experimental *(maior valor, maior custo)*

Instrumentar um veículo com dois acelerômetros e coletar dados com amortecedores
novos e desgastados. É o passo que converteria o trabalho de estudo numérico em
validação experimental.

---

## 7.6 Erros conhecidos e como evitá-los

| Sintoma | Causa | Solução |
|---|---|---|
| `KeyError: 'transm_assento'` | CSV gerado por versão antiga do DoE | Regerar a campanha |
| Classificador de via em ≈25 % de acurácia | Features sem descritor de amplitude | Incluir `rms_acc_chassi_win` nas entradas do Estágio 1 |
| Degradação com *R*² ≈ 0 | Fase da via sorteada por simulação | Usar `seed_group_size=6` |
| `ValueError: Number of classes ... target_names` | `classification_report` sem `labels` | Passar `labels=[...]` explicitamente |
| Perda ordinal piora o resultado | Custo não normalizado dominando a CE | Dividir a distância por (*K*−1), Equação (38) |
| Geração paralela lenta | Contenção do BLAS | `OMP_NUM_THREADS=1` por processo |
| Modelos aparentemente diferentes | Ruído de inicialização | Repetir com ≥3 sementes e comparar média ± desvio |
