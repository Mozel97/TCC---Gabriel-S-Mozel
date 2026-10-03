# 05. Como reproduzir

Condensa os antigos `07_replicacao.md`, `TCC_Final/TUTORIAL.md`, `TCC_Final/README.md` e o
README de `Python/herbert/`, já com a estrutura nova. Todos os comandos partem da **raiz do
repositório**.

## 5.1 Ambiente

```bash
python3 -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements.txt        # numpy, scipy, pandas, scikit-learn, joblib, matplotlib, torch (CPU)
```

Se `python3 -m venv` reclamar de `ensurepip` (Ubuntu sem o pacote `python3.X-venv`):

```bash
python3 -m venv --without-pip .venv
curl -sS https://bootstrap.pypa.io/get-pip.py | .venv/bin/python
.venv/bin/python -m pip install -r requirements.txt
```

Versões testadas: Python 3.14.4, numpy 2.5.2, pandas 3.0.5, scipy 1.18.1, scikit-learn
1.9.0, torch 2.14.0 (CPU), em Linux. Os modelos `.pkl` foram gravados com o scikit-learn
1.9.0. Outra versão pode carregá-los com aviso de incompatibilidade.

## 5.2 Caminhos

Os scripts não têm caminhos próprios: todos importam `02-Scripts/Python/caminhos.py`, que
define `DADOS`, `MODELOS`, `METRICAS`, `LOGS`, `FIGURAS`, `FIG_LATEX` e põe as pastas de etapa
no `sys.path`. Os scripts podem ser chamados de qualquer pasta.

Para reexecutar sem sobrescrever os resultados versionados, desvie as saídas:

```bash
export TCC_MODELOS=/tmp/m TCC_METRICAS=/tmp/x TCC_LOGS=/tmp/l TCC_FIGURAS=/tmp/f TCC_FIG_LATEX=/tmp/fl
```

Atenção: alguns scripts leem métricas de referência em `METRICAS` (por exemplo,
`Vies_por_Nivel.py` confere o erro contra `so_assento_mfcc_vcont.json`). Ao desviar
`TCC_METRICAS`, copie antes os arquivos de `03-QA/metricas` para a pasta temporária.

## 5.3 Reprodução rápida (sem simular)

```bash
bash 02-Scripts/Shell/reproduzir.sh
```

O script, em uns 5 minutos:

1. confere o simulador contra `Carro_biod.m`;
2. retreina o sistema final e a referência;
3. refaz linhas de base, teste fora da grade, viés por nível e validação 2 (esta usa os `.npz`
   da campanha B, se existirem);
4. regera as figuras do LaTeX;
5. compila o TCC, se houver `latexmk`;
6. mostra o `git status` das pastas de resultado. **Vazio significa que tudo foi reproduzido
   igual.**

## 5.4 Script por script

| O quê | Comando (a partir da raiz) | Saída |
|---|---|---|
| sistema final (só assento) | `python 02-Scripts/Python/3_modelos/Pipeline_SoAssento.py mfcc_vcont` | `modelos_treinados/so_assento_mfcc_vcont/` |
| referência (dois sensores) | `python 02-Scripts/Python/3_modelos/Regressao_Degradacao_Pipeline.py mfcc_vcont` | `modelos_treinados/regressao_mfcc_vcont/` |
| PINN (cerca de 8 min) | `python 02-Scripts/Python/3_modelos/PINN_Degradacao_Pipeline.py mfcc` | `modelos_treinados/pinn_degradacao_mfcc/` |
| comparação de 5 formulações | `python 02-Scripts/Python/3_modelos/Comparacao_Modelos.py` | `03-QA/metricas/comparacao_modelos.csv`, figuras |
| idem, só assento | `python 02-Scripts/Python/3_modelos/comparacao_so_assento.py` | `03-QA/metricas/comparacao_so_assento_*.csv` |
| modelo genérico | `python 02-Scripts/Python/3_modelos/treinar_generico.py` | `modelos_treinados/modelo_generico/` |
| NARX, LSTM (abril) | `python 02-Scripts/Python/3_modelos/NARX_Pipeline.py` (e `LSTM_Pipeline.py`) | ver a nota abaixo |
| linhas de base | `python 02-Scripts/Python/4_avaliacao/linhas_de_base.py` | `linhas_de_base.json`, `fig24` |
| fora da grade | `python 02-Scripts/Python/4_avaliacao/Teste_ForaDaGrade_vcont.py` | `teste_fora_da_grade_vcont.csv` |
| campanha fatorial (simula as 484 condições) | `python 02-Scripts/Python/4_avaliacao/Erro_por_Condicao.py` | `erro_por_condicao*.csv` |
| robustez, confundidores | `Robustez_Aquisicao.py`, `Sabatina_Confundidores.py` (em `4_avaliacao/`) | `robustez_aquisicao.csv`, `sabatina_*.csv` |
| modal, passo, viés | `Analise_Modal.py`, `Sensibilidade_Passo.py`, `Vies_por_Nivel.py` | `analise_modal.csv`, `sensibilidade_passo.csv`, `vies_por_nivel_vcont.csv` |
| validação 2 | `python 02-Scripts/Python/4_avaliacao/Validacao2_Reexecucao.py` | `validacao2_reexecucao_*` |
| figuras do LaTeX | `python 02-Scripts/Python/5_figuras/Figuras_LaTeX.py` | `01-Documentacao/LaTeX/0-figuras/` |
| figuras do relatório longo | `Figuras_Espectro_MFCC.py`, `Figuras_Esquemas.py`, `figuras_fundamentacao.py` etc. (em `5_figuras/`) | `03-QA/figuras/` |

**NARX e LSTM.** Os modelos de abril foram treinados nas sementes 1, 15 e 35 de fase variável,
com o simulador **anterior** à correção. Para retreinar:

- **Semente 1:** não faz parte da campanha A atual. Gere-a antes com
  `DoE_Simulacoes.run_doe(str(C.DADOS / "resultados"), seed_base=1)`.
- **Reprodução exata dos números de abril:** use
  `versoes_antigas/DoE_Simulacoes_antes_da_correcao_2026-09-10.py`.

## 5.5 Regerar os dados

```bash
bash 02-Scripts/Shell/regerar_tudo.sh            # tudo: ~2,5 h + ~40 min, ~25 GB em .npz
bash 02-Scripts/Shell/regerar_tudo.sh C VC       # só as campanhas C e as contínuas
```

Etapas: `C`, `DEF`, `G`, `B`, `A` (por `1_simulacao/regerar_tudo.py`) e `VC` (C e G com
velocidades contínuas, por `gerar_campanha_vcont.py`). Uma rodada isolada:

```bash
OMP_NUM_THREADS=1 python 02-Scripts/Python/2_atributos/gerar_dataset_mfcc.py 1000 0      # campanha C, semente 1000
OMP_NUM_THREADS=1 python 02-Scripts/Python/2_atributos/gerar_dataset_mfcc.py 5000 100 5  # grade de 5 p.p.
python 02-Scripts/Python/1_simulacao/gerar_campanha_vcont.py 30 4                        # C contínua
python 02-Scripts/Python/1_simulacao/gerar_campanha_vcont.py --offgrid                   # G contínua
python 02-Scripts/Python/1_simulacao/gerar_campanha_generica.py                          # modelo genérico
```

Dados do orientador (`dados/orientador/`, fora do git): o projeto MATLAB que os gera está em
`02-Scripts/MATLAB/projeto_orientador/` (`main_generate_dataset.m`). A conversão para o
formato de intercâmbio é `dados_orientador/converter_herbert.py`.

## 5.6 Validação feita na reorganização (03/10/2026)

Executada com um `.venv` novo, criado do `requirements.txt`, na estrutura nova:

| Verificação | Resultado |
|---|---|
| `conferir_base.py` | simulador idêntico à base (só difere o passo fixo, que é deliberado) |
| simulação da semente 1000 (144 simulações, 4 min) | CSV **idêntico bit a bit** ao versionado |
| retreino do sistema final | 52 métricas iguais; os 5 pickles idênticos byte a byte |
| retreino da referência | 3 pickles idênticos |
| linhas de base, fora da grade, viés por nível | arquivos idênticos |
| validação 2 a partir dos `.npz` movidos | 6,53 / 4,75 / 3,42 p.p., predições idênticas |
| figuras do LaTeX | as 7 idênticas byte a byte |
| pacote da banca (`verificar.py`) | numpy = scikit-learn; métricas conferem |
| exemplos (`rodar_exemplos.sh`) | saídas iguais (só muda o caminho impresso) |
| TCC em LaTeX | compila: 26 páginas, corpo em 15, sem avisos de margem |

## 5.7 Erros conhecidos

- **Paralelismo:** sem `OMP_NUM_THREADS=1`, as campanhas paralelas ficam mais lentas.
- **Erro impresso no resumo:** a linha de resumo de alguns pipelines mostra o erro
  discretizado. O contínuo está em `resultados.json` (`mae_continuo`).
- **Duração do registro:** o sistema final foi treinado com registros de 30 s. Com 20 s, a
  20 km/h, erra cerca de 33 p.p. só pela duração.
- **Exemplos antigos de intercâmbio:** os anteriores à correção do simulador estão em
  `99-Lixo/` e dão 15 a 20 p.p. de erro com os modelos atuais. Use os de
  `6_diagnostico/exemplos/`.
