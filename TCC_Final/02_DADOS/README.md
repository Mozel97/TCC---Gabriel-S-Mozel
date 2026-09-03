# 02_DADOS — Dados brutos, processados e metadados

Dicionário completo de campos: `../00_DOCUMENTACAO/08_catalogo_de_dados.md`.

---

## Classificação das campanhas

| Campanha | Distinção metodológica | Sementes | Sims | Onde está |
|---|---|---|---|---|
| **A** — fase de via **variável** | Cada simulação recebe um perfil de via sorteado independentemente (`seed_group_size=1`, comportamento original) | 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60 | 1584 | `brutos/campanha_A_fase_variavel/` |
| **B** — fase de via **fixa por grupo** | As 6 simulações de cada par (via, velocidade) compartilham o mesmo perfil de via (`seed_group_size=6`) — delineamento pareado | 700 | 144 | `brutos/campanha_B_fase_fixa/` |
| **C** — **MFCC** | Fase fixa por grupo; grava apenas as features cepstrais, sem séries temporais | 1000 … 3900 (30 rodadas) | 4320 | `processados/features_mfcc/` |
| **D** — **MFCC 5 pp, quadro 5 s** | Grade de degradação de 5 em 5 pp (11 níveis) — estudo de resolução | 5000 … 7900 (30 rodadas) | 7920 | `…/campanha_D_mfcc_5pp/` |
| **E** — **quadro 10 s** | Mesmas simulações de D, MFCC com quadro de 10 s (0,1 Hz) — **melhor configuração** | idem D | idem D | `…/campanha_E_mfcc_5pp_quadro10s/` |
| **F** — **quadro 15 s** | Mesmas simulações de D, MFCC com quadro de 15 s (0,067 Hz) | idem D | idem D | `…/campanha_F_mfcc_5pp_quadro15s/` |

A distinção entre A e B é o ponto metodológico central do trabalho: em A o
efeito da degradação fica mascarado pelo ruído de sortear perfis de via
diferentes; em B ele aparece. Ver `../00_DOCUMENTACAO/03_metodologia_geracao_dados.md`,
Seção 3.3.

---

## Qual campanha usar para quê

| Objetivo | Campanha | Arquivos |
|---|---|---|
| Classificar a via (Estágio 1) | A | `processados/features_janela/campanhaA_*.csv` |
| Testar generalização em vias inéditas | A (sementes não usadas no treino) | idem |
| Estimar degradação — modelo final | **C** | `processados/features_mfcc/campanha_C_mfcc/*.csv` |
| Estudar a resolução do método (5 pp) | **D** | `processados/features_mfcc/campanha_D_mfcc_5pp/*.csv` |
| Estimar degradação — linha de base Ridge | B | `processados/features_janela/campanhaB_*.csv` |
| Extrair novas features de sinal bruto | A ou B | `brutos/*/seed_*/sim_*.npz` |

---

## Por que as campanhas C e D não têm dados brutos

Os MFCCs são extraídos **durante** a simulação e apenas as features agregadas são
gravadas. Armazenar as séries temporais das 30 rodadas exigiria ≈63 GB, sem
benefício para o pipeline, que consome somente os coeficientes cepstrais.

**Consequência:** reprocessar a campanha C com outra parametrização de features
(outra banda, outro número de coeficientes, deltas) exige **re-simular**
(≈35 min com 4 processos paralelos). O procedimento está em
`../00_DOCUMENTACAO/07_replicacao.md`, Seção 7.2.

Se for necessário experimentar features sobre sinal bruto **sem re-simular**, use
a campanha B, que tem os 144 `.npz` completos com o mesmo delineamento pareado.

---

## Espaço em disco

| Item | Tamanho |
|---|---|
| `brutos/campanha_A_fase_variavel/` | 23 GB |
| `brutos/campanha_B_fase_fixa/` | 2,1 GB |
| `processados/` + `metadados/` | ≈22 MB |
| **Total** | **≈25 GB** |

---

## Nota sobre *symlinks*

Estes dados foram **movidos** para cá; a pasta `Python/dados/` do projeto contém
*symlinks* apontando para os caminhos desta pasta, de modo que os scripts
originais continuam funcionando sem alteração e sem duplicar 25 GB.

Ao copiar para outra máquina, use `cp -rL` / `rsync -L` para resolver os
symlinks, ou copie apenas `TCC_Final/` (que contém os arquivos reais).
