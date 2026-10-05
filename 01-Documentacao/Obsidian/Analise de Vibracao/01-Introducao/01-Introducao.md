---
tipo: capitulo
capitulo: 1
fonte: 01-Documentacao/LaTeX/2-capitulos/01-introducao.tex
aliases:
  - Introdução
  - Capítulo 1
tags:
  - tcc/introducao
---

> [!abstract] TCC, Capítulo 1
> **Introdução**
> `2-capitulos/01-introducao.tex` · uma página

## Conteúdo

- **Base numérica.** O trabalho analisa a vibração de um sistema multicorpos de 20 graus de liberdade: um veículo completo (*full car*) acoplado a um modelo biomecânico do ocupante ([[2019 - Fedatto - Dinamica Vertical de Veiculos com Modelos Biodinamicos|Fedatto, 2019]]). O primeiro parágrafo foi escrito pelo autor e está marcado no `.tex` como trecho preservado.
- **Problema.** Molas e amortecedores perdem desempenho de forma gradual e silenciosa. A troca, decidida por quilometragem ou por inspeção subjetiva, ora descarta componentes ainda operacionais, ora mantém em serviço conjuntos comprometidos, com efeito sobre a dirigibilidade e a estabilidade ([[2006 - Guba - Impact of Worn Shocks on Vehicle Handling|Guba et al., 2006]]; [[2013 - Beduk - Effects of Damper Failure on Vehicle Stability|Bedük et al., 2013]]). Um indicador quantitativo obtido durante o uso serviria à manutenção preditiva.
- **Oportunidade.** O monitoramento de condição por vibração é prática consolidada na indústria ([[2006 - Jardine - Machinery Diagnostics and Prognostics|Jardine, Lin e Banjevic, 2006]]; [[2023 - Surucu - Condition Monitoring Using Machine Learning|Surucu, Gadsden e Yawney, 2023]]), e telefones celulares têm acelerômetros com taxas de amostragem da ordem de 100 Hz ou mais.
- **Lacuna.** Os trabalhos de diagnóstico de suspensão usam, em sua maioria, os sensores do próprio veículo, junto às rodas ou ao chassi, e classificam o amortecedor em categorias discretas. Em operação, a classe de via varia e não é conhecida de antemão.
- **Escopo.** O trabalho é numérico: todos os dados vêm de simulação, sem aquisição em veículo. A degradação é um defeito idealizado, a perda simultânea de rigidez e de amortecimento de um único canto ([[3.4 Degradacao e assinatura espectral|Seção 3.4]]). O desgaste isolado de amortecedor não é identificado ([[6.2 Alcance do descritor|Seção 6.2]]).

A pergunta de pesquisa e os objetivos estão em [[Pergunta e objetivos]].

## Ligações

- Referências citadas no capítulo: [[2019 - Fedatto - Dinamica Vertical de Veiculos com Modelos Biodinamicos|Fedatto (2019)]], [[2006 - Guba - Impact of Worn Shocks on Vehicle Handling|Guba et al. (2006)]], [[2013 - Beduk - Effects of Damper Failure on Vehicle Stability|Bedük et al. (2013)]], [[2006 - Jardine - Machinery Diagnostics and Prognostics|Jardine, Lin e Banjevic (2006)]], [[2023 - Surucu - Condition Monitoring Using Machine Learning|Surucu, Gadsden e Yawney (2023)]].
- Capítulo seguinte: [[02-Revisao Bibliografica]].
- No repositório: `01-Documentacao/Markdown/metodo/06_contexto_e_referencias.md`, Seção 6.1.

> [!warning] Apontamentos da banca
> Itens 9 (objetivo antes da revisão), 11 (motivação sem a origem do tema) e os três primeiros "trechos com cara de IA" da revisão de 04/10, todos no 1º e no 2º parágrafos. O item 3 (título "INTRODUÇÃO2222") já está corrigido no `.tex`. Ver [[Apontamentos da banca]].
