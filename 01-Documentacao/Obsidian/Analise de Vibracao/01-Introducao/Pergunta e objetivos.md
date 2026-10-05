---
tipo: secao
capitulo: 1
fonte: 01-Documentacao/LaTeX/2-capitulos/01-introducao.tex
aliases:
  - Pergunta de pesquisa
  - Objetivos
tags:
  - tcc/introducao
---

> [!abstract] TCC, Capítulo 1 (final)
> **Questão de pesquisa e objetivos**
> `2-capitulos/01-introducao.tex`, terceiro e quarto parágrafos

## Pergunta de pesquisa

É possível estimar o grau de degradação da suspensão de um veículo em movimento a partir da vibração medida em um único ponto, no assento do ocupante, sem conhecer a classe de rugosidade da via?

## Objetivo geral

Estimar o grau de degradação da suspensão dianteira esquerda a partir de um único acelerômetro no assento, sem conhecimento prévio da via.

## Objetivos específicos e onde cada um é cumprido

| Objetivo específico | Onde é cumprido |
|---|---|
| 1. Implementar o modelo de vinte graus de liberdade que gera os dados e verificar a sua conversão a partir do código de origem | [[3.1 Modelo de 20 GL]], [[4.1 Verificacao do simulador]], [[3.3 Integracao de Newmark]] |
| 2. Gerar o banco de simulações sobre perfis de via normalizados e extrair do sinal de aceleração os atributos candidatos | [[3.2 Perfil de via ISO 8608]], [[4.2 Geracao dos dados e delineamento]], [[4.3 Atributos, particao e validacao]], [[3.5 MFCC]] |
| 3. Treinar e comparar modelos de aprendizado de máquina de formulações distintas sobre os mesmos dados e a mesma partição | [[5.3 Efeito da representacao]], [[5.4 Comparacao entre modelos]], [[6.1 Desempenho da regressao regularizada]] |
| 4. Avaliar a estimativa da degradação em condições ausentes do treinamento | [[5.5 Sistema final]], [[5.7 Saude fora da grade]], [[5.8 Robustez e delineamento]], [[6.4 Cadeia completa]] |

## Resposta

Nos cenários numéricos avaliados, a resposta é afirmativa: 3,19 p.p. de erro absoluto médio com só o acelerômetro do assento, classe de via sem erros observados no teste (99,91 % na validação cruzada agrupada). A resposta e os seus limites estão em [[07-Conclusao]].

> [!warning] Apontamentos da banca
> Item 16 de [[Apontamentos da banca]]: a Conclusão não retoma os objetivos 1 e 3. A tabela acima mostra onde cada um é tratado no texto.
