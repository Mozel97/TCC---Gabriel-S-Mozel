---
tipo: capitulo
capitulo: 7
fonte: 01-Documentacao/LaTeX/2-capitulos/07-conclusao.tex
aliases:
  - Conclusão
  - Capítulo 7
tags:
  - tcc/conclusao
---

> [!abstract] TCC, Capítulo 7
> **Conclusão**
> `2-capitulos/07-conclusao.tex`

## Resposta à pergunta

O trabalho investigou se o grau de degradação da suspensão de um veículo em movimento pode ser estimado a partir da vibração medida em um único ponto, no assento, sem conhecer a classe de rugosidade da via ([[Pergunta e objetivos]]). Nos cenários numéricos avaliados, a resposta é afirmativa.

## Números

| Resultado | Valor | Nota |
|---|---|---|
| Classe de via no teste | sem erros observados (99,91 % na validação cruzada agrupada) | [[5.2 Estagio 1 - classe de via]] |
| Saúde, erro absoluto médio | 3,19 p.p., $R^2$ = 0,949 | [[5.5 Sistema final]] |
| Estimativas a mais de uma faixa de 10 p.p. | nenhuma | [[5.5 Sistema final]] |
| Custo de dispensar o chassi | 0,93 p.p. | [[5.5 Sistema final]] |
| Níveis de saúde fora da grade | 3,00 p.p. | [[5.7 Saude fora da grade]] |
| Cadeia completa a partir do sinal bruto | 6,53 p.p.; 2,70 sem duas condições a 20 km/h | [[6.4 Cadeia completa]] |

## Contribuições

1. **Escala mel reescalada** para a banda veicular, sobre a qual um modelo linear estimou a saúde que os descritores estatísticos não permitiram estimar ([[3.5 MFCC]], [[5.3 Efeito da representacao]]).
2. **Delineamento de velocidades.** O desempenho medido sobre uma grade fixa de velocidades não se estende aos intervalos entre seus pontos ([[6.3 Implicacoes do delineamento]]).
3. **Formulação por regressão**, necessária para responder a níveis de degradação não vistos ([[5.7 Saude fora da grade]]).

## Limitações principais

- Dados exclusivamente de simulação, com um único veículo e um único ocupante, em trajetória retilínea e sobre via gaussiana.
- A degradação modelada reduz rigidez e amortecimento juntos; a perda isolada de amortecimento, falha própria do amortecedor, não é identificada.
- A estimativa depende do nível e da forma do sinal: do ganho e da fixação do sensor, do seu ruído, da rigidez dos pneus e da carga.
- Modelo linear, sem perda de contato do pneu, condição que a via D já viola em parte do tempo.

Detalhes em [[6.6 Limitacoes]].

## Aplicação

A arquitetura dispensa sensores dedicados no chassi ou na suspensão: requer apenas um acelerômetro rigidamente acoplado ao assento, como o de um telefone celular, e a velocidade. Foi organizada como pacote de software autocontido ([[A - Normalizacao do espectro e pacote]]). A conclusão vale no âmbito simulado: a transposição para campo depende de validação com veículo real, ocupantes de massas distintas e perfis de via medidos, e do tratamento da sensibilidade ao nível e à montagem do sensor ([[6.2 Alcance do descritor]]).

Os desdobramentos propostos estão em [[Trabalhos futuros]].

> [!warning] Apontamentos da banca
> Itens 16 (a conclusão não retoma os objetivos 1 e 3), 17 (frases sem base nos resultados, como a do celular e a do pacote) e 18 (a conclusão abre pela resposta em vez de seguir a ordem do trabalho). Ver [[Apontamentos da banca]].
