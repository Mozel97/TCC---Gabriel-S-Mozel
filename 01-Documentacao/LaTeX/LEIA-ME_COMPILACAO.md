# Como compilar

Projeto preenchido sobre o template oficial da disciplina ENG03131. Na pasta
`config/`, só a nomenclatura foi alterada (ver a seção Nomenclatura abaixo).

## Overleaf

1. Suba a pasta inteira.
2. Menu Settings, Compiler: **XeLaTeX**. Main document: `main.tex`.
3. Compile duas ou três vezes, para o sumário e as referências assentarem.

O `_latexmkrc` do template já define `$pdf_mode = 5` (XeLaTeX), saída em `build/`,
BibTeX e o processamento de glossários.

## Local

```bash
latexmk -r _latexmkrc main.tex   # PDF em build/main.pdf
```

O `-r _latexmkrc` é obrigatório: o latexmk só lê sozinho arquivos chamados
`latexmkrc` ou `.latexmkrc`. Sem ele, a compilação não usa o XeLaTeX e para no
`fontspec`.

Requer TeX Live 2024 ou mais recente. A classe passa a opção `nolocale` ao
`datatool-base`, que só existe a partir do datatool 3.x, e usa `\setmainfont{Times
New Roman}` por meio do `fontspec`, o que exige a fonte instalada no sistema.

## O que falta preencher

| Onde | O que |
|---|---|
| `dados.tex` | orientador e os três membros da comissão de avaliação, marcados em amarelo |
| `dados.tex` | `\dataaprovacao`, marcado em amarelo |
| `1-pre-texto/01-agradecimentos.tex` | arquivo em branco; a seção não é gerada enquanto não for preenchido |
| `0-figuras/` | a figura dos graus de liberdade (`fig15_modelo_20gl.png`) teve notação e textos corrigidos, mas o redesenho pedido pelo orientador continua pendente; os vinte graus estão descritos nos parágrafos da Seção 3.1 |

## Nomenclatura

A NOMENCLATURA é impressa antes do sumário, como no modelo
`01-Documentacao/Versoes-anteriores/modelo_DEMEC_relatorio_2026-1.docx`. Ela é uma tabela sem linhas de
contorno com três grupos: Símbolos, Símbolos gregos e Abreviaturas e acrônimos.
Para isso, foram alteradas duas coisas em `config/`:

- `configuracoes.cls`: a chamada `\simboloseabreviacoes` no `\pretexto` foi
  descomentada;
- `layout-nomenclatura.tex`: o estilo segue o modelo (título sem negrito, nome do
  grupo numa linha própria, linha em branco entre grupos). O recuo e a largura total
  são os do modelo; as colunas, iguais no DOCX, foram redistribuídas (2,5 cm, 7,67 cm
  e 4 cm) para as descrições quebrarem menos.

As entradas ficam em `1-pre-texto/04-nomenclatura.tex`, e todas as definidas lá
aparecem na lista, mesmo sem `\gls` no texto. Para incluir um símbolo, copie uma
entrada e ajuste `name`, `description`, `user1` (unidade; `[-]` se adimensional) e
`sort` (ordem na lista). Símbolos gregos levam `type = gregos`, e siglas usam
`\newacronym`. Ao remover um símbolo do texto, remova também a entrada.

A lista depende do `makeglossaries`, que o `latexmk -r _latexmkrc` executa sozinho.
No Overleaf, se um símbolo grego novo não aparecer, limpe os arquivos em cache
(Logs and output files, Clear cached files) e compile de novo.

## Figuras

As figuras de `0-figuras/` usadas no texto são geradas por
`02-Scripts/Python/5_figuras/Figuras_LaTeX.py`, a partir dos dados gravados, sem nova simulação: sem
título dentro da imagem (o título é a legenda do LaTeX), com vírgula decimal e sem
travessões. A cascata (`fig16_pipeline.png`) e a matriz do Estágio 2
(`fig20_modelo_final_assento.png`) foram redesenhadas; as demais mantêm o conteúdo
das figuras do relatório. `fig1_comparacao_modelos_10pp.png` não é usada no texto.

## Arquivos de apoio

- `PREVIA_compilada_XeLaTeX.pdf`: o documento inteiro compilado em 02/10/2026 com
  XeLaTeX (TeX Live 2026) e Times New Roman: corpo com 15 páginas (da Introdução à
  Conclusão) e pós-texto com 3. Os campos em amarelo de `dados.tex` ainda não estão
  preenchidos.
- `../Versoes-anteriores/template_UFRGS_original.tar.gz`: cópia íntegra do
  template antes do preenchimento.
