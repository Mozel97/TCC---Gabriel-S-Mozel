# Understand-Anything: grafo interativo do código

Plugin do Claude Code ([Egonex-AI/Understand-Anything](https://github.com/Egonex-AI/Understand-Anything),
licença MIT, versão 2.9.7, commit `1d7418b` de 02/10/2026). Ele transforma o código num grafo de
conhecimento navegável: cada arquivo, função e classe vira um nó, com resumo, ligações, camadas e
um tour guiado. Pasta em revisão.

## Conteúdo

| Item | O quê |
|---|---|
| `abrir_grafo.sh` | abre o painel interativo do grafo |
| `grafo/` | o grafo do código: `knowledge-graph.json`, `meta.json`, `fingerprints.json`, `config.json` (idioma pt-BR) e `.understandignore` (o que fica fora) |
| `understand-anything-plugin/` | o plugin: skills, agentes e os pacotes `core`, `dashboard` e `viewer`; `node_modules/` e `dist/` ficam fora do git |
| `.claude-plugin/marketplace.json` | catálogo local, para instalar o plugin a partir desta pasta |
| `README.md`, `LICENSE` | originais do projeto |

O plugin procura o grafo em `<raiz>/.ua`. Na raiz do repositório, `.ua` é um atalho para `grafo/`,
de modo que os dados ficam aqui e os caminhos do grafo continuam relativos à raiz (`02-Scripts/...`),
o que permite ao painel mostrar o código de cada arquivo.

## Abrir o painel

```bash
bash 03-QA/understand-anything/abrir_grafo.sh            # abre o navegador
bash 03-QA/understand-anything/abrir_grafo.sh --no-open  # só imprime o endereço
```

O terminal mostra o endereço com a chave de acesso (`http://127.0.0.1:5173/?token=...`); sem a
chave, o painel não carrega os dados. Só leitura: não chama LLM e nada sai da máquina. `Ctrl+C`
encerra.

## O que está no grafo

Foco no código: 80 arquivos.

- 65 Python de `02-Scripts/Python`, mais `03-QA/verificacao/conferir_base.py`.
- 11 MATLAB de `02-Scripts/MATLAB/base_Fedatto` e `simulacao`.
- 4 Shell de `02-Scripts/Shell`.

Ficam de fora:

- a documentação e o restante do QA;
- os dados e os modelos treinados;
- `Python/versoes_antigas/`;
- o projeto MATLAB do orientador;
- arquivos que não são código (CSV, JSON, Markdown e outros).

As regras estão em `grafo/.understandignore`.

| | Quantidade |
|---|---|
| Nós | 319: 80 arquivos, 217 funções e 22 classes |
| Arestas | 441: 239 `contains`, 127 `imports`, 43 `exports`, 24 `calls`, 5 `depends_on` e 3 `related` |
| Camadas | 9, uma por etapa: base MATLAB, simulação, atributos MFCC, modelos, avaliação e verificação, diagnóstico, dados do orientador, figuras e documento, orquestração e caminhos |
| Tour | 12 passos, de `reproduzir.sh` ao pacote da banca |

O grafo corresponde ao commit `d2db578`.

## Como foi gerado (04/10/2026)

O plugin só carrega numa sessão nova do Claude Code. Por isso, o pipeline do `/understand` foi
executado à mão, seguindo `understand-anything-plugin/skills/understand/SKILL.md`, nesta ordem:

1. varredura e mapa de imports, com os scripts do plugin;
2. análise de 7 lotes por 5 subagentes `file-analyzer`, com resumos em português;
3. junção dos lotes;
4. revisão;
5. camadas;
6. tour;
7. validação, sem nenhum problema;
8. fingerprints, para as atualizações incrementais.

Na revisão houve três ajustes:

- **Imports entre pastas:** o resolvedor de imports do plugin não entende o `sys.path` montado por
  `caminhos.py`. Os 57 imports entre pastas foram acrescentados por análise do código com `ast`.
  O `import diagnosticar` resolve para `6_diagnostico/exemplos/`, que está no `sys.path`, e não
  para o pacote da banca.
- **Ligações duplicadas:** foram removidas 31 ligações `depends_on` que repetiam esses imports.
- **Ligações sem base no código:** foram removidas 3 ligações que só tinham base em comentários
  ou num `echo`.

Limitações:

- O plugin não tem parser de MATLAB. Os `.m` entram como nós de arquivo, e 8 arquivos da base de
  Fedatto ficam sem ligações, porque nenhum outro arquivo os chama. O mesmo vale para
  `compilar_tcc.sh`, que não roda nenhum script do projeto.
- Os resumos e o tour foram escritos por LLM. Confira no código antes de citar.

## Uso no Claude Code

O plugin está instalado no escopo local, só nesta máquina, via `.claude/settings.local.json`. Os
comandos aparecem a partir da próxima sessão:

| Comando | Para quê |
|---|---|
| `/understand` | atualiza o grafo depois de mudanças no código; incremental, só reanalisa o que mudou |
| `/understand-dashboard` | abre o painel, como o `abrir_grafo.sh` |
| `/understand-chat <pergunta>` | perguntas sobre o código a partir do grafo |
| `/understand-explain <arquivo>` | explicação de um arquivo ou função |
| `/understand-diff` | impacto das mudanças ainda não commitadas |
| `/understand-onboard` | guia de entrada no código |

## Instalação e remoção

Instalado sem sudo:

```bash
# Node 22 e pnpm 10 em ~/.local (links em ~/.local/bin)
#   ~/.local/opt/node-v22.11.0-linux-x64   e   npm install -g --prefix ~/.local pnpm@10
cd 03-QA/understand-anything/understand-anything-plugin
pnpm install --frozen-lockfile
pnpm --filter understand-anything-viewer build      # compila core, dashboard e viewer
cd ../../..
claude plugin marketplace add ./03-QA/understand-anything --scope local
claude plugin install understand-anything@understand-anything --scope local
```

Para remover:

```bash
claude plugin uninstall understand-anything@understand-anything --scope local
claude plugin marketplace remove understand-anything
rm .ua && rm -rf 03-QA/understand-anything
```

Isso não remove o Node nem o pnpm: `npm uninstall -g --prefix ~/.local pnpm` e
`rm -rf ~/.local/opt/node-v22.11.0-linux-x64 ~/.local/bin/{node,npm,npx,corepack}`.
