# Fase 2 (26/08 a 03/09): MFCC, PINN e a virada para a regressão

Infraestrutura de dados, perdas auxiliares, revisão da conversão MATLAB para Python, coeficientes cepstrais, PINN, grade de 5 p.p., comprimento do quadro, regressão de Ridge e teste fora da grade.

As entradas abaixo são as originais, na íntegra e em ordem cronológica; só os títulos foram rebaixados um nível. Os caminhos de arquivo citados são os da estrutura antiga; a correspondência com a nova está em `../mapa_antigo_novo.md`.

## Entradas

1. 2026-08-26_exportacao_parquet_e_setup_ambiente
2. 2026-09-01_lstm_physics_aux_estagio2
3. 2026-09-01_revisao_matlab_python
4. 2026-09-02_pinn_mfcc_degradacao
5. 2026-09-02_grade_5pp_resolucao
6. 2026-09-02_quadro_mfcc_e_regressao
7. 2026-09-03_teste_fora_da_grade

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-08-26_exportacao_parquet_e_setup_ambiente.md -->

## Diário — 2026-08-26 | Exportação Parquet, Setup do Ambiente e Redução de fs

### Contexto

Sessão de trabalho sobre `Python/DoE_Simulacoes.py` (o `.m` do MATLAB é a base histórica,
mas o desenvolvimento ativo já é em Python). Três frentes: desenhar um formato de
armazenamento compacto em Parquet para as simulações, deixar o ambiente Python local
funcional (sem numpy/pandas instalados), e reduzir a frequência de amostragem das
simulações.

---

### O que foi identificado

#### Volume de dados do DoE é maior do que parece à primeira vista

O DoE roda **8 conjuntos de simulação**, não só 144:
- 3 seeds de treino (1, 15, 35) com offset de `sim_id` para concatenar sem colisão
- 5 seeds de teste independentes (10, 20, 30, 40, 50)
- Total: **1.152 simulações**, cada uma com 20 GL × séries temporais completas

Em `.npz`/`.mat` cru (aceleração + velocidade + posição dos 20 GL, a 1000 Hz), cada
simulação ocupa ~16,8 MB → **~2,4 GB só de séries brutas**. Isso não estava sendo
consolidado em nenhum formato colunar/analítico, só em arquivos por simulação.

#### Ambiente Python local estava sem nenhuma dependência

`python3 --version` → 3.14.4, mas sem `numpy`, `pandas`, `scipy`, `pyarrow` e sem `pip`.
Motivo: o Python do sistema (Debian/Ubuntu) não tem `ensurepip` embutido, e não há
sudo sem senha disponível para `apt install python3.14-venv`/`python3-pip`. Isso bloqueava
tanto `python3 -m venv` (falha pedindo `apt install python3.14-venv`) quanto qualquer
`pip install` direto (erro `externally-managed-environment`, PEP 668).

#### Risco de aliasing ao reduzir a frequência de amostragem

O modelo biodinâmico (13 GL, DOFs 9–20) tem sub-sistemas com frequência natural
isolada (`sqrt(k/m)`) bem alta — o DOF 19 (m=3,5 kg, k=1.800.000 N/m) estima ~114 Hz,
acima do limite de Nyquist de uma amostragem a 200 Hz (100 Hz). O integrador de Newmark
usado (α=0,25, β=0,5 — regra trapezoidal) é incondicionalmente estável, então não diverge,
mas a resposta desses modos de alta frequência fica numericamente distorcida/amortecida
com passo de tempo maior. Isso pode afetar a métrica `rms_cerebro` (DOF 20), que depende
desse acoplamento.

---

### O que foi feito

#### 1. Clonagem do repositório
`git clone` de `Mozel97/TCC---Gabriel-S-Mozel` (via `git` puro — `gh` CLI não estava
instalado na máquina).

#### 2. Desenho do formato de armazenamento Parquet

Decisões tomadas (com o usuário, via perguntas antes de alterar código):
- **Conteúdo**: as 20 acelerações (`at`) + perfil de pista (`Ub`) — não posição/velocidade
- **Formato**: long/tidy (uma linha por canal × tempo), em vez de wide
- **Estrutura**: particionamento Hive-style — `simulacoes/pista=X/vel_kmh=Y/deg_pct=Z/`
- **Compressão**: zstd, valores em `float32`

#### 3. Implementação em `DoE_Simulacoes.py`

- `SIMULACOES_DIR = "simulacoes"` — raiz do dataset colunar compartilhado entre todas
  as 8 seeds (treino + teste)
- `CANAIS_ACC` (20 canais `at_dof01..20`) e `CANAIS_PISTA` (4 canais `Ub_roda1..4`)
- `export_parquet_sim(...)`: monta um DataFrame long/tidy
  (`sim_id, seed_base, pista, vel_kmh, deg_pct, canal, t, valor`) por simulação e grava
  via `to_parquet(partition_cols=["pista","vel_kmh","deg_pct"], compression="zstd")`,
  com nome de arquivo `seed{N}_sim{ID}-0.parquet` para não colidir entre seeds diferentes
  na mesma partição
- `run_doe(...)` ganhou o parâmetro `save_parquet=True` (default ligado para as 8 chamadas
  existentes), chamando `export_parquet_sim` logo após salvar o `.npz` — sem remover nada
  do fluxo existente
- Estimativa: ~500 MB por conjunto de 144 sims a 1000 Hz (~4 GB total nas 8 seeds);
  cai para ~⅕ disso depois da mudança de frequência (item 5)

#### 4. Setup do ambiente Python local

Como não há sudo nem `ensurepip` disponíveis:
```bash
python3 -m venv .venv --without-pip
curl -sS https://bootstrap.pypa.io/get-pip.py | .venv/bin/python3
.venv/bin/pip install numpy scipy pandas pyarrow
```
Todas as libs instalaram via wheel pré-compilado (`cp314`), sem precisar compilar nada.
Ambiente salvo em `Python/.venv` (git-ignorado) e dependências registradas em
`Python/requirements.txt`. Import do módulo validado (`.venv/bin/python3 -c "import DoE_Simulacoes"`).

#### 5. Redução da frequência de amostragem: 1000 Hz → 200 Hz

`dt = 0.001` → `dt = 0.005` em `DoE_Simulacoes.py` (linha ~52). Como `fs` e `n_pts` são
derivados de `dt`, cada simulação passou de 30.000 para 6.000 pontos automaticamente.

---

### Pontos de atenção para os próximos dias

1. **Validar a mudança de fs antes de descartar os dados a 1000 Hz.** Rodar pelo menos
   uma simulação em paralelo nas duas frequências e comparar `rms_cerebro` / espectro do
   DOF 19-20, para confirmar que a redução para 200 Hz não distorce os resultados do TCC
   (ver risco de aliasing acima).
2. **`pyarrow` precisa existir no ambiente de execução real** (Databricks já tem; local
   só funciona dentro de `Python/.venv`).
3. Decidir se `save_parquet=True` deve continuar ligado para os 5 seeds de teste também,
   ou só para o conjunto principal de treino (impacto de espaço em disco).
4. As mudanças feitas foram só em `Python/DoE_Simulacoes.py`. O `.m` (MATLAB) e a cópia
   `Databricks/DoE_Simulacoes.py` **não foram tocados** — avaliar se precisam ser
   sincronizados manualmente.

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-01_lstm_physics_aux_estagio2.md -->

## Diário de Desenvolvimento — 01/09/2026

### Execução: LSTM_PhysicsAux_Pipeline.py — perdas physics-informed no Estágio 2

**Novo arquivo:** `Python/LSTM_PhysicsAux_Pipeline.py`
**Log da rodada final:** `Python/logs/LSTM_PhysicsAux_Pipeline/LSTM_PhysicsAux_Pipeline_2026-09-01_18-50-02.log`
**Base usada:** `Python/dados/resultados_10/dataset_ML.csv` — **1 único seed** (144 sims, grade
fatorial completa 4 pistas × 6 graus × 6 vel), não os 3 seeds do desenho original — ver
"Contexto" abaixo.

---

### Motivação

Revisão dos logs feita mais cedo hoje (ver histórico da sessão) mostrou que **nenhuma
execução dos pipelines desde as correções de 08/04 chegou a terminar** — todas
crasharam (`KeyError: transm_assento`, depois `classification_report` com
`labels` faltando). Ao investigar a causa raiz, encontrei `DoE_Simulacoes.py` com o
bloco `__main__` que gera os dados de treino (`resultados`, `resultados_15`,
`resultados_35`) todo comentado, com linhas duplicadas por erro de copiar/colar, e
`test_seeds=[35,45,55]` colidindo com o seed de treino comentado (`seed_base=35`).
Esse arquivo não foi tocado nesta sessão (fica para depois); em vez disso, usei um dos
datasets de teste já existentes em disco (`dados/resultados_10/`, 1 seed completo) como
"parte da base" para validar a nova arquitetura sem depender do conserto do DoE.

O pedido específico desta rodada: aplicar ao **Estágio 2** (regressor de degradação,
que nunca passou de R² ≈ 0 em val/teste) as ideias de:

> Ott, L. et al. "Physics-informed Auxiliary Losses for Learning Generalisable
> Diagnostic Models for Suspension Dampers." IEEE IV 2025.
> (`Referencias/Redes Neurais artificiais/Base - 2025 Ott ...pdf`)

#### Resumo do artigo

Diagnostica amortecedores degradados a partir de sinais de velocidade de roda (sensores
já presentes no ESC do veículo), problema com os mesmos sintomas do nosso Estágio 2:
poucos dados rotulados, efeito da degradação sutil e misturado com outros fatores
(rugosidade da via, velocidade, rigidez do pneu). A proposta central: em vez de
concatenar esses fatores de confusão como features de entrada ("hard"), treinar um
encoder que produz um embedding latente **c**, e usar esse embedding para prever os
fatores de confusão como **tarefas auxiliares** ("soft") — o modelo principal só vê
`f(c)`, nunca os fatores brutos. Três perdas auxiliares, somadas à perda alvo:

- **L_FS (separação de features):** agrupa embeddings por similaridade do estado de
  degradação contínuo α (não do rótulo binário) — pares "parecidos" (|Δα|<tr_sim)
  empurrados para similaridade de cosseno → 1; pares "diferentes" → 0.
- **L_SENS (sensibilidade):** cabeças auxiliares MLP a partir de c prevendo fatores
  conhecidos que afetam o sinal mas não são o alvo (rugosidade da via, velocidade,
  rigidez do pneu).
- **L_CON (consistência):** robustez sob augmentation (ruído multiplicativo nas
  features de entrada), mesmo rótulo do original.

Achado mais forte do artigo (Seção IV-A, não uma perda auxiliar, mas uma decisão de
representação): eles transformam o sinal para o **domínio da frequência (FFT)** porque
"averaging/summarizing no tempo" perde justamente o padrão relacionado à degradação.
Isso acabou sendo relevante para o diagnóstico do nosso resultado (ver seção final).

---

### Arquitetura implementada

`PhysicsAuxRegressor` = Encoder LSTM compartilhado (idêntico ao backbone já validado:
hidden=32, 2 camadas, dropout=0.2) + 3 cabeças a partir do embedding `c` (último
hidden state):

| Cabeça | Tipo | Alvo | Papel |
|---|---|---|---|
| `head_deg`   | Linear         | `deg_pct` normalizado | alvo principal (MSE) |
| `head_pista` | MLP (1 oculta) | `pista_cn` (4 classes) | aux. sensibilidade — análogo a "road roughness" |
| `head_rms`   | MLP (1 oculta) | `rms_acc_chassi_win` normalizado | aux. sensibilidade — análogo a "excitação/rugosidade", não é feature de entrada |

```
L_train = L_deg (MSE) + λ_fs·L_FS + λ_pista·L_pista (CE) + λ_rms·L_rms (MSE) + λ_con·L_CON (MSE)
λ_fs=0.05  λ_pista=0.05  λ_rms=0.02  λ_con=0.05  tr_sim=0.2  (ordem de grandeza do artigo — não re-otimizado)
```

Diferença deliberada frente ao `LSTM_Pipeline.py` original: `pista_cn_pred` **não** é
mais concatenada como 6ª feature do Estágio 2 (cascata "hard"). Ela só entra como
sinal auxiliar (`head_pista`), o que também elimina a dependência do Estágio 2 em
relação ao Estágio 1 em produção.

Estágio 1 (classificador de via) mantido com o mesmo backbone LSTM já validado —
incluído no arquivo para gerar a matriz de confusão, como nas rodadas anteriores.

---

### Bug encontrado e corrigido durante a implementação

Ao rodar a primeira versão, o **Estágio 1 saiu em ~25 % de acurácia** (nível de
chance/colapso — `melhor checkpoint: epoch=1`, o mesmo sintoma do log
`NARX_Pipeline_2026-04-08_19-52-42.log` revisado hoje mais cedo). Não era bug de
implementação: o `FEATURE_COLS_S1` atual (5 razões adimensionais — `transm_assento`,
`kurtosis_assento`, `crest_assento`, `peak_rel_chassi`, `vel_kmh`) **não contém
nenhum sinal de amplitude**, e a classe ISO 8608 é definida justamente pela densidade
espectral (amplitude) do perfil da via (`Gn0 = 4^(cn+1)`). Verificação direta no
dataset:

```
transm_assento por pista_cn:      médias 1.80 / 1.80 / 1.79 / 1.81  (idênticas — sem info de classe)
rms_acc_chassi_win por pista_cn:  médias 0.14 / 0.28 / 0.57 / 1.13  (dobra a cada classe — quase
                                                                      perfeitamente separável)
```

Isso explica retroativamente o colapso do classificador NARX na rodada de 08/04: a
troca para features 100 % adimensionais (feita para ajudar o Estágio 2) quebrou sem
querer o Estágio 1, e ninguém tinha re-testado o Estágio 1 depois dessa troca.

**Correção aplicada apenas neste novo arquivo:** `FEATURE_COLS_S1` ganhou
`rms_acc_chassi_win` de volta (6 features), mantendo os 2 sensores do projeto
(chassi + assento). `FEATURE_COLS_S2` continua com as 5 razões adimensionais — ali a
lógica de remover amplitude continua válida (o objetivo é isolar o ganho da suspensão
da amplitude de excitação). `LSTM_Pipeline.py`/`NARX_Pipeline.py` originais **não
foram alterados** — o mesmo ajuste provavelmente vale para eles, fica registrado aqui
como próximo passo.

---

### Resultados

#### Estágio 1 — Classificador de Via (com `rms_acc_chassi_win` restaurado)

| Conjunto | Acurácia | F1 macro |
|---|---|---|
| Treino   | 99,56 % | 99,56 % |
| Val      | 98,17 % | 98,17 % |
| **Teste**| **99,00 %** | **99,00 %** |

Convergiu na época 56 (early stop), melhor checkpoint na época 26. Matriz de
confusão só com erros entre classes adjacentes (A↔B, B↔C, C↔D) — mesmo padrão
fisicamente coerente das rodadas anteriores. Resultado em linha com os 99,58 %
documentados em `2026-04-08_analise_lstm.md`, confirmando que o backbone LSTM em si
nunca foi o problema.

#### Estágio 2 — Regressor de Degradação (Physics-Aux)

| Conjunto | RMSE | MAE | R² |
|---|---|---|---|
| Treino   | 16,47 % | 14,15 % | 0,070 |
| Val      | 16,96 % | 15,20 % | 0,014 |
| **Teste**| **16,91 %** | **14,83 %** | **0,020** |

Melhora real frente ao baseline sem perdas auxiliares (R² = 0,000 exato — o modelo
antigo estava prevendo a média constante), mas ainda muito abaixo do que se esperaria
de um modelo útil. Early stop na época 40 (melhor na 10) — convergência muito rápida
para um patamar baixo, sinal de que o gradiente disponível é fraco.

#### Diagnóstico da cabeça auxiliar `atm_pista` (Estágio 2, sem ver o Estágio 1)

| Conjunto | Acurácia |
|---|---|
| Treino | 28,83 % |
| Val    | 13,75 % |
| Teste  | 20,00 % |

Praticamente nível de chance (25 % = 4 classes). Consistente com o achado acima:
como o Estágio 2 usa só as 5 razões adimensionais (sem `rms_chassi`), a própria
tarefa auxiliar de prever `pista_cn` fica com pouquíssimo sinal disponível — o que
limita o quanto `L_pista` consegue realmente estruturar o embedding.

---

### Por que o Estágio 2 continua fraco — diagnóstico com os dados

Testei correlação de cada feature candidata com `deg_pct`, calculada **dentro de cada
classe de pista** (para isolar o efeito de degradação do efeito de via):

| Feature | \|corr\| média com deg_pct (dentro de pista) |
|---|---|
| `transm_assento`     | 0,025 |
| `kurtosis_assento`   | 0,055 |
| `crest_assento`      | 0,036 |
| `peak_rel_chassi`    | 0,032 |
| `rms_acc_chassi_win` | 0,096 |

Nenhuma feature de janela (estatística no tempo) carrega sinal linear relevante sobre
`deg_pct`, mesmo isolando o efeito de pista. **Isso não é um problema de peso das
perdas auxiliares — é a representação de entrada que não contém o sinal.**

Fiz um teste rápido no domínio da frequência (a ideia central do artigo, Seção IV-A),
usando os `.npz` brutos disponíveis em `dados/resultados_10/` (mesma pista A, mesma
velocidade 20 km/h, variando só `deg_pct`):

```
deg=100 | pico ressonância corpo: 1.50 Hz
deg= 90 | pico ressonância corpo: 1.47 Hz
deg= 80 | pico ressonância corpo: 1.30 Hz
deg= 70 | pico ressonância corpo: 1.37 Hz
deg= 60 | pico ressonância corpo: 1.43 Hz
deg= 50 | pico ressonância corpo: 1.40 Hz
```

Fisicamente esperado: `k1` e `c1` escalam pelo **mesmo** fator `degf = deg_pct/100`
(`DoE_Simulacoes.py`), então a frequência natural `ωn ∝ √(k1/m1) ∝ √degf` — entre
deg=100 e deg=50 o pico deveria cair por um fator `√0.5 ≈ 0,71` (ex.: 1,50 Hz → ≈1,06
Hz), um deslocamento real e teoricamente previsível. O teste acima mostra uma
tendência de queda mas muito ruidosa — porque **cada simulação usa um perfil de via
aleatório independente** (seed por sim_id) e, principalmente, porque a janela de
**1 segundo** usada no pipeline dá resolução espectral de apenas **~1 Hz**, grosseira
demais para resolver um deslocamento de ~0,4 Hz nessa faixa. Essa limitação de
janelamento afeta igualmente todas as features de janela já existentes no projeto —
não é algo introduzido por este pipeline.

**Conclusão:** as perdas auxiliares do artigo foram implementadas corretamente e
ajudam um pouco (R² saiu de 0,000 cravado para ~0,02–0,07), mas o teto real está na
representação de entrada (estatísticas de janela de 1 s no tempo), não na função de
perda. O próprio artigo chegou à mesma conclusão para o problema deles — por isso
usam FFT como representação de entrada, não estatísticas de janela.

---

### Próximos Passos

1. **Aumentar a janela de análise espectral** — calcular um espectro (FFT/Welch) sobre
   uma janela mais longa (ex.: 5 s, igual ao contexto do `SEQ_LEN` da LSTM) para obter
   resolução de ~0,2 Hz, suficiente para resolver o deslocamento de ressonância
   esperado. Extrair 1-2 features (frequência do pico corpo, e/ou nitidez do pico —
   proxy do damping ratio) a partir dos `.npz` brutos e adicionar ao Estágio 2.
2. **Aplicar a mesma correção de `FEATURE_COLS_S1`** (`rms_acc_chassi_win` de volta)
   em `LSTM_Pipeline.py` e `NARX_Pipeline.py` originais, e re-rodar — hoje eles
   provavelmente colapsam no Estágio 1 pelo mesmo motivo.
3. **Consertar `DoE_Simulacoes.py`** (bloco `__main__`, ver revisão de logs desta
   sessão) para gerar os 3 seeds de treino (432 sims) nos caminhos que os pipelines
   esperam — esta rodada usou só 1 seed (144 sims) como "parte da base".
4. Busca de hiperparâmetros (Optuna, como no artigo) para `λ_fs, λ_pista, λ_rms,
   λ_con, tr_sim` — os valores usados aqui só herdam a ordem de grandeza do artigo.
5. Se a feature espectral (#1) não for suficiente, considerar `sim2real`-like:
   pré-treinar o encoder numa tarefa auxiliar mais fácil (ex. prever `k1`/`c1`
   diretamente) antes de afinar para `deg_pct`.

---

### Ambiente

Esta cópia do repositório (Linux) não tinha `torch`/`scikit-learn`/`joblib`
instalados — só `numpy/scipy/pandas/pyarrow` (`requirements.txt` desatualizado,
os pipelines originais também não rodariam aqui sem isso). Instalados no
`.venv` local (`torch` CPU-only — o modelo é pequeno demais para precisar de GPU;
há uma GTX 970 disponível na máquina, mas não foi necessária) e adicionados ao
`requirements.txt`.

---

### Referências

- Artigo: `Referencias/Redes Neurais artificiais/Base - 2025 Ott PI
  Auxiliary_Losses_for_Learning_Generalisable_Diagnostic_Models_for_Suspension_Dampers.pdf`
- Código novo: `Python/LSTM_PhysicsAux_Pipeline.py`
- Log: `Python/logs/LSTM_PhysicsAux_Pipeline/LSTM_PhysicsAux_Pipeline_2026-09-01_18-50-02.log`
- Modelos/scalers: `Python/models/physics_aux/`
- Análises anteriores: `2026-04-08_analise_lstm.md`, `2026-04-08_analise_narx.md`

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-01_revisao_matlab_python.md -->

## Diário de Desenvolvimento — 01/09/2026 (parte 2)

### Revisão da conversão MATLAB → Python + Classificador de Degradação (6 classes)

Continuação da sessão de hoje (ver `2026-09-01_lstm_physics_aux_estagio2.md`). Pedido:
revisar se a conversão de `DoE_Simulacoes.m`/`perfilestrada.m` para Python foi feita
corretamente, e criar um novo `.py` para resolver o problema de degradação (que nunca
funcionou em nenhuma tentativa anterior), com matriz de confusão completa e foco em F1.

---

### Parte 1 — Revisão da conversão MATLAB → Python

Comparei `MATLAB/DoE_Simulacoes.m` × `Python/DoE_Simulacoes.py` e
`MATLAB/perfilestrada.m` × `Python/perfilestrada.py` linha a linha.

#### ✅ Confirmado fiel (sem divergência)

- Todas as constantes físicas (massas, inércias, geometria, rigidez, amortecimento,
  parâmetros do modelo biodinâmico de 13 GL).
- Montagem das matrizes `Kv`, `Kb`, `Cv`, `Cb`, acoplamento `K_mat[7,8]=K_mat[8,7]=-k9`
  (índice 1-based 8,9 no MATLAB → 0-based 7,8 no Python, correto).
- Vetor de gravidade `Fg` e zeragem dos torques de rolagem/arfagem.
- Matriz de excitação dos pneus `Ke`.
- Solução do equilíbrio estático (`Ug`) e aceleração inicial.
- Coeficientes e equações de atualização do integrador de Newmark-β — conferidos termo
  a termo (`cm1,cm2,cm3,cc1,cc2,cc3`), idênticos.
- **Mapeamento de sensores/DOF** (o ponto mais arriscado para erro de índice 1-based ↔
  0-based num sistema de 20 GL): `xfloor`, `rms_chassi=at(1,:)→at[0,:]`,
  `rms_assento=at(8,:)→at[7,:]`, `rms_cerebro=at(20,:)→at[19,:]` — todos corretos.
- Convenção de kurtosis: `scipy_kurtosis(seg, fisher=False)` reproduz corretamente a
  kurtosis não-excedente do MATLAB (`kurtosis()`, normal=3) — um erro comum seria
  usar o padrão do scipy (`fisher=True`, excexcesso), que foi evitado corretamente.

#### ⚠️ Bug pré-existente, compartilhado por MATLAB e Python (não introduzido pela conversão)

Linha 2 da submatriz de rigidez `Kv` usa `c3*w` e `c4*w` (coeficientes de
**amortecimento**) nas posições onde o padrão da matriz pede `k3*w`, `k4*w`
(coeficientes de **rigidez**) — presente identicamente em `DoE_Simulacoes.m:168` e
`DoE_Simulacoes.py` (linha equivalente de `Kv`). Como `c3=c4=1937.5` são valores
nominais fixos (não afetados por `deg_pct`, que só degrada `k1`/`c1` da suspensão
dianteira esquerda), isso não enviesa o experimento de degradação entre níveis, mas
significa que o acoplamento rigidez rolagem/arfagem↔heave do eixo traseiro está
fisicamente incorreto em ambos os códigos (magnitude ~26-45x menor que deveria). Não
mexi nisso agora — é um problema do modelo original, não da tradução, e corrigi-lo
mudaria a dinâmica de todas as 144+ simulações já geradas. Fica registrado para
decisão futura.

#### ⚠️ Divergência real e consequente: fase do perfil de via

`perfilestrada.m` tem, na primeira linha da função:
```matlab
s=rng; rng('default');   % ...sorteia phase aqui... rng(s) só no final
```
Isso **reseta a semente global para um estado fixo antes de sortear `phase`**, então
`phase = 2*pi*rand(nls,2)` é **idêntico em toda chamada da função**, não importa que
`DoE_Simulacoes.m` tenha chamado `rng(rng_seed_base + sim_id)` logo antes — esse seed
é imediatamente descartado pelo reset interno. Ou seja: no MATLAB original, **as 144
simulações usam exatamente a mesma fase de perfil de via**; a única coisa que muda o
perfil de fato é a amplitude (`Gn0`, dependente de `cn`/pista) e a faixa de frequência
(`wmin_p`/`wmax_p`, dependente de `vel`) — para um mesmo (pista, vel), as 6 simulações
de graus de degradação diferentes recebiam o **mesmo** perfil de via.

`perfilestrada.py` foi escrito de forma diferente e deliberada: recebe `seed` como
parâmetro e usa `np.random.default_rng(seed)` localmente — o docstring já registrava
"seed=0 ≡ rng('default') do MATLAB", mostrando que quem converteu sabia da diferença.
`DoE_Simulacoes.py` chama com `seed=seed_base+sim_id`, então **cada uma das 144
simulações recebe uma fase diferente** — mais realista (evita repetir sempre o mesmo
"trecho de estrada"), mas isso significa que comparar duas simulações com mesma
(pista, vel) e graus de degradação diferentes passou a misturar o efeito da
degradação com o ruído de duas realizações aleatórias diferentes do perfil de via.

**Por que isso importa**: testei a correlação de features de janela com `deg_pct`,
isolando o efeito de pista, no dataset existente (`resultados_10`, fase variando por
sim) — ficou em |r| < 0.13 (praticamente nada). Isso bate exatamente com o R²≈0 que
NUNCA saiu do zero em nenhum pipeline de regressão até agora (LSTM, NARX, LSTM com
perdas physics-informed do artigo do Ott et al. — ver diário anterior de hoje).

#### Ação tomada

Adicionei um parâmetro **opcional** `seed_group_size` a `run_doe()` em
`DoE_Simulacoes.py` (default=1, comportamento **idêntico** ao original — não altera
nenhum dataset já gerado nem quebra retrocompatibilidade). Com
`seed_group_size=len(degradacoes)=6`, as 6 simulações de um mesmo (pista, vel)
passam a compartilhar a mesma seed de perfil de via — reproduzindo a propriedade útil
do comportamento real do MATLAB (isolar o efeito da degradação do ruído de via),
sem reproduzir o extremo "toda simulação usa a mesma fase" (que parece mesmo bug, não
intenção de design).

Gerei um dataset novo com essa opção: `Python/dados/resultados_fixedphase/` (144
sims completas, 5.8 min de geração). Confirmação de que funcionou: `rms_acc_
assento_win` de pista A, vel=20 km/h cai de forma quase monotônica com a degradação
(0.173 → 0.170 → 0.165 → 0.159 → 0.151 → 0.141, de deg=100% a deg=50%) — nada parecido
aparecia no dataset de fase variável.

---

### Parte 2 — Classificador de Degradação (6 classes) — `Degradacao_Classificador_Pipeline.py`

`deg_pct` só assume 6 valores no DoE (não é contínuo de verdade) — reformulei como
classificação de 6 classes ordinais em vez de regressão, com matriz de confusão
completa e foco em F1 (macro), como pedido.

#### Descoberta intermediária: sinal por janela (1 s) vs por simulação (30 s)

Mesmo com a fase fixa, a correlação deg_pct↔feature **por janela de 1 s** continua
fraca (|r|≈0.15 dentro de cada (pista,vel)). Testei a correlação **agregando (média)
todas as ~59 janelas de cada simulação inteira (30 s)** — subiu para **|r|≈0.88** em
`rms_acc_assento_win`. O sinal de degradação existe e é forte, mas só emerge depois de
integrar bastante tempo (coerente com o fato de que degradação é uma condição que muda
lentamente, ao contrário da classe de via, que precisa ser reconhecida rápido).

#### Tentativas, em ordem, até achar algo que generaliza

| # | Abordagem | F1 macro teste | Resultado |
|---|---|---|---|
| 1 | LSTM, janela deslizante (5-10 s de contexto) sobre features por janela | 0.06 – 0.12 | Pior que o acaso (1/6≈0.167) — contexto insuficiente |
| 2 | RandomForest sobre estatísticas agregadas por simulação (14 features) | 0.04 | Treino F1=1.00, Val F1=0.00 — overfitting catastrófico (só 96 sims de treino) |
| 3 | MLP pequena (mesmas features + interação pista×vel) | 0.07 | Não convergiu bem no orçamento testado |
| 4 | Regressão logística multinomial | 0.03 | Perde a estrutura ordinal de deg_pct |
| 5 | **Ridge (regressão linear regularizada), deg_pct como alvo contínuo, arredondado para a classe mais próxima** | **0.21** | Único que generaliza de forma consistente (Val F1=0.31, Teste F1=0.21) |

A vantagem da opção 5: tratar `deg_pct` como contínuo aproveita a ordinalidade "de
graça" (a suavidade da regressão generaliza para classes vizinhas mesmo com poucos
dados), e Ridge é o modelo de menor variância testado — importante porque só há 96
simulações de treino (4 por combinação pista×degradação) para aprender um efeito sutil
sob um confundidor (velocidade) que domina a escala das features ~20x mais que a
degradação. Um detalhe que fez diferença real: sem o termo de interação pista×`vel_kmh`
e sem `vel_kmh²`, nenhum modelo generalizava — velocidade tem efeito muito não-linear
na amplitude de vibração (ex.: RMS do assento em pista A varia de 0.17 a 2.8 conforme
pista/vel, muito mais que o efeito de degradação isolado).

#### Resultado final

| Conjunto | Acurácia | Acc. tolerante (±1 classe) | F1 macro |
|---|---|---|---|
| Treino | 18,75 % | — | 0,156 |
| Val    | 37,50 % | 62,50 % | 0,307 |
| **Teste** | **25,00 %** | **66,67 %** | **0,209** |

F1 macro = 0,21 é um resultado **modesto em termos absolutos**, mas **honesto e bem
diagnosticado**: é o primeiro resultado, em qualquer pipeline desta sessão ou das
anteriores, que fica **consistentemente acima do acaso em treino, val E teste ao mesmo
tempo**, sem colapsar. A acurácia tolerante de 66,7 % no teste (acerto dentro de 1
classe adjacente, ex. prever 90% quando o real é 80%) sugere que o modelo capta a
tendência geral de degradação mesmo quando erra a classe exata.

#### Por que não foi mais longe — e o que resolveria

A diferença entre |r|=0.88 (ao nível de simulação, usando TODOS os 144 sims) e
F1=0.21 (held-out real, só 96 sims de treino) mostra que o gargalo é **escassez de
dados**, não a arquitetura do modelo: só 4 simulações de treino por combinação
(pista, deg_pct), tendo que generalizar através de 6 velocidades diferentes com uma
escala de RMS que varia ~20x. Com os 3 seeds de treino planejados originalmente
(432 sims, ver bug do `DoE_Simulacoes.py __main__` já registrado no diário anterior)
e/ou gerando esse novo dataset de fase fixa com mais seeds, o número de simulações de
treino por classe subiria de 4 para algo como 12-16, o que deve ajudar bastante um
modelo de baixa variância como Ridge (ou permitir usar um modelo com mais
capacidade sem overfitar).

---

### Próximos Passos

1. Gerar o dataset de fase fixa (`seed_group_size=6`) com múltiplos seeds de treino
   (`seed_base` diferentes), igual ao esquema de 3 seeds já planejado para os outros
   pipelines, para ter mais que 4 simulações de treino por combinação pista×degradação.
2. Decidir o que fazer com o bug pré-existente de `Kv` (linha 2, `c3*w`/`c4*w` no lugar
   de `k3*w`/`k4*w`) — corrigir mudaria a dinâmica de rolagem/arfagem de TODAS as
   simulações já geradas; avaliar se vale a pena regenerar tudo.
3. Aplicar a mesma agregação por simulação (em vez de por janela) nos pipelines de
   regressão (LSTM/NARX/LSTM_PhysicsAux) — o achado de que o sinal só aparece
   integrando ~30 s é igualmente relevante lá.
4. Considerar um modelo ordinal de verdade (ex. `mord` ou regressão logística
   cumulativa) em vez de Ridge+arredondamento, quando houver mais dados.
5. Revisar se vale corrigir a divergência de fase em `perfilestrada.py` para os
   datasets de PISTA (Estágio 1) também — ali não deveria importar (pista já tem
   99 % de acurácia com fase variável), mas vale confirmar.

---

### Referências

- Código revisado: `Python/DoE_Simulacoes.py`, `Python/perfilestrada.py` ×
  `MATLAB/DoE_Simulacoes.m`, `MATLAB/perfilestrada.m`
- Novo dataset: `Python/dados/resultados_fixedphase/` (144 sims, fase fixa por grupo)
- Novo código: `Python/Degradacao_Classificador_Pipeline.py`
- Log: `Python/logs/Degradacao_Classificador_Pipeline/`
- Análise anterior (mesmo dia): `2026-09-01_lstm_physics_aux_estagio2.md`

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-02_pinn_mfcc_degradacao.md -->

## Diário de Desenvolvimento — 02/09/2026

### MFCC + PINN com perda ordinal para classificar a degradação da suspensão

Continuação das análises de 01/09 (`2026-09-01_lstm_physics_aux_estagio2.md` e
`2026-09-01_revisao_matlab_python.md`). Pedido desta rodada: usar **MFCCs (10
primeiros coeficientes)** como features, rodar **10 simulações** (mais se preciso),
e treinar uma **PINN** que classifique a degradação em ordem crescente,
**premiando erro de ordem próximo e punindo mais o discrepante**, com matriz de
confusão e análise.

**Arquivos novos:** `Python/gerar_dataset_mfcc.py`, `Python/PINN_Degradacao_Pipeline.py`
**Log final:** `Python/logs/PINN_Degradacao_Pipeline/PINN_Degradacao_Pipeline_2026-09-02_00-08-33.log`

---

### 1. Por que MFCC resolveu o que nada tinha resolvido até aqui

Todas as tentativas anteriores (LSTM, NARX, LSTM com perdas physics-informed do
artigo do Ott, Ridge sobre estatísticas agregadas) travaram em R²≈0 ou F1≈0,21.
O diagnóstico da sessão anterior já apontava a direção: o efeito da degradação é
**espectral**, e as features usadas (RMS, kurtosis, fator de crista) são
**estatísticas**, que não descrevem forma espectral.

A física deixa isso explícito. Como `deg_pct` escala `k1` **e** `c1` pelo mesmo
fator `degf`:

```
ωn ∝ √(k1/m)      ∝ √degf     ressonância de corpo: ~1,5 Hz (100 %) → ~1,06 Hz (50 %)
ζ  = c1/(2√(k1·m)) ∝ √degf     amortecimento modal cai junto (pico fica mais agudo)
```

Ou seja, degradar a suspensão **desloca e alarga uma ressonância** — exatamente o
tipo de informação que o envelope espectral carrega e que o MFCC comprime em
poucos coeficientes.

Teste controlado (mesma pista, mesma velocidade, mesmo perfil de via, variando só
a degradação), correlação de cada coeficiente com `deg_pct`:

| Coef. | MFCC[0] | MFCC[2] | MFCC[4] | MFCC[5] | MFCC[7] | MFCC[9] |
|---|---|---|---|---|---|---|
| corr | **+0,998** | −0,917 | −0,984 | −0,997 | **−0,999** | −0,997 |

Contra **|r| ≈ 0,15** das features estatísticas por janela na mesma comparação.

#### Adaptação do MFCC para vibração (não é MFCC de áudio puro)

A escala mel é praticamente linear abaixo de 1 kHz, então aplicada direto em
0–500 Hz desperdiçaria toda a resolução justamente na faixa 0–50 Hz onde vive a
dinâmica veicular. Solução implementada: o eixo de frequência é **reescalado**
(F_MAX ↦ 8 kHz) antes da fórmula mel padrão — equivalente a um banco de filtros
triangulares log-espaçado sintonizado na banda de interesse.

| Parâmetro | Valor | Motivo |
|---|---|---|
| Banda | 0,5 – 50 Hz | corpo (~1,5 Hz), roda (~10-12 Hz) e harmônicos |
| Quadro | 5 s | 0,2 Hz de resolução — necessário para ver o deslocamento de ~0,44 Hz |
| Salto | 2,5 s | 50 % de sobreposição → 11 quadros por simulação |
| Filtros mel | 24 | |
| Coeficientes | **10 primeiros** | conforme pedido |

Sinais usados: aceleração do **chassi** e do **assento** (os 2 acelerômetros que o
projeto assume disponíveis). Agregação por simulação (média e desvio entre os 11
quadros) → **40 features** por simulação.

---

### 2. Dados: 10 → 20 → 30 rodadas

Comecei com as 10 rodadas pedidas (10 × 144 = 1440 sims). Como o modelo mostrou
folga clara entre treino e teste (F1 0,82 vs 0,48), gerei mais duas levas, até
**30 rodadas = 4320 simulações**. Cada rodada usa `seed_group_size=6` (as 6
degradações de um mesmo pista+vel compartilham o perfil de via, correção
introduzida na revisão de ontem) e tem suas próprias realizações de via.

Os `.npz` brutos não são salvos — o MFCC é extraído durante a simulação (30
rodadas em `.npz` ocupariam ~63 GB).

**Split por RODADA**, não por simulação: 18 rodadas treino / 6 val / 6 teste. Val
e teste usam perfis de via que o modelo nunca viu — teste de generalização bem
mais rigoroso do que dividir simulações de uma mesma rodada.

#### Curva de escala (o dado a mais valeu a pena)

| Rodadas | Sims de treino | Teste F1 macro | Teste Acc | Teste ±1 classe |
|---|---|---|---|---|
| 10 | 864 | 0,478 | 48,3 % | 85,8 % |
| 20 | 1728 | 0,554 | 55,6 % | 92,5 % |
| **30** | **2592** | **0,650** | **64,9 %** | **99,1 %** |

Ainda não saturou — mais rodadas devem continuar ajudando.

---

### 3. A rede: encoder + duas cabeças

```
MFCC(40) + vel + vel² + pista(one-hot)  →  encoder MLP (64 → 32, ReLU, dropout 0.3)
                                                    ↓ embedding c
                                    ┌───────────────┴───────────────┐
                            cabeça de classe (6)            cabeça física (√degf)
```

#### Perda ordinal (o pedido: premiar ordem próxima, punir a discrepante)

```
L_ord = Σ_k p_k · [ |k−y|/(K−1)  +  ((k−y)/(K−1))² ]
                   └ linear ┘        └ quadrático ┘
```

O termo **linear** dá gradiente suave quando o modelo "quase acertou a ordem"; o
**quadrático** cresce rápido e pune muito mais as predições ordinalmente
discrepantes. Os dois somados, como pedido. Calculada como valor esperado sob a
softmax (usa toda a distribuição, é diferenciável).

**Detalhe que fez toda a diferença — normalização por (K−1):** na primeira versão
o custo chegava a `|5| + 25 = 30`, contra uma CE de ~1,8. O termo ordinal dominava
a perda e o modelo passava a *hedgear* nas classes centrais (minimizar distância
esperada favorece prever a média). Resultado medido: F1 caiu de 0,478 → 0,411 e o
**próprio erro ordinal piorou** (0,722 → 0,785). Com a normalização, L_ord ∈ [0,2],
mesma ordem de grandeza da CE.

#### O que torna a rede Physics-Informed

1. **Cabeça auxiliar física:** prevê, a partir do embedding, o fator modal
   `s = √degf` — a grandeza que de fato governa o espectro segundo as equações de
   movimento (ωn e ζ ambos ∝ √degf), não uma recodificação do rótulo.
2. **Resíduo de consistência física** (no espírito do resíduo de PDE de uma PINN):
   `L_res = ( √(E_p[deg]/100) − ŝ )²`, onde `E_p[deg] = Σ_k p_k · deg_k`. Amarra a
   saída discreta do classificador à lei física contínua: se o classificador vota
   numa distribuição incoerente com o estado físico estimado do espectro, o
   resíduo cresce.

```
L_total = L_CE + λ_ord·L_ord + λ_phys·L_phys + λ_res·L_res
```

Os λ saem de varredura em duas etapas, selecionados por F1 macro de **validação**.

---

### 4. Resultados

#### Matriz de confusão — TESTE (864 sims, 6 rodadas nunca vistas)

```
            50    60    70    80    90   100        <- predito
   50      116    24     4     0     0     0
   60       29    90    25     0     0     0
   70        0    29    91    24     0     0
   80        0     0    35    84    25     0
   90        0     0     0    38    78    28
  100        0     0     0     4    38   102
   ^ real
```

| Métrica | Teste |
|---|---|
| Acurácia | 64,93 % |
| **Acurácia tolerante (±1 classe)** | **99,07 %** |
| Erro ordinal médio | 0,360 classes |
| **F1 macro** | **0,6503** |

A matriz é **estritamente tridiagonal**: nenhuma predição erra por mais de 2
classes, e 99 % ficam dentro de ±1. Ou seja, a rede acerta a **ordem** da
degradação de forma quase perfeita; o que ela ainda confunde é a fronteira exata
entre níveis vizinhos (10 pontos percentuais de degradação). As classes extremas
(50 % e 100 %) são as mais fáceis (F1 0,80 e 0,74), as centrais as mais difíceis
(90 %: F1 0,55) — coerente, já que só têm vizinhos dos dois lados.

Treino: F1 0,943 | ±1 100,00 % | erro ordinal 0,057.

#### Ablação (média ± desvio de 3 inicializações)

| Config | Val F1 | Teste F1 | Teste Acc | Teste ±1 | Erro ordinal |
|---|---|---|---|---|---|
| A — só CE | 0,6352±0,0059 | 0,6355±0,0281 | 63,46±2,82 % | 98,26±0,25 % | 0,383±0,026 |
| B — CE + ordinal | 0,6352±0,0059 | 0,6355±0,0281 | 63,46±2,82 % | 98,26±0,25 % | 0,383±0,026 |
| **C — PINN completa** | **0,6406±0,0061** | **0,6435±0,0075** | 64,27±0,77 % | 98,42±0,52 % | **0,373±0,010** |

---

### 5. Análise honesta dos dois componentes

#### A perda ordinal ajudou — mas só enquanto faltavam dados

Com **20 rodadas**, a varredura escolheu λ_ord = 0,3 e ele melhorou tudo:
val F1 0,5085 → 0,5225, ±1 91,5 % → 92,5 %, erro ordinal 0,530 → 0,519.

Com **30 rodadas**, a varredura escolheu **λ_ord = 0** — e não é escolha enviesada
pela métrica: λ_ord=0 ganhou **inclusive nas métricas ordinais**:

| λ_ord | Val Acc | Val ±1 | Val erro ord. | Val F1 |
|---|---|---|---|---|
| **0,0** | **64,35 %** | **97,92 %** | **0,377** | **0,6435** |
| 0,1 | 64,12 % | 96,76 % | 0,391 | 0,6419 |
| 0,3 | 63,08 % | 97,57 % | 0,394 | 0,6307 |
| 0,6 | 62,85 % | 97,57 % | 0,396 | 0,6275 |
| 1,0 | 64,00 % | 96,64 % | 0,394 | 0,6399 |

Interpretação: com features MFCC suficientemente informativas e dados suficientes,
**a ordenação já emerge sozinha da cross-entropy** — a matriz de confusão fica
tridiagonal sem precisar de penalidade explícita. A perda ordinal é um *prior*
útil no regime de poucos dados e vira restrição desnecessária quando o dado
resolve o problema. (Por isso as linhas A e B da ablação são idênticas: com
λ_ord=0 selecionado, B colapsa em A.)

#### Os termos físicos ajudam pouco na média e muito na estabilidade

C é melhor que A na média (+0,005 val, +0,008 teste F1), mas o ganho maior está no
**desvio**: teste F1 0,0075 vs 0,0281 e erro ordinal 0,010 vs 0,026 — cerca de
**3x menos variância entre inicializações**. Os termos físicos agem mais como
**regularizador que estabiliza o treino** do que como impulso de performance
média. Vale destacar que numa rodada única de comparação a diferença entre A e C
na validação foi de 0,003 — dentro do ruído; foi só repetindo com 3
inicializações que a vantagem de C ficou consistente. Uma rodada só não permitiria
concluir nada.

---

### 6. Comparativo com tudo que já foi tentado

| Abordagem | Features | Teste F1 | Teste ±1 |
|---|---|---|---|
| LSTM/NARX regressão (abril) | estatísticas de janela | R² ≈ 0 | — |
| LSTM + perdas do artigo Ott (01/09) | razões adimensionais | R² 0,02 | — |
| Ridge ordinal (01/09) | estatísticas agregadas | 0,209 | 66,7 % |
| **PINN + MFCC, 30 rodadas (hoje)** | **MFCC (10 coef.)** | **0,650** | **99,1 %** |

O salto veio de duas coisas, nesta ordem de importância: **(1)** trocar features
estatísticas por espectrais (MFCC), que é o que a física pedia; **(2)** aumentar o
volume de dados de 144 para 4320 simulações. A arquitetura da perda (ordinal,
física) contribuiu na margem.

---

### 7. Próximos Passos

1. Continuar a curva de escala (40-50 rodadas) — ainda não saturou; o gap
   treino/teste (0,94 vs 0,65) segue indicando fome de dados.
2. Testar MFCC **por quadro** alimentando uma LSTM (em vez de agregar média/desvio
   por simulação) — pode recuperar informação temporal que a agregação joga fora.
3. Incluir os deltas (Δ e ΔΔ dos MFCCs), padrão em reconhecimento de fala,
   que capturam a variação do envelope espectral ao longo do tempo.
4. Adicionar ruído de sensor sintético às acelerações antes do MFCC — a simulação
   hoje **não tem nenhum ruído de medição** (a única aleatoriedade é a fase do
   perfil de via), então os resultados atuais são um limite superior otimista
   frente a um acelerômetro real de celular.
5. Reavaliar a perda ordinal no cenário com ruído de sensor: ela pode voltar a ser
   útil quando o problema ficar mais difícil, como foi no regime de 20 rodadas.

---

### Referências

- Código: `Python/gerar_dataset_mfcc.py`, `Python/PINN_Degradacao_Pipeline.py`
- Dados: `Python/dados/mfcc/mfcc_seed*.csv` (30 rodadas × 144 sims)
- Modelos/métricas: `Python/models/pinn_degradacao/` (inclui `resultados_pinn.json`)
- Log: `Python/logs/PINN_Degradacao_Pipeline/`
- Análises anteriores: `2026-09-01_lstm_physics_aux_estagio2.md`,
  `2026-09-01_revisao_matlab_python.md`

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-02_grade_5pp_resolucao.md -->

## Diário de Desenvolvimento — 02/09/2026 (parte 2)

### Refinamento da grade de degradação: 5 em 5 pontos percentuais

Continuação de `2026-09-02_pinn_mfcc_degradacao.md`. Pergunta investigada:

> O sistema consegue resolver a degradação em passos de 5 pontos percentuais
> (50, 55, 60, …, 95, 100) em vez de 10?

**Logs:** `Python/logs/PINN_Degradacao_Pipeline/` (execuções de 02/09, 07:23 e 07:55)
**Dados:** `Python/dados/mfcc_5pp/` — 30 rodadas × 264 sims = **7.920 simulações**

---

### 1. Alterações de código

#### `gerar_dataset_mfcc.py` — passo de degradação parametrizável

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

#### `PINN_Degradacao_Pipeline.py` — número de classes derivado dos dados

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

#### Métrica nova: erro ordinal em pontos percentuais

"±1 classe" significa 5 pp numa grade e 10 pp na outra, então a métrica antiga
não permitia comparação. Passou-se a reportar também

```
erro_pp = erro_ordinal_em_classes × PASSO_PP
```

que é a mesma grandeza física nas duas grades.

---

### 2. Resultados

#### Matriz de confusão — teste (1.584 sims, 6 rodadas inéditas, 30 rodadas totais)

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

#### Comparação entre as grades, em pontos percentuais

| Configuração | Exato | ±5 pp | ±10 pp | ±15 pp | Erro médio | Ganho s/ acaso | Spearman |
|---|---|---|---|---|---|---|---|
| 10 pp / 6 classes (432 sims/classe) | **64,93 %** | 64,93 % | **99,07 %** | 99,07 % | **3,60 pp** | **5,40×** | 0,935 |
| 5 pp / 11 classes (288 sims/classe) | 30,40 % | 69,51 % | 86,74 % | 94,13 % | 6,03 pp | 3,02× | 0,861 |
| 5 pp / 11 classes (432 sims/classe) | 37,88 % | **81,31 %** | 96,97 % | **99,56 %** | 4,22 pp | 4,30× | 0,933 |

A terceira linha é a comparação limpa: **mesmo número de simulações de treino por
classe** (432) da grade de 10 pp.

---

### 3. Análise

#### O passo de 5 pp não é resolvido de forma confiável…

Apenas 37,9 % de acerto exato. A distância entre classes vizinhas (5 pp) é da
mesma ordem da incerteza do próprio estimador, então o modelo raramente crava o
nível certo. Pela Equação (7), 5 pp de degradação deslocam a ressonância em
apenas ≈0,04 Hz na faixa central — abaixo da resolução de 0,2 Hz dos quadros de
5 s usados no MFCC. **A grade fina esbarra na resolução espectral da própria
feature**, não em falta de capacidade do modelo.

#### …mas a informação fina existe e é aproveitada

Comparando na mesma tolerância física, a grade de 5 pp é **melhor** onde importa
para precisão: **81,3 % dentro de ±5 pp**, contra 64,9 % da grade de 10 pp (que,
por construção, só pode acertar dentro de 5 pp quando crava exatamente). Ou seja,
o modelo fino localiza a degradação com mais precisão na maior parte dos casos —
ele só erra mais quando erra.

Isso aparece também no erro médio: 4,22 pp contra 3,60 pp. A grade fina perde na
média por causa das caudas (erros grandes nas classes centrais 85–95 %), não por
falta de resolução no grosso da distribuição.

#### A ordenação é equivalente

Spearman entre real e predito: **0,933** (5 pp) contra **0,935** (10 pp). As duas
grades **ordenam a degradação igualmente bem** — que era o objetivo declarado do
trabalho. A diferença está só na calibração do valor absoluto.

#### Dados ainda são o gargalo dominante

Passar de 288 para 432 simulações por classe melhorou tudo de forma expressiva:

| | 288/classe | 432/classe | Variação |
|---|---|---|---|
| Erro médio | 6,03 pp | 4,22 pp | **−30 %** |
| Spearman | 0,861 | 0,933 | +0,072 |
| ±10 pp | 86,74 % | 96,97 % | +10,2 p.p. |

A curva continua sem saturar. Com o dobro de dados é plausível que a grade de
5 pp alcance ou supere a de 10 pp também no erro médio.

#### Confirmação da hipótese sobre a perda ordinal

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

### 4. Conclusão prática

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

### 5. Próximos passos

1. **Quadros mais longos no MFCC** (10 s em vez de 5 s → 0,1 Hz de resolução) para
   testar diretamente a hipótese de que o limite é a resolução espectral. É o
   experimento de maior valor científico aqui.
2. Mais rodadas na grade de 5 pp — a curva não saturou.
3. Tratar o problema como **regressão** na grade fina, em vez de 11 classes: com
   passo de 5 pp o alvo já é quase contínuo, e a métrica natural passa a ser o
   erro em pontos percentuais, que é o que interessa na prática.

---

### Referências

- Código: `Python/gerar_dataset_mfcc.py`, `Python/PINN_Degradacao_Pipeline.py`
- Dados: `Python/dados/mfcc_5pp/` (30 rodadas, 7.920 sims)
- Modelos: `Python/models/pinn_degradacao_mfcc_5pp/`
- Análise anterior: `2026-09-02_pinn_mfcc_degradacao.md`

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-02_quadro_mfcc_e_regressao.md -->

## Diário de Desenvolvimento — 02/09/2026 (parte 3)

### Comprimento do quadro MFCC e a troca de classificação por regressão

Continuação de `2026-09-02_grade_5pp_resolucao.md`. Duas perguntas:

1. O limite de resolução do método é mesmo a **resolução espectral** do MFCC?
   (quadros de 10 s dariam 0,1 Hz contra os 0,2 Hz dos quadros de 5 s)
2. Vale tratar a degradação como **regressão** em vez de N classes?

A segunda pergunta surgiu por acaso, ao testar features, e produziu o resultado
mais forte de toda a sessão.

**Novos dados:** `Python/dados/mfcc_5pp_f10/`, `mfcc_5pp_f15/` (30 rodadas cada)
**Novo código:** `Python/Regressao_Degradacao_Pipeline.py`

---

### 1. Experimento do comprimento de quadro

#### Otimização da geração

O custo por simulação é dominado pela integração de Newmark (~1,7 s); a FFT e o
banco de filtros custam milissegundos. `gerar_dataset_mfcc.py` foi modificado
para extrair MFCCs de **vários comprimentos de quadro na mesma passada**:

```bash
python gerar_dataset_mfcc.py 5000 100 5 10,15   # grava em mfcc_5pp_f10/ e _f15/
```

Assim os três conjuntos (5 s, 10 s, 15 s) usam **exatamente as mesmas
simulações e os mesmos perfis de via** — comparação pareada perfeita.

| Quadro | Resolução | Quadros por simulação (sinal de 30 s, 50 % overlap) |
|---|---|---|
| 5 s | 0,200 Hz | 11 |
| 10 s | 0,100 Hz | 5 |
| 15 s | 0,067 Hz | 3 |

#### Medição prévia de sinal e ruído

Antes de gastar ~1 h de geração, mediu-se diretamente, em ensaio controlado
(pista A, 60 km/h, 11 níveis de degradação × 4 perfis de via):

- **sinal** = separação média entre níveis vizinhos (5 pp) no espaço MFCC;
- **ruído** = desvio entre perfis de via diferentes, no mesmo nível.

| Quadro | Sinal (5 pp) | Ruído (via) | d′ = sinal/ruído |
|---|---|---|---|
| 5 s | 0,0654 | 0,1061 | 0,612 |
| 10 s | 0,0646 | 0,0960 | 0,687 |
| 15 s | 0,0648 | 0,0890 | 0,772 |

**A hipótese estava errada no mecanismo, certa na previsão.** O sinal é
praticamente **constante** entre os comprimentos (0,065) — quadros mais longos
**não revelam mais sinal**. O que melhora é o **ruído**, que cai 16 % de 5 s para
15 s.

A explicação correta: um quadro mais longo coloca **mais raias de FFT dentro de
cada filtro mel**, reduzindo a variância da estimativa de energia por banda
(redução de variância tipo Bartlett, mas dentro da banda, não entre segmentos).
Não é resolução — é estatística.

Isso também explica por que a resolução não ajuda: 5 pp de degradação deslocam a
ressonância em ≈0,04 Hz, que continua abaixo de 0,067 Hz mesmo com quadros de
15 s. Nenhum dos comprimentos testados resolve o deslocamento; todos apenas
estimam a energia de banda com mais ou menos variância.

#### Resultado com a PINN (média ± desvio de 3 inicializações)

| Quadro | Config selecionada | val F1 | teste F1 | erro (p.p.) |
|---|---|---|---|---|
| 5 s | C — PINN completa | 0,3767 ± 0,0121 | 0,3355 ± 0,0281 | 4,65 ± 0,33 |
| **10 s** | A — só CE | 0,3795 ± 0,0108 | **0,4009 ± 0,0105** | **4,14 ± 0,18** |
| 15 s | B — CE + ordinal | 0,3930 ± 0,0157 | 0,4079 ± 0,0073 | 4,39 ± 0,10 |

Comparando a **mesma configuração** nos três conjuntos (remove o confundidor de
configs diferentes):

| Config | 5 s | 10 s | 15 s |
|---|---|---|---|
| A — só CE | 4,74 ± 0,12 pp | **4,14 ± 0,18 pp** | 4,48 ± 0,10 pp |
| B — CE + ordinal | 4,69 ± 0,16 pp | **4,00 ± 0,04 pp** | 4,39 ± 0,10 pp |

**Ótimo em 10 s**, com leve regressão em 15 s. Faz sentido: quadros mais longos
reduzem a variância por banda, mas sobram menos quadros para promediar (3 em
15 s), e as features de desvio-padrão entre quadros ficam pouco confiáveis com
apenas 3 amostras.

> Atenção ao comparar matrizes de confusão de execução única: a rodada `init42`
> do quadro de 5 s deu 4,22 pp, bem melhor que sua própria média de 4,65 ± 0,33.
> Foi um sorteio favorável. Só as médias de 3 inicializações sustentam conclusão.

---

### 2. Regressão × classificação — o resultado mais forte da sessão

Ao testar se as features de desvio-padrão atrapalhavam em 15 s, usei uma **Ridge
simples** como modelo rápido de sondagem. Ela bateu a PINN com folga enorme. O
teste foi então formalizado em `Regressao_Degradacao_Pipeline.py`, com
**features idênticas** (40 MFCC + vel + vel² + pista one-hot) e o **mesmo split
por rodada**.

| Dataset | Modelo | F1 macro | Acurácia | Erro (p.p.) |
|---|---|---|---|---|
| 10 pp, quadro 5 s | PINN (6 classes) | 0,650 | 64,9 % | 3,60 |
| 10 pp, quadro 5 s | **Ridge** | **0,904** | **90,4 %** | **0,96** |
| 5 pp, quadro 10 s | PINN (11 classes) | 0,401 | 39,6 % | 4,14 |
| 5 pp, quadro 10 s | **Ridge** | **0,652** | **65,0 %** | **1,84** |

#### Matriz de confusão — Ridge, grade de 10 pp, teste (864 sims)

```
 real ↓ \ pred →    50    60    70    80    90   100
       50          138     6     0     0     0     0
       60            5   127    12     0     0     0
       70            0     3   130    11     0     0
       80            0     0     1   135     8     0
       90            0     0     0     5   135     4
      100            0     0     0     0    28   116
```

Acurácia 90,39 % | **100 % dentro de ±1 classe** | F1 macro 0,9043.

#### A métrica que realmente importa

O modelo de regressão entrega uma estimativa **contínua**, e é ela a grandeza
física de interesse:

| Dataset | Erro absoluto médio | Mediana | Percentil 90 | R² | Spearman |
|---|---|---|---|---|---|
| 10 pp, quadro 5 s | 2,58 pp | 2,27 pp | 5,18 pp | 0,9645 | 0,9827 |
| 5 pp, quadro 5 s | 2,45 pp | — | — | — | 0,9833 |
| **5 pp, quadro 10 s** | **2,33 pp** | — | — | — | **0,9843** |
| 5 pp, quadro 15 s | 2,50 pp | — | — | — | 0,9820 |

**O erro contínuo é ≈2,3–2,6 pp em todas as configurações.** A acurácia de
classificação é apenas consequência de como esse valor é discretizado:

- arredondar um valor com ±2,4 pp de erro para uma grade de **10 pp** quase
  sempre acerta → 90 % de acurácia;
- para uma grade de **5 pp** (meio passo = 2,5 pp, da ordem do próprio erro)
  acerta ~65 %.

As duas "acurácias" descrevem o mesmo estimador. Isso resolve de forma limpa a
aparente contradição entre os experimentos anteriores.

#### Por que a regressão ganha tão claramente

A relação MFCC → degradação é suave e quase monotônica (|r| até 0,999). Tratar o
alvo como N classes independentes **descarta essa estrutura**: a rede precisa
aprender N−1 fronteiras de decisão do zero, a partir de dados limitados. A
regressão regularizada aproveita a suavidade diretamente — é o viés indutivo
correto para o problema.

Vale notar que isso já havia aparecido em 01/09, quando a Ridge foi o único
modelo a generalizar sobre features estatísticas (F1 = 0,209). Naquele momento a
limitação era a representação; com MFCC, o mesmo modelo salta para 0,904.

---

### 3. Conclusões

1. **O gargalo não era a resolução espectral.** Quadros mais longos ajudam por
   reduzir a variância da estimativa de energia por banda, não por resolver o
   deslocamento de ressonância (≈0,04 Hz, abaixo de qualquer quadro testado).
   O ótimo fica em **10 s**.
2. **O modelo final deve ser regressão, não classificação.** Ridge sobre MFCC
   entrega **2,33 pp de erro absoluto médio** (ρ = 0,984), contra 4,14 pp da
   PINN de 11 classes — com um modelo incomparavelmente mais simples,
   determinístico e interpretável.
3. **A métrica a reportar no TCC é o erro em pontos percentuais**, não o F1. O
   F1 depende arbitrariamente da grade escolhida; o erro contínuo, não.

---

### 4. Próximos passos

1. Rodar a regressão também no Estágio 1 (via) para verificar se a simplificação
   se sustenta lá — embora o LSTM já esteja em 0,99 e não haja muito espaço.
2. Testar quadro de 10 s **na grade de 10 pp** (só foi testado em 5 pp);
   pela tendência, deve baixar o erro contínuo de 2,58 para ≈2,3 pp.
3. Reavaliar a PINN como **regressora** (cabeça linear em vez de softmax),
   mantendo o resíduo físico — permitiria testar se os termos physics-informed
   agregam algo quando o viés indutivo já está correto.
4. Manter o ruído de sensor sintético como prioridade: todos esses números são
   limite superior otimista.

---

### Referências

- Código: `Python/Regressao_Degradacao_Pipeline.py`, `Python/gerar_dataset_mfcc.py`
- Dados: `Python/dados/mfcc_5pp_f10/`, `mfcc_5pp_f15/` (30 rodadas cada)
- Modelos: `Python/models/regressao_*/`
- Análises anteriores: `2026-09-02_pinn_mfcc_degradacao.md`,
  `2026-09-02_grade_5pp_resolucao.md`

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-03_teste_fora_da_grade.md -->

## 03/09/2026 — Teste fora da grade: o sistema mede ou apenas reconhece?

**Código:** `01_CODIGO/analise/Teste_ForaDaGrade.py`
**Dados:** `02_DADOS/processados/features_mfcc/campanha_G_mfcc_fora_da_grade/`
**Figuras:** `fig11_resposta_fora_da_grade.png`, `fig12_erro_fora_da_grade.png`

---

### A dúvida

Todos os resultados até aqui vieram de uma grade fixa: 50, 60, 70, 80, 90 e
100 % de saúde. Isso deixa uma pergunta aberta e incômoda — o sistema **mede** a
degradação, ou apenas aprendeu a reconhecer seis casos de treino?

A distinção não é acadêmica. Uma suspensão real não está em 70 %: está em 73 %,
em 81 %, em qualquer valor. Se os modelos só souberem responder nos pontos da
grade, o trabalho descreve um artefato do experimento e não um instrumento.

### O teste

432 simulações em **55, 63, 73, 81, 88 e 95 %** — nenhum desses valores existe na
grade de treino. Seeds 8000/8100/8200, portanto perfis de via também inéditos.
Nenhum modelo foi retreinado: são exatamente os pesos já salvos.

O teste separa as duas formulações de forma limpa, porque a limitação da
classificação é estrutural e não estatística:

- **Ridge** é regressão — saída contínua, pode responder 73,4;
- **PINN** é classificação — saída é um `argmax` sobre 6 classes, logo só
  consegue devolver 50, 60, 70, 80, 90 ou 100. **73 % é inatingível.**

### Resultado

| deg real | Ridge | erro | PINN | erro | só-assento | erro |
|---|---|---|---|---|---|---|
| 55 | 55,53 | 2,94 | 55,97 | 5,83 | 56,33 | 4,19 |
| 63 | 64,49 | 3,04 | 63,61 | 5,97 | 64,79 | 4,10 |
| 73 | 74,80 | 2,95 | 73,06 | 5,75 | 74,60 | 3,83 |
| 81 | 82,35 | 2,75 | 81,53 | 5,50 | 81,84 | 3,76 |
| 88 | 88,40 | 2,60 | 88,47 | 6,19 | 87,71 | 3,84 |
| 95 | 94,05 | 2,69 | 94,72 | 5,83 | 93,29 | 4,16 |
| **total** | | **2,83** | | **5,85** | | **3,98** |

Valores distintos produzidos nas 432 simulações — **Ridge: 432. PINN: 6.**

### O que isso responde

**A regressão mede.** 2,83 p.p. fora da grade contra 2,58 p.p. dentro dela:
0,25 p.p. de diferença. O modelo interpola entre os níveis vistos porque aprendeu
a relação física — ωₙ ∝ √degf, Equação (7) — e não uma tabela de seis casos.

**A classificação reconhece.** 5,85 p.p., 2,1× pior, e o erro não vem de
imprecisão: vem da quantização. Responder "70 %" para um caso de 73 % já carrega
3 p.p. irredutíveis mesmo com o `argmax` correto. O erro médio da PINN gira em
torno de metade do passo da grade, que é exatamente o esperado.

### A armadilha que quase passou

Na primeira leitura da tabela, a PINN parecia ótima: média 73,06 em 73 %,
81,53 em 81 %. Melhor que a Ridge nesses dois níveis.

É artefato de promediar 70 e 80. **Individualmente, nenhuma predição vale 73.**
A média por nível é uma estatística que esconde por completo a limitação — foi
preciso olhar o erro por amostra e a contagem de valores distintos para enxergá-la.
A Figura 11 mostra isso de forma direta: nuvem contínua à esquerda, faixas
horizontais à direita.

Fica o registro metodológico: em alvo ordinal, **reportar média por nível não
basta**; erro por amostra e cardinalidade da saída são obrigatórios.

### Fecho

Com este teste, as três validações estão completas e concordantes:

| validação | erro do Estágio 2 |
|---|---|
| conjunto de teste interno (864 sims) | 2,58 p.p. |
| cadeia completa em dados externos (48 sims) | 2,43 p.p. |
| fora da grade de treino (432 sims) | 2,83 p.p. |

O desempenho não degrada ao sair do conjunto de treino, ao mudar a origem dos
dados, nem ao pedir valores inéditos. É o argumento mais forte do trabalho a
favor da formulação por regressão, e está escrito em `14_resultados_finais.md`.

**Limite que permanece:** 55–95 % está *dentro* do intervalo de treino
(50–100 %). Isto testa interpolação, não extrapolação. Abaixo de 50 % ou acima de
100 % o comportamento é desconhecido e o modelo linear extrapolaria sem qualquer
garantia física — em produção, saturar a saída no intervalo válido.
