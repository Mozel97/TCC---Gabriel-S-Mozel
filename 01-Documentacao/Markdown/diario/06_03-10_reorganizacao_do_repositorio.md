# Fase 6 (03/10/2026): reorganização do repositório

## Pedido

Uma pasta nova com o TCC organizado em três pastas (01-Documentacao, 02-Scripts e 03-QA) e
separada por linguagem. Ela deve ter todos os modelos, todos os dias do diário e todas as
etapas, em arquivos condensados, e permitir refazer tudo, de simulações a versões antigas. O
que sair da estrutura vai para `99-Lixo/`. A pasta antiga fica para trás.

## Decisões

- O repositório do GitHub é o mesmo, com o histórico preservado: a pasta nova é um clone, e os
  arquivos mudaram de lugar por `git mv`.
- Os 25 GB de `.npz` foram **movidos** da pasta antiga (mesmo disco, operação instantânea) e
  continuam fora do git. Os datasets do orientador ficam na cópia local, fora do git.
- Por linguagem: `02-Scripts/{Python, MATLAB, Shell}` e `01-Documentacao/{LaTeX, Markdown}`.
  O Python foi dividido em etapas numeradas.
- O diário foi agrupado em cinco fases, com o texto integral. Os 14 documentos técnicos viraram
  seis, com os números atuais.

## O que mudou no código

- **Caminhos:** cada script montava os seus, de cerca de 70 formas diferentes, e as análises de
  `TCC_Final/01_CODIGO` liam dados e modelos de `Python/`. Agora todos importam
  `02-Scripts/Python/caminhos.py`, que também põe as etapas no `sys.path`. As saídas podem ser
  desviadas por variável de ambiente (`TCC_MODELOS`, `TCC_METRICAS`...).
- **Duplicatas:** os 18 scripts duplicados entre `Python/` e `01_CODIGO/` ficaram com uma cópia
  só. Os modelos de `Python/models` e `TCC_Final/03_RESULTADOS/modelos_treinados` foram
  fundidos; nas divergências ficou a versão mais recente, e a outra foi para o lixo.
- **Dados atuais versionados:** os CSV de atributos de janela e a campanha G de
  `TCC_Final/02_DADOS` eram anteriores à correção do simulador. Os atuais (que estavam junto
  dos `.npz`, fora do git) passaram a ser versionados, e os antigos foram para o lixo.
- **Sem caminho absoluto:** `Sensibilidade_Passo.py` usava o caminho absoluto da pasta antiga;
  agora usa os caminhos relativos.
- **Correção de rótulos:** `Teste_Final2.py`, que corrige os rótulos fora da grade, passou a
  ser o `Teste_Final.py`.
- **Ambiente e Shell:** `requirements.txt` com as versões exatas na raiz. `regerar_tudo.sh`
  virou um invólucro do `regerar_tudo.py` mais as campanhas contínuas. `reproduzir.sh` é novo.
- **Dado pessoal:** as versões antigas do Databricks foram copiadas com o e-mail do caminho do
  workspace trocado por `<usuario>`.

## Validação

Com um `.venv` novo, criado do `requirements.txt`, na estrutura nova:

- **Simulação:** a semente 1000 (144 simulações) foi regerada **idêntica bit a bit** ao CSV
  versionado.
- **Retreino:** o sistema final reproduziu as 52 métricas e os 5 pickles byte a byte; a
  referência, os 3 pickles.
- **Avaliações e validação 2:** linhas de base, teste fora da grade, viés por nível e validação
  2 saíram com arquivos idênticos.
- **Figuras e LaTeX:** as 7 figuras do LaTeX saíram idênticas, e o TCC compila com 26 páginas.
- **Pacote e exemplos:** o pacote da banca e os exemplos conferem.

O `venv` padrão falhou por falta do `ensurepip` (pacote `python3.X-venv`); o README descreve a
alternativa com `get-pip.py`.

## Troca de pastas

A reorganização foi montada e conferida numa pasta ao lado, `TCC-Gabriel-Mozel/`. Em seguida
foi pedido que a própria pasta de trabalho, `TCC---Gabriel-S-Mozel/`, ficasse organizada. Por
isso as duas foram trocadas, com renomeações no mesmo disco e sem cópia:

- a pasta organizada passou a ocupar o caminho original;
- o conteúdo antigo inteiro foi para `99-Lixo/pasta_antiga_ate_2026-10-03/`, com o `.git`
  antigo, o `.venv` antigo e os dados processados em `TCC_Final/02_DADOS/processados`.

Antes da troca, o ramo remoto `origin/Databricks` do repositório antigo foi copiado para o
novo. Nada mais ficou só na pasta antiga: não havia stash, tag nem arquivo fora do git que não
tivesse sido levado. Os scripts do `.venv` guardam caminhos absolutos e foram ajustados ao
caminho original.

## Onde estão as coisas

Mapa completo antigo → novo: `01-Documentacao/Markdown/mapa_antigo_novo.md`. Índice do lixo:
`99-Lixo/LEIA-ME.md`.
