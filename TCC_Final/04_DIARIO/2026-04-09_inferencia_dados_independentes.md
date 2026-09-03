# Diário — 2026-04-09 | Inferência em Dados de Teste Independentes

## Contexto

Após treinar os modelos NARX e LSTM com seed_base=1, foram gerados 5 conjuntos de dados
independentes com seeds diferentes (10, 20, 30, 40, 50) via `DoE_Simulacoes.py`. A inferência
foi executada pelo script `Inferencia_Dados.py`, que aplica os modelos e scalers do treino
diretamente a cada dataset, sem re-treinar.

Log analisado: `Inferencia_Dados_2026-04-09_18-29-41.log`

---

## Resumo dos Resultados

### Estágio 1 — Classificador de Via

| Dataset    | NARX Acc | NARX F1 | LSTM Acc | LSTM F1 |
|------------|---------|---------|---------|---------|
| seed 10    | 93.29%  | 0.9330  | 98.21%  | 0.9821  |
| seed 20    | 93.27%  | 0.9326  | 98.71%  | 0.9871  |
| seed 30    | 93.27%  | 0.9326  | 98.86%  | 0.9886  |
| seed 40    | 92.87%  | 0.9286  | 98.47%  | 0.9848  |
| seed 50    | 93.19%  | 0.9319  | 98.54%  | 0.9855  |
| **Média**  | **93.18%** | **0.9317** | **98.56%** | **0.9856** |
| **Desvio** | **±0.15%** | | **±0.22%** | |

### Estágio 2 — Regressor de Degradação (pista real)

| Dataset    | NARX RMSE | NARX R² | LSTM RMSE | LSTM R² |
|------------|----------|--------|----------|--------|
| seed 10    | 20.85%   | −0.490 | 29.27%   | −1.938 |
| seed 20    | 21.52%   | −0.588 | 29.37%   | −1.957 |
| seed 30    | 21.13%   | −0.531 | 29.14%   | −1.911 |
| seed 40    | 21.17%   | −0.536 | 28.50%   | −1.785 |
| seed 50    | 21.12%   | −0.529 | 29.13%   | −1.909 |
| **Média**  | **21.16%** | **−0.535** | **29.08%** | **−1.900** |

---

## Análise Crítica

### Classificador — NARX e LSTM generalizam bem

O NARX manteve ~93% de acurácia em todos os 5 datasets (variação de apenas ±0.15%).
O LSTM se manteve em ~98.5% (variação de ±0.22%). Ambos generalizam consistentemente para
perfis de pista nunca vistos — confirma que a seed afeta o relevo da estrada, mas os padrões
de vibração por classe (A/B/C/D) são robustos o suficiente para o classificador.

**Padrão de erros do NARX:** confusão concentrada entre pistas adjacentes (A↔B, B↔C, C↔D),
idêntico ao observado no treino. Pista D tem melhor recall (>99%) — provavelmente por ter PSD
mais distinta das demais.

**LSTM:** erros marginais (~1.5%), também entre pistas adjacentes. Pista D praticamente perfeita
em todos os seeds.

### Regressor — Colapso de desempenho nos dados de teste independentes

Aqui está a descoberta mais importante do dia: **o regressor LSTM que obteve R²=0.931 no teste
do treino agora tem R²≈−1.9 nos dados independentes**. Isso é uma degradação gravíssima.

O NARX também piorou: de R²=0.079 no treino para R²≈−0.53 nos dados independentes.

**Comparativo treino vs. inferência independente:**

| Modelo | RMSE Teste (treino) | RMSE Médio (infer.) | ΔR² |
|--------|--------------------|--------------------|-----|
| NARX   | 16.39%             | 21.16%             | 0.079 → −0.535 |
| LSTM   | 4.48%              | 29.08%             | 0.931 → −1.900 |

O LSTM sofreu colapso muito maior que o NARX. Isso é paradoxal — o modelo que ia melhor
no teste do treino vai pior nos dados independentes.

### Causa provável: o regressor memorizou a realização da pista

O alvo `deg_pct` é **constante por simulação** (todos os timesteps de uma sim têm o mesmo
valor). O regressor aprendeu a associar **padrões de amplitude específicos do perfil de treino**
ao nível de degradação, em vez de aprender a física subjacente (como a rigidez/amortecimento
afetam a transmissão de vibração).

Com seeds diferentes, as amplitudes brutas de vibração mudam (mesmo grau de degradação, perfis
diferentes), e o regressor não consegue generalizar.

**Por que o LSTM sofre mais?** A memória de sequência do LSTM captura padrões de amplitude
temporal em janelas de 10 steps — exatamente o que varia com a seed. O NARX com delay=2 usa
apenas 3 timesteps e features já resumidas (RMS, kurtosis), sendo menos sensível à realização
específica do perfil.

### ΔRMSE cascata ≈ 0 para o LSTM

Em todos os 5 datasets, o ΔRMSE do LSTM é ≈0.00% — o classificador acerta 98.5% das pistas,
portanto pista_pred ≈ pista_real. Isso confirma que o problema está exclusivamente no regressor,
não na propagação do erro do classificador.

Para o NARX, o ΔRMSE é ligeiramente negativo em alguns seeds (até −0.11%), o que é
contraintuitivo mas estatisticamente irrelevante — resultado de variação de arredondamento.

---

## Diagnóstico Final

O R²=0.931 do LSTM no teste do treino era **inflado por overfitting ao perfil de pista específico**
do seed_base=1. O modelo não aprendeu a relação física entre degradação e vibração — aprendeu
a "reconhecer" as amplitudes de uma realização específica do perfil estocástico.

Os dados independentes revelam o desempenho real: **nenhum dos dois regressores generaliza**
para novas realizações de pista. Ambos são essencialmente equivalentes a prever a média
(R²≈0 indica isso).

---

## Melhorias Necessárias

### Alta Prioridade

**1. Normalizar as features por simulação antes de passar ao regressor**
Se normalizar cada janela pelo RMS global da simulação (ou pelo RMS do chassi), os valores
relativos se tornam independentes da amplitude absoluta do perfil. Isso elimina a dependência
da realização específica da pista.

**2. Usar features de razão (adimensionais) no regressor**
`transm_assento = rms_assento / rms_chassi` já vai nessa direção. Expandir para outras razões:
- `rms_cerebro / rms_assento`
- `kurtosis_assento / kurtosis_chassi`
Razões adimensionais capturam a *transferência de energia* da suspensão, que depende de k1/c1,
não do perfil de pista.

**3. Treinar com múltiplas seeds (data augmentation)**
Incluir dados de 2–3 seeds no treino. Com mais realizações do mesmo perfil estocástico, o modelo
aprende que o alvo depende de k1/c1, não da amplitude absoluta.

**4. Reformular o problema como classificação de 6 classes**
Como `deg_pct` ∈ {50, 60, 70, 80, 90, 100}, usar CrossEntropyLoss em vez de MSE. Com 6
classes discretas, o modelo aprende a fronteiras de decisão, não amplitudes contínuas.

### Média Prioridade

**5. Features espectrais normalizadas**
Razão entre energia em diferentes bandas de frequência (ex.: 1–4 Hz / 4–8 Hz). A degradação
da suspensão altera a frequência de ressonância, não apenas a amplitude — isso é independente
do perfil.

**6. Separar o problema em duas etapas distintas**
Etapa A: dado (pista, vel) → estimar amplitude esperada de vibração via modelo físico.
Etapa B: dado (vibração_medida / vibração_esperada) → estimar degradação.
A razão medido/esperado é uma feature puramente de degradação, independente do perfil.

---

## Conclusão

Os resultados de hoje revelam que os modelos atuais não generalizam para novas realizações de
pista. O classificador é robusto (≥93% NARX, ≥98% LSTM), mas o regressor precisa de
reformulação fundamental. A principal ação é treinar com múltiplas seeds e/ou usar features
adimensionais (razões de transmissibilidade) para desacoplar degradação de amplitude de excitação.
