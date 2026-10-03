# 01/10/2026 (2) — Versão em LaTeX sobre o template oficial da disciplina

Complementa `2026-10-01_apontamentos_do_orientador_e_reescrita.md`. A versão em
DOCX foi substituída por uma em LaTeX, sobre o template mais recente recebido,
`Template_Monografia_TCC____Eng__MEC_UFRGS`.

---

## 1. O template e o que ele exige

Classe `config/configuracoes.cls`, versão 2026/05/21, da disciplina ENG03131.
Baseada em `article`, 12 pt, A4, `oneside`, `fleqn`.

| Item | Valor imposto pela classe |
|---|---|
| Fonte | Times New Roman via `fontspec`, logo **exige XeLaTeX** |
| Margens | superior e esquerda 3 cm, inferior e direita 2 cm |
| Espaçamento | simples, `\parskip` zero, `\parindent` 1 cm |
| Capítulo | `\section`, negrito, caixa alta, numerado |
| Subseção | `\subsection`, sem negrito, caixa alta |
| Legendas | `labelsep=endash`, tabela acima, figura abaixo, `\source{}` para a fonte |
| Citações | `abntex2cite` com opção `alf`, estilo `abntex2-alf` |
| Floats | `\fps@figure` e `\fps@table` fixados em `!h` |
| Compilação | `_latexmkrc` com `$pdf_mode = 5`, saída em `build/`, BibTeX, `makeglossaries` |

**Dependência que impede compilar fora de ambiente atualizado:** a classe passa a
opção `nolocale` ao `datatool-base`, disponível apenas a partir do datatool 3.x,
de 2024.

---

## 2. Estrutura entregue

`main.tex` passou de cinco para sete capítulos, conforme o orçamento do
orientador. Os arquivos de `config/` **não foram alterados**.

| Arquivo | Capítulo | Páginas medidas | Alvo |
|---|---|---|---|
| `2-capitulos/01-introducao.tex` | Introdução | 1 | 1 |
| `2-capitulos/02-revisao-bibliografica.tex` | Revisão bibliográfica | 2 | 2 |
| `2-capitulos/03-fundamentacao.tex` | Fundamentação teórica | 5 | 5 |
| `2-capitulos/04-metodologia.tex` | Metodologia | 2 | 2 |
| `2-capitulos/05-resultados.tex` | Testes numéricos e comparação | 6 | 6 |
| `2-capitulos/06-discussoes.tex` | Discussões | 3 | 3 |
| `2-capitulos/07-conclusao.tex` | Conclusão | 1 mais 7 linhas | 1 |

Corpo em **20 páginas cheias mais sete linhas**. Sete figuras, nove tabelas, oito
equações numeradas, 28 referências citadas.

---

## 3. Como a paginação foi medida

Não há TeX Live neste ambiente, e a instalação exige privilégio administrativo.
A medição foi feita por um caminho indireto, documentado aqui porque afeta a
confiança no número:

1. Binário estático do **Tectonic 0.17.0**, motor baseado em XeTeX, sem root.
2. O bundle do Tectonic traz `datatool-base` de 2019, que recusa a opção
   `nolocale`, e por isso **a classe do template não compila nele**.
3. Montou-se então um *harness* no diretório de trabalho temporário, que reproduz
   a geometria, a fonte, o espaçamento, o recuo, a configuração de legendas e a
   política de floats da classe, carregando apenas pacotes presentes no bundle, e
   que inclui os sete capítulos reais.
4. Times New Roman não está instalada. Usou-se Liberation Serif com o nome interno
   reescrito para Times New Roman, por serem metricamente compatíveis, de modo que
   as quebras de linha e de página ficam praticamente iguais.

**Ressalva que importa:** no harness, `\cite` e `\citeonline` são substituídos por
marcadores curtos. As citações reais no padrão ABNT são mais longas, por exemplo
"(BĂICOIANU; STĂNOIU; VELEA, 2022)", de modo que o documento compilado no Overleaf
deve ficar **ligeiramente maior**, provavelmente 21 páginas. Um corte final de
cerca de dez linhas resolve, se o limite de 20 for rígido.

---

## 4. Conflito de limites, ainda sem resposta

| Fonte | Limite do corpo |
|---|---|
| Orçamento por capítulo no e-mail do orientador | 20 páginas (1+2+5+2+6+3+1) |
| Modelo em DOCX do departamento | 15 páginas, mais 5 de pós-texto |

A versão em LaTeX segue o orçamento do orientador. Se valer o limite de 15, a
redução é proporcional por fator 0,75.

---

## 5. Verificações aprovadas

- Referências cruzadas: 34 rótulos, nenhuma chamada sem destino, nenhum rótulo sem
  chamada.
- Citações: 28 chaves citadas, todas com entrada no `.bib`, nenhuma entrada órfã.
- Figuras: todas as sete presentes em `0-figuras/`.
- Redação: **zero travessões**; ausentes "através de", "determinante", "decisiva",
  "perfeita", "Registre-se", "merece registro", "custo marginal".
- 28 valores numéricos conferidos contra os artefatos de treinamento.
- Compilação do harness sem erros; restam avisos de `hbox` na tabela da literatura,
  que tem colunas estreitas.

---

## 6. Decisões de corte tomadas para caber no orçamento

A primeira compilação deu 22 páginas. Os cortes, em ordem de aplicação:

1. **Figura de comparação de modelos removida.** Duplicava a tabela de comparação,
   que traz seis colunas de métricas que a figura não mostra. O próprio orientador
   pediu para não repetir a tabela de métricas quando a figura já sintetiza.
2. **Parágrafo da inspeção cepstral retirado da Seção 5.1**, por ser
   interpretativo; o mecanismo é discutido na Seção 6.1.
3. **Conclusão condensada** de dois parágrafos de resultados para um, sem repetir
   linha por linha a tabela do sistema final.
4. **Seção 6.6 reduzida a um parágrafo**, e retirado o trecho sobre posicionamento
   do sensor, já coberto na Seção 6.1.
5. **Figuras reduzidas** em 12 %, e mais duas reduzidas adicionalmente, para que os
   floats empacotem com o texto em lugar de deixar meia página vazia.
6. **Limitações reescritas** com a mesma substância e redação mais enxuta.

---

## 7. Pendências

- confirmar se o limite do corpo é 15 ou 20 páginas;
- compilar no Overleaf com XeLaTeX e conferir a paginação real;
- preencher orientador, comissão de avaliação e data de aprovação em `dados.tex`;
- escrever os agradecimentos, hoje em arquivo vazio;
- refazer a figura dos graus de liberdade;
- decidir se a nomenclatura deve ser impressa; a chamada
  `\simboloseabreviacoes` está comentada na classe, e a classe não foi alterada.

O template íntegro foi preservado em
`Template_Monografia_TCC____Eng__MEC_UFRGS_ORIGINAL.tar.gz`, na raiz do
repositório, porque a pasta não estava sob controle de versão.
