# TCC em LaTeX: como compilar, navegar e gerar o PDF final

Projeto preenchido sobre o template oficial da disciplina ENG03131 (UFRGS). Compila com
**XeLaTeX** (por causa da fonte Times New Roman via `fontspec`). Tudo abaixo foi testado neste
computador: TeX Live 2026 instalado em `~/texlive` (comandos em `~/.local/bin`, já no PATH),
VS Code com LaTeX Workshop 10.19 e Times New Roman em `~/.local/share/fonts`.

## Guia rápido

### 1. Atalhos de teclado (VS Code com LaTeX Workshop)

Funcionam com um arquivo `.tex` aberto e o cursor nele. Atalhos como `Ctrl+L Ctrl+B` são em
sequência: aperte `Ctrl+L`, solte e aperte `Ctrl+B`.

**Compilar e ver o PDF**

| Atalho | O que faz |
|---|---|
| `Ctrl+S` | salva **e compila** (o arquivo também se salva sozinho 1 s depois que você para de digitar) |
| `Ctrl+Alt+B` | compila o projeto |
| `Ctrl+Alt+V` | abre o PDF numa aba ao lado |
| `Ctrl+Alt+C` | apaga os arquivos auxiliares da compilação |
| `Ctrl+Alt+X` | abre a barra lateral do LaTeX Workshop (estrutura do texto, comandos, logs) |
| `Ctrl+Shift+M` | painel de problemas: erros e avisos da compilação, com o arquivo e a linha |
| `` Ctrl+` `` | abre o terminal integrado, para os comandos da seção 2 |

**Navegar entre o código e o PDF (SyncTeX)**

| Atalho | O que faz |
|---|---|
| `Ctrl+Alt+J` | do código para o PDF: mostra no PDF o trecho onde está o cursor |
| `Ctrl+clique` no PDF | do PDF para o código: abre o `.tex` na linha clicada (só no PDF aberto por `Ctrl+Alt+V`) |

**Escrever** (com texto selecionado, envolve a seleção; sem seleção, insere o comando)

| Atalho | Insere |
|---|---|
| `Ctrl+L Ctrl+B` | `\textbf{}` (negrito) |
| `Ctrl+L Ctrl+I` | `\textit{}` (itálico) |
| `Ctrl+L Ctrl+E` | `\emph{}` (ênfase) |
| `Ctrl+L Ctrl+U` | `\underline{}` (sublinhado) |
| `Ctrl+L Ctrl+Enter` | `\item` (novo item de lista) |
| `Ctrl+L Ctrl+W` | envolve a seleção com um comando escolhido na lista |
| `Ctrl+M Ctrl+B` / `Ctrl+M Ctrl+R` | `\mathbf{}` / `\mathrm{}` (dentro de fórmulas) |
| `Ctrl+Alt+M` | painel de prévia da fórmula sob o cursor (passar o mouse também mostra) |

**Gerais do VS Code**

| Atalho | O que faz |
|---|---|
| `Ctrl+/` | comenta ou descomenta a linha (põe ou tira o `%`) |
| `Ctrl+F` / `Ctrl+H` | busca / substitui no arquivo |
| `Ctrl+Shift+F` | busca em todos os arquivos (por exemplo, onde um `\ref` é citado) |
| `Ctrl+P` | abre um arquivo pelo nome (`04-metodologia`, `dados.tex`...) |
| `Ctrl+Shift+P` | paleta de comandos ("LaTeX Workshop: Kill LaTeX compiler process" para parar uma compilação travada) |
| `Ctrl+K Ctrl+S` | lista de todos os atalhos (busque `latex-workshop` para ver ou trocar) |

Os atalhos acima são os padrões da extensão e não ficam em nenhum arquivo do projeto. Se
algum for trocado pelo `Ctrl+K Ctrl+S`, a troca fica em `~/.config/Code/User/keybindings.json`.

### 2. Compilar o arquivo final

Da raiz do repositório (no VS Code, abra o terminal com `` Ctrl+` ``):

```bash
bash 02-Scripts/Shell/compilar_tcc.sh --final --abrir
```

De qualquer pasta, com o caminho completo:

```bash
bash ~/Documentos/vscode/TCC---Gabriel-S-Mozel/02-Scripts/Shell/compilar_tcc.sh --final --abrir
```

Se aparecer `Arquivo ou diretório inexistente`, o terminal não está na raiz do projeto. Isso
acontece, por exemplo, num terminal aberto antes da reorganização de 03/10/2026, que fica preso
na pasta antiga `Template_Monografia_TCC____Eng__MEC_UFRGS`. Feche esse terminal e abra outro
com `` Ctrl+` ``, ou rode:

```bash
deactivate                                       # sai do ambiente Python antigo, se o (.venv) estiver ativo
cd ~/Documentos/vscode/TCC---Gabriel-S-Mozel     # vai para a raiz do projeto
source .venv/bin/activate                        # ativa o ambiente novo
bash 02-Scripts/Shell/compilar_tcc.sh --final --abrir
```

Esse comando apaga os auxiliares, compila do zero (XeLaTeX, BibTeX e nomenclatura), copia o
resultado para `TCC_Gabriel_Mozel.pdf` e abre o PDF. No fim mostra:

```
PDF        : 01-Documentacao/LaTeX/build/main.pdf (27 paginas)
corpo      : 15 paginas, da Introducao a Conclusao (limite 15): ok
pos-texto  : 4 paginas, referencias e apendices (limite 5): ok
avisos     : 0 linhas estourando a margem | 0 referencias e 0 citacoes indefinidas
dados.tex  : 5 campos ainda marcados em amarelo (orientador, banca, data)
PDF final  : 01-Documentacao/LaTeX/TCC_Gabriel_Mozel.pdf
```

Para entregar, a última linha de aviso (campos em amarelo) não pode aparecer. O passo a passo
completo, com o que preencher antes, está na seção "Gerar o PDF final", mais abaixo.

Outras formas de compilar:

| Onde | Como | Resultado |
|---|---|---|
| VS Code | salvar (`Ctrl+S`) ou `Ctrl+Alt+B` | `build/main.pdf` |
| Terminal, nesta pasta | `latexmk -r _latexmkrc main.tex` | `build/main.pdf` |
| Terminal, da raiz | `bash 02-Scripts/Shell/compilar_tcc.sh` | `build/main.pdf`, com a conferência de páginas |
| Overleaf | `Ctrl+Enter` ou botão Recompile; depois Download PDF | arquivo na sua pasta de downloads |

### 3. Onde fica salvo

| Arquivo (em `01-Documentacao/LaTeX/`) | O que é | Quando é gerado | Vai para o git? |
|---|---|---|---|
| `build/main.pdf` | o PDF de trabalho | a cada compilação, por qualquer caminho | não |
| `TCC_Gabriel_Mozel.pdf` | o PDF final, para entregar | só com `compilar_tcc.sh --final` | sim (faça o commit) |
| `PREVIA_compilada_XeLaTeX.pdf` | prévia de 02/10/2026 | não é atualizada sozinha | sim |
| `build/main.log` | log completo do XeLaTeX (erros e avisos) | a cada compilação | não |
| `build/main.blg` | log do BibTeX (erros nas referências) | a cada compilação | não |
| `build/compilar_tcc.txt` | saída do `latexmk` quando se usa o script | a cada uso do script | não |
| `build/main.synctex.gz` | ligação entre o PDF e o código (SyncTeX) | a cada compilação | não |

Os demais arquivos de `build/` (`.aux`, `.toc`, `.bbl`, `.glo`...) são intermediários: podem ser
apagados a qualquer momento com `Ctrl+Alt+C`, e a próxima compilação os recria.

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

Todos os atalhos estão no Guia rápido, seção 1. Os comandos também aparecem como botões: ▷ "Build LaTeX project" e "View LaTeX PDF file" no canto superior direito do editor, e "SyncTeX from cursor" no botão direito do mouse sobre o texto.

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
| `bash: 02-Scripts/Shell/compilar_tcc.sh: Arquivo ou diretório inexistente` | O terminal não está na raiz do projeto. Use `cd ~/Documentos/vscode/TCC---Gabriel-S-Mozel` ou o caminho completo do script (Guia rápido, seção 2). |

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
- **Apêndice D:** `fig24_iso8608_classes.png` (classes A a H da ISO 8608 com quatro perfis
  simulados) vem de um script próprio: `python 02-Scripts/Python/5_figuras/Figura_ISO8608_Classes.py`.

## Arquivos de apoio

- **`PREVIA_compilada_XeLaTeX.pdf`:** o documento inteiro compilado em 02/10/2026 com XeLaTeX
  (TeX Live 2026) e Times New Roman. O corpo tem 15 páginas (da Introdução à Conclusão) e o
  pós-texto, 3. Os campos em amarelo de `dados.tex` ainda não estão preenchidos.
- **`../Versoes-anteriores/template_UFRGS_original.tar.gz`:** cópia íntegra do template antes
  do preenchimento.
