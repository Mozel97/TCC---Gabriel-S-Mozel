---
tipo: indice
aliases:
  - Convenções do cofre
  - Padrão de nomes
tags:
  - tcc/indice
---

Regras do cofre, no lugar do antigo `Nomeclatura.md` do cofre de 2024.

## Pastas

| Pasta | O que guarda |
|---|---|
| `00-Pre-texto` a `08-Apendices` | o TCC, na ordem do LaTeX: uma pasta por capítulo |
| `09-Defesa` | preparação da defesa, fora do LaTeX |
| `X-Agenda` | notas diárias e a [[Linha do tempo]] |
| `Y-Modelos` | modelos de nota e estas convenções |
| `Z-Banco de Dados` | campanhas de simulação (`Campanhas/`) e figuras (`Img/`) |

## Nomes

- **Sem acento**, como no resto do repositório. O nome com acento entra em `aliases`, para a busca achar.
- **Nota-índice de capítulo:** o mesmo nome da pasta, como `03-Fundamentacao Teorica`.
- **Seção do TCC:** o número da seção e um nome curto, como `5.5 Sistema final`.
- **Referência:** `AAAA - Sobrenome - Titulo curto`, o padrão do cofre antigo. A chave do `.bib` é um apelido (`ott2025`): ao digitar `[[ott2025`, o Obsidian sugere a nota e grava o link com o nome completo.
- **Conceito:** `Nome, SIGLA`, como `Random Forest, RF`.
- **Campanha:** `Campanha X`, com a letra da Tabela C.1.
- **Nota diária:** `AAAA-MM-DD`.

## Propriedades

| Propriedade | Uso |
|---|---|
| `tipo` | indice, capitulo, secao, resultado, conceito, referencia, campanha, apendice, defesa, agenda, diario |
| `capitulo`, `secao` | posição no TCC |
| `fonte` | o arquivo do LaTeX ou do repositório de onde vem o conteúdo |
| `rotulo` | o `\label` do LaTeX, quando houver |
| `script`, `metricas`, `modelos`, `doc` | caminhos no repositório, a partir da raiz |
| `chave`, `autores`, `ano`, `titulo`, `veiculo`, `tema`, `citada_em`, `pdf` | só nas referências |

As tabelas dinâmicas usam essas propriedades: [[Referencias.base]] e [[Campanhas.base]], do plugin nativo Bases.

## Conteúdo

- O LaTeX é a fonte. Cada nota resume a sua seção com os números exatos do TCC.
- O que vem de fora do texto (documentos de `Markdown/metodo`, diário, métricas) fica numa seção própria, com a origem.
- Os documentos de `01-Documentacao/Markdown/` não são copiados: as notas apontam para eles.
- Fórmulas em LaTeX (`$...$` e `$$...$$`), tabelas em Markdown, figuras embutidas de `Z-Banco de Dados/Img`.
- Na escrita, as regras do diário da fase 5: sem travessões, títulos que nomeiam em vez de argumentar, sem adjetivo que não seja medido.

## Como acrescentar

- **Uma referência nova:** criar a nota com o [[Modelo Referencia]] em `02-Revisao Bibliografica` e incluí-la na lista por tema da nota do capítulo.
- **Uma seção nova do TCC:** [[Modelo Secao]] ou [[Modelo Resultado]] na pasta do capítulo, e uma linha na nota-índice.
- **Uma campanha nova:** [[Modelo Campanha]] em `Z-Banco de Dados/Campanhas`.
- **O dia de trabalho:** a nota diária abre em `X-Agenda` com o [[Modelo Diario]].

## Configuração do Obsidian

- Modelos em `Y-Modelos`; notas diárias em `X-Agenda`; anexos novos em `Z-Banco de Dados/Img`.
- Links atualizados automaticamente ao renomear.
- Grafo com um grupo de cor por capítulo, como no cofre antigo; os modelos ficam fora do grafo.
- [[00-Inicio]] nos marcadores.
