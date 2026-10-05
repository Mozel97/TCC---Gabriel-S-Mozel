---
tipo: apendice
apendice: C
fonte: 01-Documentacao/LaTeX/3-pos-texto/02-apendices.tex
rotulo: ap:campanhas
doc: 01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md
aliases:
  - Apêndice C
  - Campanhas de simulação
  - Tabela C.1
tags:
  - tcc/apendice
---

> [!abstract] TCC, Apêndice C
> **Campanhas de simulação**
> `3-pos-texto/02-apendices.tex` · Tabela C.1

As letras identificam lotes de simulação e não se confundem com as classes de rugosidade: toda campanha cobre as quatro classes de via em partes iguais.

### Tabela C.1

| Campanha | O que a define | Simulações por classe de via |
|---|---|---|
| [[Campanha A\|A]] | fase variável: cada simulação tem a sua própria realização de perfil; 11 sementes; grade de saúde de 10 p.p. e seis velocidades fixas | 396 |
| [[Campanha B\|B]] | fase fixa: os seis níveis de saúde de um mesmo par de via e velocidade compartilham a realização de perfil; 1 semente | 36 |
| [[Campanha C\|C]] | coeficientes cepstrais, sem gravação do sinal bruto; 30 sementes; grade de saúde de 10 p.p. e seis velocidades fixas | 1 080 |
| [[Campanha C vcont\|C, velocidades contínuas]] | a C refeita com seis velocidades por semente sorteadas entre 20 e 120 km/h (180 valores distintos); base do sistema final | 1 080 |
| [[Campanha D\|D]] | grade de saúde de 5 p.p. (11 níveis); 30 sementes; seis velocidades fixas; quadro de 5 s | 1 980 |
| [[Campanhas E e F\|E e F]] | as mesmas simulações da D, com os coeficientes extraídos em quadros de 10 s (E) e de 15 s (F) | as da D |
| [[Campanha G\|G (teste fora da grade)]] | saúde de 55, 63, 73, 81, 88 e 95 %, níveis ausentes do treino; 3 sementes; seis velocidades fixas | 108 |
| [[Campanha G vcont\|G, velocidades contínuas]] | a G refeita com velocidades sorteadas | 108 |

Nota do TCC: o banco principal de 14 400 simulações reúne as campanhas A, B, C, D e G; E e F não acrescentam simulações, e as versões com velocidades contínuas foram geradas depois.

## Visão por propriedades

![[Campanhas.base]]

## Ligações

- Texto que cita a tabela: [[4.2 Geracao dos dados e delineamento]]
- Conjuntos simulados fora das campanhas: [[Ensaios complementares]]

> [!warning] Apontamentos da banca
> Item 12: a campanha fatorial de 484 simulações não está na Tabela C.1. Item 35: falta dizer o papel da A e o que a B validou, e a D entra na conta sem ser reportada.
