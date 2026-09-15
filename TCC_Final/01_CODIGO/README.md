# 01_CODIGO — Código-fonte

Instruções de execução: `../00_DOCUMENTACAO/07_replicacao.md`.

> **10/09/2026 — duas correções em `simulacao/DoE_Simulacoes.py`**, conferidas
> contra a base validada `Carro_biod.m`:
> **linha 141** — `Kv` passou a usar `k3*w`/`k4*w` (usava `c3*w`/`c4*w`, o que
> tornava a matriz de rigidez não simétrica); **linha 113** — `m13 = 32.697`
> (era 62,697), fechando os ~90 kg do modelo biodinâmico.
> A aceleração do assento muda ~15 % em RMS: **dados gerados antes disso não
> são compatíveis com os modelos atuais.** Backups em `.bak-antes-correcao`.
> A linha 172 (`Cv`) segue com `c3`/`c4`, que ali é o correto.

---

## `simulacao/`

| Arquivo | Descrição |
|---|---|
| `DoE_Simulacoes.py` | Plano de experimentos e integrador de Newmark-β. Função principal: `run_doe(output_dir, seed_base, max_sims=None, sim_id_offset=0, seed_group_size=1)` |
| `perfilestrada.py` | Síntese do perfil de via ISO 8608 por soma de senoides de fase aleatória |
| `DoE_Simulacoes.m` | **Referência MATLAB original** — mantida para rastreabilidade da conversão |
| `perfilestrada.m` | Idem |

> **Parâmetro `seed_group_size`.** Use `6` para qualquer experimento de
> degradação: faz as 6 simulações de cada par (via, velocidade) compartilharem o
> perfil de via, isolando o efeito da degradação. O padrão `1` preserva o
> comportamento original e a compatibilidade com campanhas já geradas.

## `features/`

| Arquivo | Descrição |
|---|---|
| `gerar_dataset_mfcc.py` | Simula e extrai MFCCs (10 coeficientes, chassi e assento) sem gravar `.npz`. Uso: `python gerar_dataset_mfcc.py <seed_base> <seed_idx>` |

## `modelos/`

| Arquivo | Tarefa | Estado |
|---|---|---|
| `Regressao_Degradacao_Pipeline.py` | Degradação por Ridge sobre MFCC, alvo contínuo | Configuração de referência — erro **2,25 p.p.** |
| `PINN_Degradacao_Pipeline.py` | Degradação, classificação ordinal, MFCC + PINN | Comparação — F1 = 0,650 |
| `LSTM_Pipeline.py` | Duas etapas: via (LSTM) + degradação (regressão) | ⚠ usa `rms_acc_cerebro_win` — sensor inexistente em campo |
| `Degradacao_Classificador_Pipeline.py` | Degradação por Ridge sobre estatísticas agregadas | Linha de base — F1 = 0,209 |
| `Pipeline_SoAssento.py` | **Sistema final** — Estágio 1 (22 feat.) + Estágio 2 (26 feat.), sem o chassi | **Modelo final** — erro **3,21 p.p.** |
| `LSTM_PhysicsAux_Pipeline.py` | Perdas auxiliares de Ott et al. (2025) sobre features estatísticas | Experimento — mostra que a limitação era a representação |
| `NARX_Pipeline.py` | Linha de base NARX (equivalente à referência MATLAB) | ⚠ mesma limitação do LSTM original |

**Ordem de leitura sugerida** para entender a evolução do trabalho:
`NARX_Pipeline.py` → `LSTM_Pipeline.py` → `LSTM_PhysicsAux_Pipeline.py` →
`Degradacao_Classificador_Pipeline.py` → `PINN_Degradacao_Pipeline.py` →
`Regressao_Degradacao_Pipeline.py`.
Cada arquivo tem, no cabeçalho, a justificativa das decisões e o que a versão
anterior não resolvia.

## `analise/`

| Arquivo | Descrição |
|---|---|
| `Comparacao_Modelos.py` | Reavalia todos os modelos sobre as mesmas features e gera as 10 figuras de `03_RESULTADOS/figuras/` |
| `Teste_ForaDaGrade.py` | **Teste em graus fora da grade** (55…95 %) — regressão × classificação, figuras 11 e 12 |
| `Figuras_Espectro_MFCC.py` | **Espectro e MFCC** — por que o tempo é cego e o espectro não, figuras 13 e 14 |
| `Inferencia_Dados.py` | Aplica os modelos originais a campanhas independentes |

## `interop/` — troca com o MATLAB

| Arquivo | Descrição |
|---|---|
| `interop_csv.py` | Formato CSV de intercâmbio: `salvar_csv`, `carregar_csv`, `montar_nome`, `parse_nome`. Confere metadados do nome contra os das colunas |
| `exportar_csv_intercambio.py` | Converte `.npz` do projeto para o formato (com `--cego` para teste sem gabarito) |
| `Teste_Final.py` | **Cadeia completa** sobre simulações externas: features de janela → Estágio 1 → MFCC → Estágio 2 (4 modelos) → matrizes de confusão |

Especificação do formato e resultados: `../05_INTERCAMBIO/README.md`.

---

## Convenções comuns a todos os pipelines

- **Log** em `logs/<script>/<script>_<data-hora>.log`, com exceções não capturadas
  registradas por `sys.excepthook`.
- **Checkpoint atômico**: grava em arquivo temporário e renomeia, evitando
  corrupção por escrita concorrente.
- **Normalizadores ajustados apenas no treino**, evitando vazamento.
- **Divisão sem vazamento**: no nível de simulação ou de campanha, nunca de janela.
- **Seleção de modelo** por métrica de **validação** — nunca de teste.
- **Semente fixa** (42) para reprodutibilidade; repetições usam 43 e 44.

## Caminhos de dados

Os scripts referenciam `dados/...` relativo à pasta `Python/` do projeto, onde
existem *symlinks* para `TCC_Final/02_DADOS/`. Para executar a partir desta
pasta, ajuste as constantes `DATA_CSV` / `DATA_DIR` no início de cada script, ou
copie-os de volta para `Python/`.


---

## Acrescentado em 14/09/2026

> Os scripts de `modelos/` e `interop/` procuram `dados/` e `models/` **ao lado de
> si** — organização que existe em `Python/`, não aqui. Rode-os a partir de
> `Python/`. Os scripts abaixo, ao contrário, resolvem os caminhos a partir de
> `TCC_Final/` e rodam de qualquer diretório.

| arquivo | o que faz |
|---|---|
| `features/mfcc_generico.py` | MFCC sobre a densidade espectral de potência, invariante à taxa de amostragem |
| `analise/linhas_de_base.py` | linhas de base, permutação e validação cruzada por semente |
| `analise/Figura_Graus_Liberdade.py` | os 20 GL e os modos deslocados pela degradação |
| `analise/Figura_FFT_Degradacao.py` | FFT do assento por grau, para qualquer via e velocidade |
| `analise/Robustez_Aquisicao.py` | erro sob taxa de 200–1000 Hz e ruído de 0–300 µg/√Hz |
| `analise/Erro_por_Condicao.py` | campanha fatorial de 484 simulações, oito métodos (usa `Python/Teste_Final.py`) |
| `analise/Figuras_Erro_por_Condicao.py` | as três figuras de erro por velocidade, grau e via |
| `analise/Figura_Fluxograma_Campo.py` | fluxograma do treinamento à operação em campo |
| `analise/Figuras_Espectro_MFCC.py` | *corrigido*: lê os picos dos dados em vez de posições fixas |

O diagnóstico de registros novos fica em `../06_EXEMPLOS/diagnosticar.py`.
