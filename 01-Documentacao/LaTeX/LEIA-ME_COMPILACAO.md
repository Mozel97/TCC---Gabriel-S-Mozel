# TCC em LaTeX: como compilar, navegar e gerar o PDF final

Projeto preenchido sobre o template oficial da disciplina ENG03131 (UFRGS). Compila com
**XeLaTeX** (por causa da fonte Times New Roman via `fontspec`). Tudo abaixo foi testado neste
computador: TeX Live 2026 instalado em `~/texlive` (comandos em `~/.local/bin`, já no PATH),
VS Code com LaTeX Workshop 10.19 e Times New Roman em `~/.local/share/fonts`.

## Resumo rápido

| Quero... | VS Code (LaTeX Workshop) | Terminal (nesta pasta) | Overleaf |
|---|---|---|---|
| compilar / atualizar o PDF | salvar o arquivo (`Ctrl+S`) ou `Ctrl+Alt+B` | `latexmk -r _latexmkrc main.tex` | `Ctrl+Enter` ou botão Recompile |
| ver o PDF | `Ctrl+Alt+V` | `xdg-open build/main.pdf` | painel da direita |
| ir do código para o PDF | `Ctrl+Alt+J` com o cursor no trecho | (sem equivalente) | seta → entre o código e o PDF |
| ir do PDF para o código | `Ctrl+clique` no PDF | (sem equivalente) | clique duplo no PDF |
| apagar auxiliares | `Ctrl+Alt+C` | `latexmk -r _latexmkrc -c main.tex` | Logs and output files → Clear cached files |
| ver erros | `Ctrl+Shift+M` (Problemas) | `grep -nE "^\./.*:[0-9]+:\|^! " build/main.log` | ícone de log ao lado do Recompile |
| gerar o PDF final, conferido | (terminal) | `bash ../../02-Scripts/Shell/compilar_tcc.sh --final` | Download PDF |

O PDF compilado sai em `build/main.pdf`. A pasta `build/` não vai para o git.

## O que tem nesta pasta

| Arquivo ou pasta | Para que serve |
|---|---|
| `main.tex` | documento principal: chama pré-texto, capítulos e pós-texto. **É sempre ele que se compila.** |
| `dados.tex` | título, autor, orientador, banca, data, palavras-chave (campos em amarelo a preencher) |
| `1-pre-texto/` | agradecimentos, resumo, abstract, nomenclatura (símbolos e siglas) |
| `2-capitulos/` | os sete capítulos, `01-introducao.tex` a `07-conclusao.tex` |
| `3-pos-texto/` | `01-referencias.bib` (BibTeX), apêndices e anexos |
| `0-figuras/` | figuras usadas no texto (geradas por `02-Scripts/Python/5_figuras/Figuras_LaTeX.py`) |
| `config/` | classe e layout do template (não precisa mexer) |
| `_latexmkrc` | receita do `latexmk`: XeLaTeX, saída em `build/`, BibTeX e glossários |
| `build/` | arquivos gerados na compilação, inclusive `main.pdf` e `main.log` |
| `PREVIA_compilada_XeLaTeX.pdf` | prévia versionada de 02/10/2026 |

## VS Code (recomendado)

Abra **a raiz do repositório** (`TCC---Gabriel-S-Mozel`) no VS Code: as configurações de
`../../.vscode/settings.json` já valem.

- **Compilação automática:** salvar um `.tex` compila sozinho. Os arquivos LaTeX são salvos
  automaticamente 1 s depois que você para de digitar, então o PDF se atualiza quase ao vivo.
- **PDF segue o cursor:** depois de cada compilação, o PDF rola até o trecho em edição.
- **Receita:** XeLaTeX via `latexmk` + `_latexmkrc`, com saída em `build/`.

| Ação | Atalho | Também em |
|---|---|---|
| Compilar | `Ctrl+Alt+B` | botão ▷ "Build LaTeX project" no canto superior direito do editor, ou botão direito no texto |
| Abrir o PDF numa aba ao lado | `Ctrl+Alt+V` | botão "View LaTeX PDF file" (ícone de prévia), ao lado do ▷ |
| Código → PDF (SyncTeX) | `Ctrl+Alt+J` | botão direito no texto → "SyncTeX from cursor" |
| PDF → código (SyncTeX reverso) | `Ctrl+clique` no PDF | |
| Apagar auxiliares | `Ctrl+Alt+C` | barra TeX → Clean up auxiliary files |
| Barra lateral do LaTeX Workshop | `Ctrl+Alt+X` | (estrutura do documento, comandos, logs) |
| Prévia de fórmula | `Ctrl+Alt+M` | passe o mouse sobre a fórmula |
| Ver erros e avisos | `Ctrl+Shift+M` | `Ctrl+Shift+P` → "LaTeX Workshop: View LaTeX compiler logs" |
| Parar uma compilação travada | `Ctrl+Shift+P` → "LaTeX Workshop: Kill LaTeX compiler process" | |

Abra o PDF pelo `Ctrl+Alt+V`: é o visualizador do LaTeX Workshop, que tem SyncTeX. Clicar em
`main.pdf` no explorador pode abri-lo em outro visualizador (a extensão vscode-pdf está
instalada), e nele o SyncTeX não funciona. Para trocar o `Ctrl+clique` por clique duplo no
PDF, use a configuração `latex-workshop.view.pdf.internal.synctex.keybinding`.

## Terminal

Na pasta `01-Documentacao/LaTeX`:

```bash
latexmk -r _latexmkrc main.tex                   # compila o que mudou; PDF em build/main.pdf
latexmk -r _latexmkrc -g main.tex                # força a compilação completa
latexmk -r _latexmkrc -pvc -view=none main.tex   # fica vigiando: recompila a cada arquivo salvo (Ctrl+C sai)
latexmk -r _latexmkrc -c main.tex                # apaga os auxiliares, mantém o PDF
latexmk -r _latexmkrc -C main.tex                # apaga tudo, inclusive o PDF
xdg-open build/main.pdf                          # abre o PDF no visualizador do sistema (recarrega sozinho)
```

O `-r _latexmkrc` é obrigatório: o `latexmk` só lê sozinho arquivos chamados `latexmkrc` ou
`.latexmkrc`, e sem ele não usa o XeLaTeX e para no `fontspec`. O `latexmk` roda XeLaTeX,
BibTeX e `makeglossaries` quantas vezes for preciso para sumário, referências e nomenclatura
assentarem. Não é preciso rodar `xelatex` à mão.

**Compilar e conferir de uma vez** (de qualquer pasta do repositório):

```bash
bash 02-Scripts/Shell/compilar_tcc.sh            # compila e confere
bash 02-Scripts/Shell/compilar_tcc.sh --limpo    # do zero (apaga build/ antes)
bash 02-Scripts/Shell/compilar_tcc.sh --abrir    # compila e abre o PDF
```

O script mostra quantas páginas tem o **corpo** (da Introdução à Conclusão, limite de 15) e o
**pós-texto** (limite de 5). Também mostra as linhas que estouram a margem, as referências e
citações indefinidas e os campos de `dados.tex` ainda em amarelo. Se a compilação falhar, lista
os primeiros erros com arquivo e linha.

Diagnóstico pelo log:

```bash
grep -nE "^\./.*:[0-9]+:|^! " build/main.log              # erros (arquivo:linha)
grep -c "Overfull" build/main.log                          # linhas que estouram a margem
grep -E "Reference .* undefined|Citation .* undefined" build/main.log
grep -niE "error|warning" build/main.blg                   # erros do BibTeX (referências)
pdfinfo build/main.pdf | grep Pages                        # total de páginas
```

## Overleaf

1. Compacte e envie esta pasta inteira (`01-Documentacao/LaTeX`) como novo projeto
   (New Project → Upload Project).
2. Menu → Settings: **Compiler: XeLaTeX**, **Main document: `main.tex`**.
3. Recompile com `Ctrl+Enter` (ou `Ctrl+S`).
4. Navegação: clique duplo no PDF leva ao trecho no código; a seta → ao lado do código leva ao
   ponto no PDF.
5. Se a nomenclatura ou as referências não atualizarem: Logs and output files → Clear cached
   files e recompile.

O Overleaf não lê o `_latexmkrc` (ele só procura `latexmkrc` ou `.latexmkrc`) e usa a própria
receita, que funciona com o XeLaTeX escolhido no passo 2. A pasta `build/` não precisa ir junto.

## Gerar o PDF final

1. **Preencha os campos em amarelo** de `dados.tex`: orientador (`\orientador`), os três
   membros da banca (`\membrobancaum`, `\membrobancadois`, `\membrobancatres`) e a data
   (`\dataaprovacao`). Troque `\colorbox{yellow}{...}` pelo texto final.
2. **Agradecimentos** (opcional): escreva em `1-pre-texto/01-agradecimentos.tex`. A seção só
   aparece se o arquivo tiver texto.
3. **Figuras**: se mudou algum dado ou figura, regere-as com
   `python 02-Scripts/Python/5_figuras/Figuras_LaTeX.py` (da raiz, com o `.venv` ativo).
4. **Compile do zero e confira** (da raiz do repositório):

   ```bash
   bash 02-Scripts/Shell/compilar_tcc.sh --final --abrir
   ```

   O resultado esperado é corpo ≤ 15 páginas, pós-texto ≤ 5, nenhuma linha estourando a
   margem, nenhuma referência ou citação indefinida e nenhum campo em amarelo. O PDF final é
   copiado para `01-Documentacao/LaTeX/TCC_Gabriel_Mozel.pdf`.
5. **Revise no PDF**: sumário e numeração das páginas, figuras e tabelas na ordem, referências
   (todas citadas no texto aparecem na lista), resumo e abstract com até 200 palavras.
6. **Guarde a versão**: `git add 01-Documentacao/LaTeX && git commit -m "PDF final"`.

## Erros comuns

| Sintoma | Causa e solução |
|---|---|
| `fontspec error: "font-not-found"` (Times New Roman) | A fonte não está instalada no computador. Confira com `fc-list \| grep "Times New Roman"`. No Overleaf, confirme o compilador XeLaTeX. |
| Para no `fontspec` mesmo com a fonte instalada | Compilou com pdfLaTeX. Use `latexmk -r _latexmkrc` (com o `-r`) ou o XeLaTeX no Overleaf. |
| `datatool-base` reclama da opção `nolocale` | TeX Live antigo (antes de 2024). Atualize (seção abaixo). |
| Referências aparecem como `[?]` ou `??` | Falta uma passada. Compile de novo, ou faça `latexmk -r _latexmkrc -g main.tex`. |
| Erro do BibTeX numa linha do `.bib` | Comentário (`%`) ou vírgula dentro de uma entrada. Veja `build/main.blg`. |
| Símbolo novo não aparece na Nomenclatura | Glossário em cache. `latexmk -r _latexmkrc -C main.tex` e compile de novo. |
| `File 'xxx.png' not found` | A figura precisa estar em `0-figuras/`, chamada só pelo nome do arquivo. |
| Compilação travada no VS Code | `Ctrl+Shift+P` → "LaTeX Workshop: Kill LaTeX compiler process", depois `Ctrl+Alt+C` e compile. |
| PDF não abre ou não atualiza no VS Code | Feche a aba do PDF e reabra com `Ctrl+Alt+V`. |

## Atualizar o TeX Live

A instalação é do usuário (sem `sudo`):

```bash
tlmgr update --self --all        # atualiza o gerenciador e todos os pacotes
tlmgr install <pacote>           # instala um pacote que faltar (o nome aparece no erro "File `xxx.sty' not found")
tlmgr info <pacote>              # mostra se está instalado e a versão
texdoc <pacote>                  # abre a documentação do pacote
```

## O que falta preencher

| Onde | O que |
|---|---|
| `dados.tex` | orientador e os três membros da comissão de avaliação, marcados em amarelo |
| `dados.tex` | `\dataaprovacao`, marcado em amarelo |
| `1-pre-texto/01-agradecimentos.tex` | arquivo em branco; a seção não é gerada enquanto não for preenchido |
| `0-figuras/` | a figura dos graus de liberdade (`fig15_modelo_20gl.png`) teve notação e textos corrigidos, mas o redesenho pedido pelo orientador continua pendente; os vinte graus estão descritos nos parágrafos da Seção 3.1 |

## Nomenclatura

A NOMENCLATURA é impressa antes do sumário, como no modelo
`01-Documentacao/Versoes-anteriores/modelo_DEMEC_relatorio_2026-1.docx`. É uma tabela sem
linhas de contorno com três grupos: Símbolos, Símbolos gregos e Abreviaturas e acrônimos. Para
isso, foram alteradas duas coisas em `config/`:

- **`configuracoes.cls`:** a chamada `\simboloseabreviacoes` no `\pretexto` foi descomentada.
- **`layout-nomenclatura.tex`:**
  - o estilo segue o modelo: título sem negrito, nome do grupo numa linha própria, linha em
    branco entre grupos;
  - o recuo e a largura total são os do modelo;
  - as colunas, iguais no DOCX, foram redistribuídas (2,5 cm, 7,67 cm e 4 cm) para as
    descrições quebrarem menos.

As entradas ficam em `1-pre-texto/04-nomenclatura.tex`, e todas as definidas lá aparecem na
lista, mesmo sem `\gls` no texto. Para incluir um símbolo:

1. copie uma entrada existente;
2. ajuste `name`, `description`, `user1` (unidade; `[-]` se adimensional) e `sort` (ordem na
   lista);
3. use `type = gregos` para símbolos gregos e `\newacronym` para siglas.

Ao remover um símbolo do texto, remova também a entrada. A lista depende do
`makeglossaries`, que o `latexmk -r _latexmkrc` executa sozinho.

## Figuras

As figuras de `0-figuras/` usadas no texto são geradas por
`02-Scripts/Python/5_figuras/Figuras_LaTeX.py` a partir dos dados gravados, sem nova
simulação. Elas saem sem título dentro da imagem (o título é a legenda do LaTeX), com vírgula
decimal e sem travessões.

- **Redesenhadas:** a cascata (`fig16_pipeline.png`) e a matriz do Estágio 2
  (`fig20_modelo_final_assento.png`).
- **Mantidas:** as demais mantêm o conteúdo das figuras do relatório.
- **Sem uso:** `fig1_comparacao_modelos_10pp.png` não é usada no texto.

## Arquivos de apoio

- **`PREVIA_compilada_XeLaTeX.pdf`:** o documento inteiro compilado em 02/10/2026 com XeLaTeX
  (TeX Live 2026) e Times New Roman. O corpo tem 15 páginas (da Introdução à Conclusão) e o
  pós-texto, 3. Os campos em amarelo de `dados.tex` ainda não estão preenchidos.
- **`../Versoes-anteriores/template_UFRGS_original.tar.gz`:** cópia íntegra do template antes
  do preenchimento.
