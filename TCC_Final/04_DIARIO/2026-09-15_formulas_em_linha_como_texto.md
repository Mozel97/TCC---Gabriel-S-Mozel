# 15/09/2026 (4) — Campos que sumiam do PDF: fórmulas em linha convertidas em texto

Apontamento da revisão: *"O texto ainda contém campos incompletos, como
intervalos de confiança ou símbolos que não aparecem na extração — conferir a
versão visual final do PDF e substituir todos os campos vazios antes da entrega."*

## Diagnóstico

Na tela, nada faltava: o intervalo "99,91 ± 0,15 %" aparece normalmente no PDF
(p. 42 conferida visualmente). Mas **todas as fórmulas em linha** (`$...$`) eram
desenhadas pelo MathJax como SVG, e SVG não é texto. Na extração, que é o que usam
a busca, a cópia, os leitores de acessibilidade e qualquer revisor automático, os
valores sumiam:

| onde | o texto extraído dizia |
|---|---|
| 5.2, 5.5.1, 6.4, B.7 | "a estimativa com intervalo de confiança é de %" |
| 4.2 | "18 para treinamento ( simulações), 6 para validação ( ) e 6 para teste ( )" |
| tabelas e texto | "R²", "ρ", "a₈", "Δt ≤ 0,88", "α = 0,01"… ausentes |

Eram 181 ocorrências (111 fórmulas distintas), mais duas em textos alternativos
de imagens.

## O que foi feito

As 181 fórmulas em linha foram convertidas em texto HTML comum, com Unicode e
`<i>`, `<sub>`, `<sup>`: "99,91 ± 0,15", "<i>R</i><sup>2</sup>",
"<i>ω</i><sub><i>n</i></sub>", "Δ<i>t</i> ≤ 0,88", "[<i>K</i>]{<i>φ</i>} =
<i>ω</i><sup>2</sup>[<i>M</i>]{<i>φ</i>}". A aparência é a mesma. As 26 equações
numeradas continuam como fórmula: visíveis no PDF, nativas no Word.

Cuidados na conversão:
- vírgula decimal (`0{,}01`, `0,25`) fica colada; vírgula seguida de espaço é
  separador e fica "1, 2, 3, 4" — do contrário "1,2,3,4" se leria como decimal;
- espaço depois de função ("arg max", "log 4");
- `\,` vira espaço inseparável ("14 400");
- blocos de código (com `$` de shell) não são tocados.

A lista completa das 111 conversões foi revisada antes de gravar.

## Verificação

| conferência | resultado |
|---|---|
| fórmulas em linha restantes no texto | 0 |
| equações numeradas intactas | 38 marcações `\[` |
| padrões de campo vazio no texto do novo PDF ("??", "( )", "de %", "= .", LaTeX cru) | 0 |
| "99,91 ± 0,15 %" no texto do PDF | 8 (as 4 menções no texto e 4 em tabelas) |
| p. 27 | "18 para treinamento (2592 simulações), 6 para validação (864) e 6 para teste (864)" |
| DOCX | os mesmos valores em texto; 78 objetos de equação nativos |
| inspeção visual | pp. 15, 27 e 33: índices, itálicos e letras gregas corretos |

O PDF passou de 85 para 86 páginas. Cópia anterior do HTML em
`LATEX_TCC/TCC_artefato_revisado.html.bak-antes-formulas-inline`. O artefato foi
republicado.

## Para não voltar

Fórmulas curtas no meio do texto devem ser escritas em texto (Unicode e
`<sub>`/`<sup>`), não em `$...$`. Se alguma for escrita em LaTeX, o conversor
`LATEX_TCC/formulas_inline_para_texto.py` refaz a conversão (sem `--aplicar`,
apenas lista).
