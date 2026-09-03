# Diário de Desenvolvimento — 01/09/2026

## Execução: LSTM_PhysicsAux_Pipeline.py — perdas physics-informed no Estágio 2

**Novo arquivo:** `Python/LSTM_PhysicsAux_Pipeline.py`
**Log da rodada final:** `Python/logs/LSTM_PhysicsAux_Pipeline/LSTM_PhysicsAux_Pipeline_2026-09-01_18-50-02.log`
**Base usada:** `Python/dados/resultados_10/dataset_ML.csv` — **1 único seed** (144 sims, grade
fatorial completa 4 pistas × 6 graus × 6 vel), não os 3 seeds do desenho original — ver
"Contexto" abaixo.

---

## Motivação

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

### Resumo do artigo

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

## Arquitetura implementada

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

## Bug encontrado e corrigido durante a implementação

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

## Resultados

### Estágio 1 — Classificador de Via (com `rms_acc_chassi_win` restaurado)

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

### Estágio 2 — Regressor de Degradação (Physics-Aux)

| Conjunto | RMSE | MAE | R² |
|---|---|---|---|
| Treino   | 16,47 % | 14,15 % | 0,070 |
| Val      | 16,96 % | 15,20 % | 0,014 |
| **Teste**| **16,91 %** | **14,83 %** | **0,020** |

Melhora real frente ao baseline sem perdas auxiliares (R² = 0,000 exato — o modelo
antigo estava prevendo a média constante), mas ainda muito abaixo do que se esperaria
de um modelo útil. Early stop na época 40 (melhor na 10) — convergência muito rápida
para um patamar baixo, sinal de que o gradiente disponível é fraco.

### Diagnóstico da cabeça auxiliar `atm_pista` (Estágio 2, sem ver o Estágio 1)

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

## Por que o Estágio 2 continua fraco — diagnóstico com os dados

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

## Próximos Passos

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

## Ambiente

Esta cópia do repositório (Linux) não tinha `torch`/`scikit-learn`/`joblib`
instalados — só `numpy/scipy/pandas/pyarrow` (`requirements.txt` desatualizado,
os pipelines originais também não rodariam aqui sem isso). Instalados no
`.venv` local (`torch` CPU-only — o modelo é pequeno demais para precisar de GPU;
há uma GTX 970 disponível na máquina, mas não foi necessária) e adicionados ao
`requirements.txt`.

---

## Referências

- Artigo: `Referencias/Redes Neurais artificiais/Base - 2025 Ott PI
  Auxiliary_Losses_for_Learning_Generalisable_Diagnostic_Models_for_Suspension_Dampers.pdf`
- Código novo: `Python/LSTM_PhysicsAux_Pipeline.py`
- Log: `Python/logs/LSTM_PhysicsAux_Pipeline/LSTM_PhysicsAux_Pipeline_2026-09-01_18-50-02.log`
- Modelos/scalers: `Python/models/physics_aux/`
- Análises anteriores: `2026-04-08_analise_lstm.md`, `2026-04-08_analise_narx.md`
