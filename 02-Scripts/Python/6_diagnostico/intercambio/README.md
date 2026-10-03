# Formato de intercâmbio: troca de simulações com o MATLAB

Formato simétrico para trocar simulações nas duas direções, e o teste final
executado sobre simulações externas.

> **Atenção (14/09/2026).** Os quatro arquivos de `exemplos/` foram gerados em
> 03/09, **antes** das correções de `Kv` e `m13` no simulador. Os modelos atuais
> foram retreinados depois delas, e esses arquivos dão 15–20 p.p. de erro por
> descasamento de domínio; por isso foram para `99-Lixo/` na reorganização de
> 03/10/2026. Para um exemplo atual do formato, use `../exemplos/ex4_formato_tcc/`.
> O teste da cadeia completa é `02-Scripts/Python/4_avaliacao/Teste_Final.py`.

---

## O formato

Um arquivo CSV por simulação, 6 colunas:

```
a1,a8,vel_kmh,pista,deg_pct,fs
0.0,0.0,20.0,A,100.0,1000.0
-0.005686655923931028,-2.3381963032420572e-05,20.0,A,100.0,1000.0
...
```

| Coluna | Papel | Origem no MATLAB |
|---|---|---|
| `a1` | **entrada** — aceleração do chassi [m/s²] · **opcional**, ver abaixo | `at(1,:)` |
| `a8` | **entrada** — aceleração do assento [m/s²] | `at(8,:)` |
| `vel_kmh` | **entrada** — velocidade [km/h] | `velocidades_kmh(iv)` |
| `fs` | **entrada** — taxa de amostragem [Hz] | `fs = 1/dt` |
| `pista` | **gabarito** — classe ISO 8608 (A–D) | `pista` |
| `deg_pct` | **gabarito** — grau de saúde [%] | `deg_pct` |

> **`pista` e `deg_pct` não entram em nenhum modelo.** A classe da via é
> **predita** pelo Estágio 1 e essa predição é que alimenta o Estágio 2 —
> avaliação em cascata, como num uso real. Os dois campos existem apenas para
> calcular acurácia e montar as matrizes de confusão.

> **A coluna `a1` é opcional.** Sem ela o arquivo continua válido e roda na
> **configuração B (só assento)** — o cenário de quem tem apenas o celular no
> banco. Com ela, rodam as duas configurações. `a8` e `vel_kmh` são sempre
> obrigatórios.

Nome do arquivo, no padrão já usado pelo `DoE_Simulacoes.m`:

```
sim_017_pistaA_vel060_deg060.csv      com gabarito
sim_018_pistaC_vel080_degNA.csv       teste cego
```

Os metadados aparecem **duas vezes** — no nome e nas colunas — e o leitor
compara os dois. Divergência é erro, não aviso: pega arquivo renomeado ou
copiado por engano.

**Teste cego:** basta omitir `deg_pct` (ou preencher com vazio/NaN) e usar
`degNA` no nome. O pipeline roda normalmente e apenas não calcula o erro.

Tamanho: ≈1,8 MB por simulação de 30 s a 1 kHz.

---

## Para o professor: o que enviar

Do lado MATLAB, para cada simulação, basta gravar duas linhas da matriz `at`
que o código dele já calcula:

```matlab
a1 = at(1,:);           % chassi
a8 = at(8,:);           % assento
vel_kmh = velocidades_kmh(iv);      % ATENÇÃO: escalar, não o vetor
tab = table(a1(:), a8(:), ...
            repmat(vel_kmh, np, 1), repmat(pista, np, 1), ...
            repmat(deg_pct, np, 1), repmat(fs, np, 1), ...
            'VariableNames', {'a1','a8','vel_kmh','pista','deg_pct','fs'});
writetable(tab, sprintf('sim_%03d_pista%s_vel%03d_deg%03d.csv', ...
                        sim_id, pista, vel_kmh, deg_pct));
```

Uma armadilha registrada: no `.mat` do DoE, a variável `velocidades_kmh` é o
**vetor completo** `[20 40 60 80 100 120]`, não a velocidade da simulação — a
real é `velocidades_kmh(iv)`.

Há 4 arquivos de exemplo em `exemplos/`, cobrindo as 4 classes de via e os
extremos de degradação.

---

## Rodar o teste

```bash
cd Python

# converter .npz do projeto para o formato (gera exemplos ou envia dados a ele)
./.venv/bin/python exportar_csv_intercambio.py dados/resultados_fixedphase /tmp/saida --n 48
./.venv/bin/python exportar_csv_intercambio.py dados/resultados_10 /tmp/cego --n 20 --cego

# executar a cadeia completa sobre os arquivos recebidos
./.venv/bin/python Teste_Final.py /tmp/saida
```

Saída: `predicoes.csv`, `metricas.json` e um log completo com todas as matrizes
de confusão.

---

## Resultado do teste final

48 simulações da campanha de fase fixa (seed 700) — **nenhuma delas usada no
treino de qualquer modelo**. Nenhum modelo recebeu a classe da via nem a
degradação: só `a1`, `a8` e a velocidade.

### Estágio 1 — classe da via (predita)

```
 real ↓ \ pred →    A     B     C     D
       A           12     0     0     0
       B            0    12     0     0
       C            0     0    12     0
       D            0     0     0    12
```

**100,00 % de acurácia**, F1 macro = 1,0000, confiança média do voto
majoritário 99,5 %.

### Estágio 2 — degradação (usando a via predita acima)

| Modelo | Acurácia | Dentro de ±1 classe | F1 macro | Erro (p.p.) |
|---|---|---|---|---|
| **Ridge MFCC** (config. A) | **85,42 %** | **100,00 %** | **0,8337** | **2,43** |
| Só-assento (config. B) | 79,17 % | 100,00 % | 0,7675 | 3,44 |
| PINN MFCC | 52,08 % | 100,00 % | 0,5218 | 4,79 |
| Ridge estatístico | 20,83 % | 72,92 % | 0,1883 | 11,36 |
| LSTM PhysicsAux | 14,58 % | 58,33 % | 0,0929 | 14,59 |

Matriz do modelo final (Ridge MFCC):

```
 real ↓ \ pred →   50    60    70    80    90   100
       50           5     1     0     0     0     0
       60           0    12     0     0     0     0
       70           0     1     4     1     0     0
       80           0     0     0     6     0     0
       90           0     0     0     1    11     0
      100           0     0     0     0     3     3
```

Tridiagonal, sem nenhum erro além de uma classe. O erro de 2,43 p.p. em dados
totalmente inéditos é consistente com os 2,58 p.p. medidos no conjunto de teste
interno — **o modelo generaliza**.

A classe de 100 % é a mais fraca (3 de 6 previstas como 90 %): efeito de borda,
já que o estimador contínuo não pode passar de 100 % e só erra para baixo.

---

## Modelos que ficaram de fora, e por quê

Os pipelines **LSTM e NARX originais** não participam deste teste. Foram
treinados com 8 e 9 features que incluem `rms_acc_cerebro_win` — a aceleração
da cabeça (DOF 20), que **não é mensurável em campo** e não pode ser
reconstruída a partir de `a1` e `a8`.

É uma constatação incômoda e vale registrar no relatório: aqueles modelos, tais
como foram treinados, nunca seriam aplicáveis num veículo real, ainda que
apresentassem boa acurácia em simulação. Os cinco modelos avaliados aqui usam
exclusivamente sinais dos acelerômetros disponíveis — e a configuração B usa
apenas um deles.
