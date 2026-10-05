---
tipo: indice
fonte: 01-Documentacao/LaTeX/main.tex
aliases:
  - Início
  - Mapa do TCC
tags:
  - tcc/indice
---

> [!info] TCC de Gabriel Silva Mozel · Engenharia Mecânica · UFRGS · 2026
> **Análise de vibrações utilizando machine learning para detecção de degradação de suspensão veicular**
> *Vibration analysis using machine learning for the detection of vehicle suspension degradation*
> Disciplina ENG03131 · Área de concentração: Mecânica dos Sólidos

Este cofre documenta o TCC em LaTeX (`01-Documentacao/LaTeX/`): uma pasta por capítulo, uma nota por seção, com as figuras, tabelas, equações e referências de cada uma e o arquivo do repositório de onde sai cada número. O texto do TCC continua sendo a fonte. As notas resumem e ligam, e nada aqui altera o LaTeX.

## Pergunta e resposta

**Pergunta de pesquisa:** é possível estimar o grau de degradação da suspensão de um veículo em movimento a partir da vibração medida em um único ponto, no assento do ocupante, sem conhecer a classe de rugosidade da via?

**Resposta, nos cenários numéricos avaliados:** sim. O sinal do assento, descrito por coeficientes cepstrais em escala mel de 0,5 a 50 Hz, passa por uma cascata: regressão logística para a classe de via e regressão de Ridge para a saúde, condicionada à classe predita. Detalhes em [[Pergunta e objetivos]] e [[07-Conclusao]].

## Números principais

Teste de 864 simulações com perfis e velocidades ausentes do treino.

| Resultado | Valor | Nota |
|---|---|---|
| Erro absoluto médio da saúde, só assento | 3,19 p.p. | [[5.5 Sistema final]] |
| Erro absoluto médio, assento e chassi (referência) | 2,26 p.p. | [[5.5 Sistema final]] |
| Coeficiente de determinação, só assento | 0,949 | [[5.5 Sistema final]] |
| Acerto da classe de via | 100 % no teste; 99,91 ± 0,15 % na validação cruzada | [[5.2 Estagio 1 - classe de via]] |
| Saúde fora da grade de treino | 3,00 p.p. | [[5.7 Saude fora da grade]] |
| Cadeia completa a partir do sinal bruto | 6,53 p.p.; 2,70 sem duas condições a 20 km/h | [[6.4 Cadeia completa]] |

Limites principais em [[6.6 Limitacoes]]: só simulação, não detecta amortecedor gasto isoladamente e depende do nível, do ruído e da fixação do sensor.

## Mapa do cofre

| Pasta | Conteúdo | No LaTeX |
|---|---|---|
| `00-Pre-texto` | [[Resumo e Abstract]], [[Nomenclatura]] | `1-pre-texto/` |
| `01-Introducao` | [[01-Introducao]], [[Pergunta e objetivos]] | `2-capitulos/01-introducao.tex` |
| `02-Revisao Bibliografica` | [[02-Revisao Bibliografica]] e uma nota por referência (31) | `02-revisao-bibliografica.tex`, `01-referencias.bib` |
| `03-Fundamentacao Teorica` | [[03-Fundamentacao Teorica]], seções 3.1 a 3.6 e os modelos | `03-fundamentacao.tex` |
| `04-Metodologia` | [[04-Metodologia]], seções 4.1 a 4.4 | `04-metodologia.tex` |
| `05-Resultados` | [[05-Resultados]], seções 5.1 a 5.8 | `05-resultados.tex` |
| `06-Discussoes` | [[06-Discussoes]], seções 6.1 a 6.6 | `06-discussoes.tex` |
| `07-Conclusao` | [[07-Conclusao]], [[Trabalhos futuros]] | `07-conclusao.tex` |
| `08-Apendices` | [[A - Normalizacao do espectro e pacote]], [[B - Parametros de referencia]], [[C - Campanhas de simulacao]] | `3-pos-texto/02-apendices.tex` |
| `09-Defesa` | [[Sabatina]], [[Apontamentos da banca]] | fora do LaTeX |
| `X-Agenda` | notas diárias e [[Linha do tempo]] | fora do LaTeX |
| `Y-Modelos` | modelos de nota e [[Convencoes]] | fora do LaTeX |
| `Z-Banco de Dados` | campanhas de simulação e as figuras | `0-figuras/`, Tabela C.1 |

## Figuras, tabelas e equações

| Item do PDF | Nota |
|---|---|
| Figura 1, modelo de 20 GL | [[3.1 Modelo de 20 GL]] |
| Figura 2, cálculo dos coeficientes cepstrais | [[3.5 MFCC]] |
| Figura 3, espectro do assento | [[5.1 Assinatura espectral]] |
| Figuras 4 e 5, cascata e matriz do Estágio 2 | [[5.5 Sistema final]] |
| Figura 6, saúde fora da grade | [[5.7 Saude fora da grade]] |
| Figura 7, varredura de velocidade | [[5.8 Robustez e delineamento]] |
| Tabela 1, literatura | [[02-Revisao Bibliografica]] |
| Tabela 2, modos que mais se deslocam | [[3.4 Degradacao e assinatura espectral]] |
| Tabela 3, Estágio 1 | [[5.2 Estagio 1 - classe de via]] |
| Tabela 4, representação do sinal | [[5.3 Efeito da representacao]] |
| Tabelas 5 e 6, comparação entre modelos | [[5.4 Comparacao entre modelos]] |
| Tabela 7, sistema final e referência | [[5.5 Sistema final]] |
| Tabela 8, linhas de base | [[5.6 Linhas de base e validacao cruzada]] |
| Tabela C.1, campanhas | [[C - Campanhas de simulacao]] |
| Equação 1, movimento | [[3.1 Modelo de 20 GL]] |
| Equação 2, densidade espectral da via | [[3.2 Perfil de via ISO 8608]] |
| Equações 3 a 5, degradação e modos | [[3.4 Degradacao e assinatura espectral]] |
| Equação 6, coeficientes cepstrais | [[3.5 MFCC]] |

## Fora do cofre

- Texto e PDF: `01-Documentacao/LaTeX/` (`TCC_Gabriel_Mozel.pdf`).
- Documentação técnica: `01-Documentacao/Markdown/metodo/` (6 documentos) e o diário em `01-Documentacao/Markdown/diario/`.
- Números: `03-QA/metricas/`. Código: `02-Scripts/`. Visão geral: `README.md` da raiz.
