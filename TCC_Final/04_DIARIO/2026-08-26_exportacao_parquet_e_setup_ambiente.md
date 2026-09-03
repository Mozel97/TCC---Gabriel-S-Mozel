# Diário — 2026-08-26 | Exportação Parquet, Setup do Ambiente e Redução de fs

## Contexto

Sessão de trabalho sobre `Python/DoE_Simulacoes.py` (o `.m` do MATLAB é a base histórica,
mas o desenvolvimento ativo já é em Python). Três frentes: desenhar um formato de
armazenamento compacto em Parquet para as simulações, deixar o ambiente Python local
funcional (sem numpy/pandas instalados), e reduzir a frequência de amostragem das
simulações.

---

## O que foi identificado

### Volume de dados do DoE é maior do que parece à primeira vista

O DoE roda **8 conjuntos de simulação**, não só 144:
- 3 seeds de treino (1, 15, 35) com offset de `sim_id` para concatenar sem colisão
- 5 seeds de teste independentes (10, 20, 30, 40, 50)
- Total: **1.152 simulações**, cada uma com 20 GL × séries temporais completas

Em `.npz`/`.mat` cru (aceleração + velocidade + posição dos 20 GL, a 1000 Hz), cada
simulação ocupa ~16,8 MB → **~2,4 GB só de séries brutas**. Isso não estava sendo
consolidado em nenhum formato colunar/analítico, só em arquivos por simulação.

### Ambiente Python local estava sem nenhuma dependência

`python3 --version` → 3.14.4, mas sem `numpy`, `pandas`, `scipy`, `pyarrow` e sem `pip`.
Motivo: o Python do sistema (Debian/Ubuntu) não tem `ensurepip` embutido, e não há
sudo sem senha disponível para `apt install python3.14-venv`/`python3-pip`. Isso bloqueava
tanto `python3 -m venv` (falha pedindo `apt install python3.14-venv`) quanto qualquer
`pip install` direto (erro `externally-managed-environment`, PEP 668).

### Risco de aliasing ao reduzir a frequência de amostragem

O modelo biodinâmico (13 GL, DOFs 9–20) tem sub-sistemas com frequência natural
isolada (`sqrt(k/m)`) bem alta — o DOF 19 (m=3,5 kg, k=1.800.000 N/m) estima ~114 Hz,
acima do limite de Nyquist de uma amostragem a 200 Hz (100 Hz). O integrador de Newmark
usado (α=0,25, β=0,5 — regra trapezoidal) é incondicionalmente estável, então não diverge,
mas a resposta desses modos de alta frequência fica numericamente distorcida/amortecida
com passo de tempo maior. Isso pode afetar a métrica `rms_cerebro` (DOF 20), que depende
desse acoplamento.

---

## O que foi feito

### 1. Clonagem do repositório
`git clone` de `Mozel97/TCC---Gabriel-S-Mozel` (via `git` puro — `gh` CLI não estava
instalado na máquina).

### 2. Desenho do formato de armazenamento Parquet

Decisões tomadas (com o usuário, via perguntas antes de alterar código):
- **Conteúdo**: as 20 acelerações (`at`) + perfil de pista (`Ub`) — não posição/velocidade
- **Formato**: long/tidy (uma linha por canal × tempo), em vez de wide
- **Estrutura**: particionamento Hive-style — `simulacoes/pista=X/vel_kmh=Y/deg_pct=Z/`
- **Compressão**: zstd, valores em `float32`

### 3. Implementação em `DoE_Simulacoes.py`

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

### 4. Setup do ambiente Python local

Como não há sudo nem `ensurepip` disponíveis:
```bash
python3 -m venv .venv --without-pip
curl -sS https://bootstrap.pypa.io/get-pip.py | .venv/bin/python3
.venv/bin/pip install numpy scipy pandas pyarrow
```
Todas as libs instalaram via wheel pré-compilado (`cp314`), sem precisar compilar nada.
Ambiente salvo em `Python/.venv` (git-ignorado) e dependências registradas em
`Python/requirements.txt`. Import do módulo validado (`.venv/bin/python3 -c "import DoE_Simulacoes"`).

### 5. Redução da frequência de amostragem: 1000 Hz → 200 Hz

`dt = 0.001` → `dt = 0.005` em `DoE_Simulacoes.py` (linha ~52). Como `fs` e `n_pts` são
derivados de `dt`, cada simulação passou de 30.000 para 6.000 pontos automaticamente.

---

## Pontos de atenção para os próximos dias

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
