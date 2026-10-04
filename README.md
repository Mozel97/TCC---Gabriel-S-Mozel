# Detecção de degradação da suspensão veicular por vibração e aprendizado de máquina

Trabalho de Conclusão de Curso de **Gabriel Silva Mozel**, Engenharia Mecânica, UFRGS (2026).

O trabalho estima o grau de degradação da suspensão dianteira esquerda de um veículo em
movimento a partir de **um único acelerômetro no assento**, sem conhecer a classe de
rugosidade da via. Os dados vêm de um modelo de 20 graus de liberdade (veículo completo
acoplado a um modelo biodinâmico do ocupante; Fedatto, 2019), excitado por perfis de via da
ISO 8608. O sinal é descrito por coeficientes cepstrais em escala mel adaptados à banda de 0,5
a 50 Hz e processado em cascata:

```
aceleração do assento ─┐
velocidade v ──────────┼─▶ 20 MFCC + v + v² ─▶ Estágio 1: regressão logística ─▶ classe de via (A a D)
                       │                                                            │ predita
                       └─▶ os mesmos 22 + classe (26) ─▶ Estágio 2: Ridge ─▶ saúde de 50 a 100 % (contínua)
```

## Resultados principais

Teste de 864 simulações com perfis e velocidades ausentes do treino (simulação numérica):

| | Só assento (sistema final) | Assento e chassi (referência) |
|---|---|---|
| Erro absoluto médio da saúde | **3,19 p.p.** | 2,26 p.p. |
| Coeficiente de determinação | 0,949 | 0,973 |
| Acerto da classe de via | 100 % (99,91 ± 0,15 % em validação cruzada) | classe informada |
| Estimativas a mais de uma faixa de 10 p.p. | nenhuma | nenhuma |

Outros resultados:

- **Saúde fora da grade de treino:** 3,00 p.p.
- **Cadeia completa a partir do sinal bruto:** 6,53 p.p., ou 2,70 sem duas condições a 20 km/h
  em que a via foi mal identificada.
- **Limites:**
  - não detecta amortecedor gasto isoladamente;
  - depende do nível, do ruído e da fixação do sensor;
  - só foi avaliado em simulação.

Detalhes em `01-Documentacao/Markdown/metodo/04_resultados.md`.

## Estrutura

```
.
├── README.md                    este arquivo
├── requirements.txt             ambiente Python com as versões exatas usadas
├── .gitignore
├── .ua                          atalho para 03-QA/understand-anything/grafo (o plugin procura o grafo aqui)
│
├── 01-Documentacao/
│   ├── LaTeX/                   o TCC (template oficial UFRGS, XeLaTeX, 15 páginas de corpo)
│   ├── Markdown/
│   │   ├── metodo/              6 documentos técnicos: modelo, dados, modelos, resultados, reprodução, referências
│   │   ├── diario/              diário completo em 6 fases e a linha do tempo
│   │   ├── historico_de_versoes.md
│   │   └── mapa_antigo_novo.md  onde foi parar cada arquivo da estrutura antiga
│   ├── Versoes-anteriores/      relatório de 85 páginas, versão de 20 páginas, LaTeX v1, modelos oficiais
│   └── Referencias/             lista dos artigos (os PDFs ficam só na cópia local)
│
├── 02-Scripts/
│   ├── Python/
│   │   ├── caminhos.py          ÚNICO lugar com caminhos; todo script o importa
│   │   ├── 1_simulacao/         modelo de 20 GL, perfil ISO 8608, campanhas, regeração
│   │   ├── 2_atributos/         MFCC (campanhas C a G) e MFCC genérico
│   │   ├── 3_modelos/           NARX, LSTM, PINN, Ridge, Random Forest, sistema final, genérico
│   │   ├── 4_avaliacao/         linhas de base, fora da grade, validação 2, robustez, modal, passo, viés
│   │   ├── 5_figuras/           figuras do relatório e do LaTeX
│   │   ├── 6_diagnostico/       pacote da banca, exemplos, formato de intercâmbio
│   │   ├── 7_documento/         ferramentas do relatório longo (prévia HTML, PDF, DOCX)
│   │   ├── dados_orientador/    conversão e análise dos datasets do orientador
│   │   ├── versoes_antigas/     simulador antes da correção, Databricks, utilitários antigos
│   │   ├── modelos_treinados/   todos os modelos (~4 MB)
│   │   └── dados/               atributos processados (CSV, no git) e sinais brutos (.npz, fora do git)
│   ├── MATLAB/
│   │   ├── simulacao/           DoE e perfil de via em MATLAB
│   │   ├── base_Fedatto/        Carro_biod.m (base validada) e auxiliares
│   │   └── projeto_orientador/  projeto MATLAB do orientador (sem o dataset)
│   └── Shell/                   reproduzir.sh, compilar_tcc.sh, regerar_tudo.sh, rodar_exemplos.sh
│
├── 03-QA/
│   ├── verificacao/             conferir_base.py: simulador Python contra a base MATLAB
│   ├── revisoes/                prompts e relatórios de revisão do texto
│   ├── apresentacao/            slides da defesa (.pptx editável), em revisão
│   ├── understand-anything/     plugin e grafo interativo do código, em revisão
│   ├── metricas/                todo número do texto tem aqui o seu arquivo
│   ├── logs/                    logs de execução
│   └── figuras/                 figuras geradas
│
└── 99-Lixo/                     (fora do git) o que saiu na reorganização; ver 99-Lixo/LEIA-ME.md
```

## Instalação

Requisitos: Python 3.14 (testado com 3.14.4) em Linux. Para compilar o TCC: TeX Live 2024 ou
mais recente com XeLaTeX e a fonte Times New Roman, ou o Overleaf.

```bash
git clone https://github.com/Mozel97/TCC---Gabriel-S-Mozel.git
cd TCC---Gabriel-S-Mozel
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt      # instala o torch em versão CPU (~200 MB)
```

Se `python3 -m venv` falhar por falta do `ensurepip` (Ubuntu sem o pacote `python3.X-venv`):

```bash
python3 -m venv --without-pip .venv
curl -sS https://bootstrap.pypa.io/get-pip.py | .venv/bin/python
.venv/bin/python -m pip install -r requirements.txt
```

## Uso rápido

**Conferir que tudo se reproduz** (uns 5 minutos, sem simular):

```bash
bash 02-Scripts/Shell/reproduzir.sh
```

Esse comando:

1. confere o simulador contra a base MATLAB;
2. retreina o sistema final e a referência;
3. refaz as avaliações do texto;
4. regera as figuras do LaTeX;
5. compila o TCC.

No fim mostra se algum resultado versionado mudou. O esperado é nenhum.

**Diagnosticar um sinal** com o pacote autocontido entregue à banca (só numpy, pandas e scipy):

```bash
cd 02-Scripts/Python/6_diagnostico/pacote_banca
python diagnosticar.py          # o caminho do CSV é definido no início do arquivo
python verificar.py             # confere o pacote contra os modelos e as métricas do texto
```

Para pastas inteiras e vários formatos de arquivo (celular, intercâmbio, MATLAB):

```bash
python 02-Scripts/Python/6_diagnostico/exemplos/diagnosticar.py <arquivo.csv ou pasta>
bash 02-Scripts/Shell/rodar_exemplos.sh          # os seis exemplos com as saídas esperadas
```

**Compilar o TCC:**

```bash
bash 02-Scripts/Shell/compilar_tcc.sh            # compila e confere: corpo <= 15 p., pós-texto <= 5 p., avisos
bash 02-Scripts/Shell/compilar_tcc.sh --final    # do zero, e copia para 01-Documentacao/LaTeX/TCC_Gabriel_Mozel.pdf
cd 01-Documentacao/LaTeX && latexmk -r _latexmkrc main.tex   # só compilar; PDF em build/main.pdf
```

Atalhos do VS Code, navegação entre código e PDF (SyncTeX), Overleaf e erros comuns estão em
`01-Documentacao/LaTeX/LEIA-ME_COMPILACAO.md`.

No Overleaf, envie a pasta `01-Documentacao/LaTeX/` e escolha o compilador XeLaTeX
(`LEIA-ME_COMPILACAO.md`). O VS Code com LaTeX Workshop compila ao salvar (`.vscode/`).

## Reprodução completa

Todos os scripts encontram dados, modelos e saídas por `02-Scripts/Python/caminhos.py` e podem
ser chamados de qualquer pasta. As saídas podem ser desviadas sem tocar nos resultados
versionados (`TCC_MODELOS`, `TCC_METRICAS`, `TCC_LOGS`, `TCC_FIGURAS`, `TCC_FIG_LATEX`).

| Etapa | Comando |
|---|---|
| sistema final | `python 02-Scripts/Python/3_modelos/Pipeline_SoAssento.py mfcc_vcont` |
| referência | `python 02-Scripts/Python/3_modelos/Regressao_Degradacao_Pipeline.py mfcc_vcont` |
| comparação de formulações | `python 02-Scripts/Python/3_modelos/Comparacao_Modelos.py` |
| PINN | `python 02-Scripts/Python/3_modelos/PINN_Degradacao_Pipeline.py mfcc` |
| avaliações | scripts de `02-Scripts/Python/4_avaliacao/` |
| figuras do LaTeX | `python 02-Scripts/Python/5_figuras/Figuras_LaTeX.py` |
| regerar todos os dados (~3 h, ~25 GB) | `bash 02-Scripts/Shell/regerar_tudo.sh` |
| uma rodada de simulação | `OMP_NUM_THREADS=1 python 02-Scripts/Python/2_atributos/gerar_dataset_mfcc.py 1000 0` |

O passo a passo de cada modelo, as campanhas e os erros conhecidos estão em
`01-Documentacao/Markdown/metodo/05_reproducao.md`.

## Dados

| O quê | Tamanho | Onde | No git? | Como recriar |
|---|---|---|---|---|
| atributos MFCC e de janela (todas as campanhas) | ~60 MB | `02-Scripts/Python/dados/` | sim | `regerar_tudo.sh` |
| sinais brutos das campanhas A e B (`.npz`) | ~25 GB | `dados/resultados_*/` | não | `regerar_tudo.sh A B` |
| datasets do orientador | ~550 MB | `dados/orientador/` | não (terceiros) | `02-Scripts/MATLAB/projeto_orientador/` |
| modelos treinados | ~4 MB | `02-Scripts/Python/modelos_treinados/` | sim | scripts de `3_modelos/` |
| artigos em PDF | ~155 MB | `01-Documentacao/Referencias/artigos/` | não (direito autoral) | lista em `Referencias/README.md` |

A correspondência entre campanhas e pastas está em
`01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md`.

## Verificação

Na reorganização de 03/10/2026, tudo foi reexecutado num ambiente novo, criado só a partir
deste `requirements.txt`:

- **Simulação:** uma rodada completa (144 simulações) saiu idêntica bit a bit ao arquivo
  versionado.
- **Retreino:** o retreino do sistema final reproduziu as 52 métricas e os modelos byte a byte.
- **Avaliações, validação 2 e figuras do LaTeX:** saíram idênticas.
- **TCC:** compila.

Tabela completa em `05_reproducao.md`, Seção 5.6.

## Documentação

- `01-Documentacao/Markdown/metodo/`: 6 documentos.
  1. modelo físico e simulação;
  2. dados e campanhas;
  3. atributos e modelos;
  4. resultados, com o histórico dos números;
  5. reprodução;
  6. contexto e referências.
- `01-Documentacao/Markdown/diario/`: o diário de desenvolvimento, de abril a outubro de 2026,
  na íntegra, agrupado em fases, com uma linha do tempo de uma página.
- `01-Documentacao/Markdown/historico_de_versoes.md`: versões do texto, do código e de cada
  modelo treinado, com datas e estado.
- `01-Documentacao/Markdown/mapa_antigo_novo.md`: onde foi parar cada arquivo da estrutura
  anterior a 03/10/2026.
- `03-QA/revisoes/`: relatórios de revisão do texto contra os dados.

## Material de terceiros

Ficam fora do repositório público:

- os artigos em PDF;
- os datasets do orientador;
- os notebooks originais do Databricks.

O código MATLAB de Fedatto (2019) e o projeto do orientador são mantidos como referência da
verificação, com crédito aos autores.
