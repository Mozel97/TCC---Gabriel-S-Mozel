---
tipo: defesa
fonte: 03-QA/revisoes/2026-10-04_revisao_banca_modelo_V8.md
aliases:
  - Revisão de banca
  - Checklist da banca
tags:
  - defesa
---

> [!info] Fora do LaTeX
> Os 47 apontamentos da revisão de banca de 04/10/2026, feita sobre o PDF gerado em 04/10 às 00:30 e conferida contra o modelo oficial do DEMEC (V8). O texto completo de cada item, com a regra e o que fazer, está em `03-QA/revisoes/2026-10-04_revisao_banca_modelo_V8.md`. Este cofre não altera o LaTeX: a lista serve para acompanhar as correções.

> [!note] Estado conferido nos fontes em 05/10/2026, às 23h50
> Os itens marcados como **conferido** foram verificados diretamente nos `.tex`, `.cls` e `.bib`, só por leitura. Os demais pedem leitura do PDF ou decisão de texto e estão como **conferir**. Resolvidos até agora: 3, 7 e 8. O item 29 está em parte.

## Pré-texto e capa

- [ ] **1. Folha de aprovação com sobras do modelo** (obrigatório). "Prof. ou Profa. [preencher]" em amarelo para o orientador e a banca; "Orientador(a):" no layout. Fazer: preencher em `dados.tex` e corrigir `config/layout-aprovacao.tex`. *Conferido: em aberto.*
- [ ] **2. Título duplicado na capa** (obrigatório). `config/layout-capa.tex`, linha 19, imprime o título curto logo depois do título. *Conferido: em aberto.*
- [ ] **4. Data com dia, gerada na compilação** (obrigatório). `\date{\today}` em `dados.tex`; o modelo pede "Porto Alegre, mês de ano". *Conferido: em aberto.*
- [ ] **5. Página de catalogação com a instrução e a ficha-exemplo** (obrigatório). Gerar a ficha no SBUFRGS e passar em `\fichacatalografica{}`. *Conferido: em aberto (campo vazio).*
- [ ] **6. Referência antes do Resumo e do Abstract fora do modelo** (obrigatório). Título sem negrito e "Projeto de Trabalho de Conclusão" no lugar de "Monografia de Trabalho de Conclusão do Curso". Fazer em `config/layout-referencias.tex`. *Conferido: em aberto.*
- [ ] **13. Resumo sem conclusão qualitativa** (obrigatório). Trocar a última frase pela conclusão: viável em simulação, com acelerômetro rígido no assento, sem identificar perda isolada de amortecimento. Ver [[Resumo e Abstract]]. *Conferir.*
- [ ] **14. Resumo e Abstract com frases que o texto não sustenta** (estilo). *Conferir.*
- [ ] **31. Agradecimentos ausentes** (recomendado). `1-pre-texto/01-agradecimentos.tex`. *Conferido: em aberto (só o comentário do modelo).*
- [ ] **40. Título do trabalho** (estilo). Sugestão da revisão: "Estimativa da degradação da suspensão veicular a partir da vibração no assento por aprendizado de máquina". *Conferir.*
- [ ] **44. Abstract com quatro diferenças pequenas** (estilo). *Conferir.*
- [ ] **45. Nome do autor, número de páginas e espaço na referência** (estilo). Decidir com o orientador se o número de páginas é o do corpo ou o total. *Conferir.*

## Estrutura e conteúdo

- [ ] **9. Objetivo antes da revisão, revisão fora da Introdução** (obrigatório). Sugestão: revisão como seção da Introdução e objetivos depois da Tabela 1. Ver [[01-Introducao]], [[02-Revisao Bibliografica]]. *Conferir.*
- [ ] **10. Revisão sem "como foi feito" e sem "o que concluiu"** (obrigatório). Uma oração por trabalho com o resultado principal. Ver as notas de referência em `02-Revisao Bibliografica`. *Conferir.*
- [ ] **11. Motivação sem o que levou ao tema** (obrigatório). Origem do tema: a linha do grupo (Menegazzo, 2021; Folz, 2021) ou a base de Fedatto (2019). *Conferir.*
- [ ] **12. Métodos descritos só nos resultados e nas discussões** (obrigatório). A campanha fatorial de 484 simulações e os outros ensaios não estão na Seção 4.2 nem na Tabela C.1; a Figura 4 deveria estar em 4.4. Ver [[Ensaios complementares]], [[4.2 Geracao dos dados e delineamento]]. *Conferir.*
- [ ] **15. Comparação com LSTM e NARX não equivalente; Tabela 4 com o simulador antigo** (estilo). Ver [[5.3 Efeito da representacao]]. *Conferir.*
- [ ] **16. Conclusão não retoma os objetivos 1 e 3** (obrigatório). Ver [[Pergunta e objetivos]]. *Conferir.*
- [ ] **17. Conclusão sem base nos resultados** (obrigatório). A frase do celular e a do pacote de software. Ver [[07-Conclusao]]. *Conferir.*
- [ ] **18. Conclusão começa pelo mais importante** (obrigatório). O modelo pede seguir a ordem do trabalho e fechar com a resposta. *Conferir.*
- [ ] **26. Fundamentação repete a revisão** (obrigatório). Deixar os métodos só em 3.6 e cortar de 2.3. Ver [[3.6 Modelos avaliados]]. *Conferir.*
- [ ] **27. Apêndice B não é citado e não traz os parâmetros** (obrigatório). Os valores estão em [[B - Parametros de referencia]]. *Conferir.*
- [ ] **33. Resultados não começam pelo óbvio** (recomendado). Abrir o Capítulo 5 pelas linhas de base e dizer logo qual delineamento cada tabela usa. Ver [[05-Resultados]]. *Conferir.*
- [ ] **34. Contradição na Seção 5.6** (estilo). 3,29 contra 3,21 dá 0,08 p.p., abaixo do limite de 0,1 p.p. que a frase seguinte declara não interpretável. Ver [[5.6 Linhas de base e validacao cruzada]]. *Conferir.*
- [ ] **35. Campanhas mal explicadas** (estilo). Papel da A, o que a B validou, a D sem resultado. Ver [[C - Campanhas de simulacao]]. *Conferir.*
- [ ] **36. Parâmetros e hiperparâmetros fora do texto** (estilo). Só $\alpha = 0{,}01$ aparece, dentro da Figura 4. As configurações estão nas notas de `03-Fundamentacao Teorica/Modelos`. *Conferir.*
- [ ] **37. Figura 3 e Tabela 2 não batem à primeira vista** (estilo). Pico em 1,8 Hz contra modo 2 em 1,60 Hz. Ver [[5.1 Assinatura espectral]]. *Conferir.*
- [ ] **38. Variações da Tabela 2 contra os valores impressos** (estilo). Vêm dos valores com mais casas (1,964 → 1,911 Hz dá −2,7 %). Ver [[3.4 Degradacao e assinatura espectral]]. *Conferir.*
- [ ] **39. "Erro" com dois sentidos na Seção 5.4** (estilo). A coluna da Tabela 5 é o erro após a discretização. Ver [[5.4 Comparacao entre modelos]]. *Conferir.*

## Figuras e tabelas

- [x] **7. Legenda acima das figuras** (obrigatório). *Conferido: corrigido; nas sete figuras, a legenda agora vem depois do `\includegraphics`.*
- [ ] **19. Figura 7 aparece antes de ser citada** (obrigatório). Ver [[5.8 Robustez e delineamento]]. *Conferir no PDF.*
- [ ] **20. Figura 2 sem discussão** (obrigatório). Por que a maior diferença aparece em 4,3 Hz e o que a queda de $c_0$ significa. Ver [[3.5 MFCC]]. *Conferir.*
- [ ] **21. Figuras e legendas sem o significado dos símbolos** (obrigatório). Figura 1: $a_1$, $a_8$, $m_{20}$, $m_a$, $m_c$, $k_a$, $c_a$, $m_2$. Ver [[3.1 Modelo de 20 GL]]. *Conferir.*
- [ ] **30. Tabelas em 10 pt** (obrigatório). Se o orientador cobrar 12 pt, o texto passa de 15 páginas. *Conferir com o orientador.*
- [ ] **32. Resultados mais em tabela que em gráfico** (recomendado). Tabelas 6 e 8 caberiam em barras; a Tabela 3 cabe numa frase. *Conferir.*
- [ ] **41. Tabelas 1 e 2 com espaçamento ruim; legenda da Tabela 1** (estilo). *Conferir no PDF.*
- [ ] **42. Letra pequena nas figuras** (estilo). Figuras 5, 7, 6 e 1. *Conferir no PDF.*
- [ ] **43. Tabela 7 e Figura 5 caem dentro da Seção 5.6** (estilo). *Conferir no PDF.*

## Equações, unidades e nomenclatura

- [x] **8. Equações sem a descrição dos termos com unidade** (obrigatório). *Conferido: corrigido; as seis equações têm agora "sendo ..." com as unidades.*
- [ ] **28. Unidades fora do SI** (obrigatório). Velocidade em km/h e ruído em µg/√Hz. *Conferir com o orientador.*
- [ ] **29. Nomenclatura com símbolo de dois significados e siglas faltando** (obrigatório). *Conferido: em parte. A lista de siglas agora existe (F1, GL, ISO, LSTM, MFCC, NARX, PINN, p.p.), mas falta MEMS, e $c_q$ e $q$ ainda usam a mesma letra.* Ver [[Nomenclatura]].
- [ ] **47. Números das fórmulas em outra fonte** (estilo). Latin Modern ao lado de Times. *Conferido: em aberto (sem `\setmathrm` no `.cls`).*

## Referências

- [ ] **22. Citações com três autores sem et al.** (obrigatório). Opção `abnt-etal-cite=2` no `abntex2cite`. *Conferido: em aberto.*
- [ ] **23. Periódico e livro em itálico, não em negrito** (obrigatório). Opção `abnt-emphasize=bf`. *Conferido: em aberto.*
- [ ] **24. Entradas fora do padrão ABNT** (obrigatório). Folz (2021) e Menegazzo (2021) saem como dissertação, com o mês solto. *Conferir.*
- [ ] **25. Sumário sem REFERÊNCIAS** (obrigatório). *Conferido: em aberto (nenhum `\addcontentsline` antes de `\bibliography`).*
- [ ] **46. Nomes próprios em minúscula e sobrenome errado** (estilo). Proteger `{NumPy}`, `{PyTorch}`, `{SciPy}` e `{Ebrahimi Kahou}` no `.bib`. *Conferido: em aberto.*

## Título do capítulo

- [x] **3. Capítulo 1 com o título "INTRODUÇÃO2222"** (estilo). *Conferido: corrigido no `.tex`. O PDF versionado de 04/10 ainda mostra o erro; some na próxima compilação.*

## Outras partes da revisão

- **Trechos com "cara de IA"** (Seção 3 da revisão): começam pela abertura da Introdução. Ver [[01-Introducao]].
- **O que ficou sem conferir** (Seção 5): ficha catalográfica, nomes da banca, dados de Fedatto (2019) e de eventos de quatro referências, parâmetros do modelo e hiperparâmetros.
- Preparação para as perguntas orais: [[Sabatina]].
