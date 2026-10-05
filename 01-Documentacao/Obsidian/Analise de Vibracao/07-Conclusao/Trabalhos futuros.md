---
tipo: secao
capitulo: 7
fonte: 01-Documentacao/LaTeX/2-capitulos/07-conclusao.tex
aliases:
  - Desdobramentos
  - Trabalhos futuros
tags:
  - tcc/conclusao
---

> [!abstract] TCC, Capítulo 7 (último parágrafo)
> **Desdobramentos propostos**
> `2-capitulos/07-conclusao.tex`

## Os cinco desdobramentos do TCC

| Desdobramento | Limitação que responde |
|---|---|
| Validação experimental, com acelerômetro de referência e telefone celular em paralelo | só simulação ([[6.6 Limitacoes]], item 1) |
| Degradação independente de rigidez e de amortecimento, incluindo o desgaste isolado de amortecedor | [[6.2 Alcance do descritor]] |
| Tratamento da dependência ao nível de energia | ganho, pneu, carga e ocupante ([[6.2 Alcance do descritor]]) |
| Uso do giroscópio do telefone para descartar trechos com curva ou frenagem | trajetória retilínea ([[6.6 Limitacoes]], item 7) |
| Extensão a múltiplos cantos de suspensão | um único canto ([[6.6 Limitacoes]], item 2) |

## Ideias do plano de ação de 15/09 (fora do texto do TCC)

O plano de ação da sabatina simulada lista testes curtos que atacam as mesmas limitações. Estado registrado em 15/09:

- Estágio 2 sem `c0` e `c1`, só com a forma do espectro: medir o custo em erro e o ganho em robustez a ganho, pneu, carga e via intermediária. Era o de maior valor por minuto (cerca de 30 min).
- Campanha com rugosidade contínua entre as classes e Estágio 1 por regressão de $\log G_d(n_0)$.
- Mediana em vez de média na agregação dos quadros, contra eventos como buracos.
- Calibração do ganho do sensor pela gravidade, com o aparelho em seis posições estáticas.
- Variante genérica com ocupante, pneu, carga, ganho e montagem do sensor sorteados.
- Cenário "só chassi", com o telefone num suporte.

Lista completa e estado em [[Sabatina]].
