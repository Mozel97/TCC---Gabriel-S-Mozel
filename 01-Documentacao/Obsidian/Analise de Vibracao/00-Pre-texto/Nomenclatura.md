---
tipo: pre-texto
fonte: 01-Documentacao/LaTeX/1-pre-texto/04-nomenclatura.tex
aliases:
  - Lista de símbolos
  - Símbolos
tags:
  - tcc/pre-texto
---

> [!abstract] TCC, pré-texto
> **Nomenclatura**
> `1-pre-texto/04-nomenclatura.tex` · 33 símbolos latinos e 6 gregos

Tabela gerada a partir das entradas `\newglossaryentry` do LaTeX, na ordem do campo `sort`. A unidade vem do campo `user1`.

## Símbolos latinos

| Símbolo              | Descrição                                                                       | Unidade              |
| -------------------- | ------------------------------------------------------------------------------- | -------------------- |
| $c_1$                | Coeficiente de amortecimento da suspensão dianteira esquerda                    | N s m⁻¹              |
| $c_{1,\mathrm{nom}}$ | Valor nominal de $c_1$, do componente novo                                      | N s m⁻¹              |
| $c_q$                | Coeficiente cepstral de ordem $q$                                               | adimensional         |
| $[C]$                | Matriz de amortecimento                                                         | N s m⁻¹, N m s rad⁻¹ |
| $E_m$                | Energia integrada no filtro mel de ordem $m$                                    | m² s⁻⁴               |
| $f$                  | Frequência temporal                                                             | Hz                   |
| $f_{\mathrm{roda}}$  | Frequência do modo de salto da roda degradada                                   | Hz                   |
| $\{F(t)\}$           | Vetor das forças aplicadas                                                      | N, N m               |
| $G_d(n)$             | Densidade espectral de potência do deslocamento vertical da via                 | m³                   |
| $G_d(n_0)$           | Valor de $G_d$ na frequência espacial de referência, que define a classe da via | m³                   |
| $k_1$                | Rigidez da mola da suspensão dianteira esquerda                                 | N m⁻¹                |
| $k_{1,\mathrm{nom}}$ | Valor nominal de $k_1$, do componente novo                                      | N m⁻¹                |
| $k_t$                | Rigidez vertical do pneu                                                        | N m⁻¹                |
| $[K]$                | Matriz de rigidez                                                               | N m⁻¹, N m rad⁻¹     |
| $m$                  | Ordem do filtro mel                                                             | adimensional         |
| $m_1$                | Massa não suspensa dianteira esquerda                                           | kg                   |
| $M$                  | Número de filtros do banco mel                                                  | adimensional         |
| $[M]$                | Matriz de massa                                                                 | kg, kg m²            |
| $n$                  | Frequência espacial do perfil da via                                            | ciclo m⁻¹            |
| $n_0$                | Frequência espacial de referência, igual a 0,1 ciclo por metro                  | ciclo m⁻¹            |
| $N$                  | Número de amostras do segmento de sinal                                         | adimensional         |
| $q$                  | Ordem do coeficiente cepstral                                                   | adimensional         |
| $\{q\}$              | Vetor dos graus de liberdade                                                    | m, rad               |
| $\{\dot{q}\}$        | Vetor das velocidades dos graus de liberdade                                    | m s⁻¹, rad s⁻¹       |
| $\{\ddot{q}\}$       | Vetor das acelerações dos graus de liberdade                                    | m s⁻², rad s⁻²       |
| $Q$                  | Número de coeficientes cepstrais retidos                                        | adimensional         |
| $R^2$                | Coeficiente de determinação                                                     | adimensional         |
| $s$                  | Saúde da suspensão, igual a 100 menos a degradação                              | \%                   |
| $t$                  | Tempo                                                                           | s                    |
| $v$                  | Velocidade longitudinal do veículo                                              | m s⁻¹                |
| $w$                  | Expoente de ondulação do perfil da via                                          | adimensional         |
| $X$                  | Matriz dos atributos de entrada da regressão de Ridge                           | adimensional         |
| $y$                  | Vetor das saídas de referência da regressão de Ridge                            | \%                   |

## Símbolos gregos

| Símbolo | Descrição | Unidade |
|---|---|---|
| $\alpha$ | Parâmetro de regularização da regressão de Ridge | adimensional |
| $\beta$ | Vetor dos coeficientes da regressão de Ridge | adimensional |
| $\varepsilon$ | Constante que evita o logaritmo de zero | m² s⁻⁴ |
| $\zeta$ | Razão de amortecimento modal | adimensional |
| $\{\varphi\}$ | Vetor modal | adimensional |
| $\omega$ | Frequência natural circular | rad s⁻¹ |

## Siglas usadas no texto

Desde 05/10, o TCC tem uma lista de siglas com oito entradas (F1, GL, ISO, LSTM, MFCC, NARX, PINN e p.p.), definidas com `\newacronym`. A tabela abaixo reúne as siglas que aparecem no texto, nas tabelas ou nas figuras; MEMS e RMS ainda não estão na lista do TCC.

| Sigla | Significado | Onde aparece |
|---|---|---|
| GL | graus de liberdade | Introdução, [[3.1 Modelo de 20 GL]], Tabela 2 |
| ISO | International Organization for Standardization | [[3.1 Modelo de 20 GL]], [[3.2 Perfil de via ISO 8608]] |
| MFCC | coeficientes cepstrais em escala mel (*mel-frequency cepstral coefficients*) | Tabelas 1 e 6, palavras-chave, [[3.5 MFCC]] |
| LSTM | rede de memória de longo e curto prazo (*long short-term memory*) | Tabelas 4 e 6, resumo |
| NARX | modelo autorregressivo não linear com entrada exógena | Tabela 4, resumo |
| PINN | rede neural informada pela física (*physics-informed neural network*) | Tabelas 5 e 6 |
| MEMS | sistema microeletromecânico, o tipo de acelerômetro dos telefones | [[5.8 Robustez e delineamento]], [[6.6 Limitacoes]] |
| F1 | média harmônica entre precisão e revocação; o F1 macro é a média entre as classes | [[4.4 Cascata e metricas]], Tabelas 4 e 5 |
| p.p. | pontos percentuais | tabelas do Capítulo 5 |
| RMS | valor eficaz (*root mean square*), só dentro da Figura 3 | [[5.1 Assinatura espectral]] |

> [!warning] Apontamentos da banca
> Item 29 de [[Apontamentos da banca]]: o mesmo símbolo para o coeficiente cepstral e para a sua ordem, siglas faltando (MEMS), "RMS" na figura e os símbolos $X$, $y$ e $\beta$ sem equação que os use. O item 21 pede os símbolos da Figura 1 ($a_1$, $a_8$, $m_a$, $m_c$, $k_a$, $c_a$) na nomenclatura.
