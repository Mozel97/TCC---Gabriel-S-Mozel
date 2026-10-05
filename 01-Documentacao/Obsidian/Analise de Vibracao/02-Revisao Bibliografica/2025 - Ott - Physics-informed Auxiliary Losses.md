---
tipo: referencia
chave: ott2025
autores: "Ott, L.; Schels, J.; Unterreiner, M.; Edelmann, J.; Plöchl, M."
ano: 2025
titulo: "Physics-informed Auxiliary Losses for Learning Generalisable Diagnostic Models for Suspension Dampers"
veiculo: "2025 IEEE Intelligent Vehicles Symposium (IV)"
doi: "10.1109/IV64158.2025.11097637"
tema: "Diagnóstico de suspensão"
citada_em:
  - "2.2"
  - "2.3"
  - "3.6"
  - "6.2"
  - "6.5"
pdf: "01-Documentacao/Referencias/artigos/Base - 2025 Ott PI Auxiliary_Losses_for_Learning_Generalisable_Diagnostic_Models_for_Suspension_Dampers-1.pdf"
aliases:
  - ott2025
  - "Ott et al. (2025)"
tags:
  - referencia
---

> [!quote] Ott et al. (2025)
> Ott, L.; Schels, J.; Unterreiner, M.; Edelmann, J.; Plöchl, M. **Physics-informed Auxiliary Losses for Learning Generalisable Diagnostic Models for Suspension Dampers**. In: *2025 IEEE Intelligent Vehicles Symposium (IV)*. Cluj-Napoca, Romênia, 2025. p. 1875-1882. DOI: 10.1109/IV64158.2025.11097637.

## Resumo

(a preencher)

PDF: `01-Documentacao/Referencias/artigos/Base - 2025 Ott PI Auxiliary_Losses_for_Learning_Generalisable_Diagnostic_Models_for_Suspension_Dampers-1.pdf` (cópia local, fora do git)

---

## Como o TCC usa

- [[02-Revisao Bibliografica#2.2 Diagnóstico de suspensões e de amortecedores|Seção 2.2]]: [[2024 - Ott - Simulating Effects of Damper Degradation|Ott et al. (2024)]] simulam o efeito da degradação de amortecedores sobre sinais de sensores do veículo, e [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]] usam esse conhecimento para acrescentar perdas auxiliares informadas pela física a um classificador do estado do amortecedor, alimentado pela velocidade das rodas e testado em veículo real.
- [[02-Revisao Bibliografica#2.3 Descritores cepstrais e modelos de aprendizado|Seção 2.3]]: As alternativas avaliadas na Seção [[05-Resultados|5]] incluem redes recorrentes ([[1997 - Hochreiter - Long Short-Term Memory|Hochreiter e Schmidhuber, 1997]]), modelos autorregressivos não lineares ([[1985 - Leontaritis - Input-output Models for Non-linear Systems|Leontaritis e Billings, 1985]]) e aprendizado informado pela física ([[2019 - Raissi - Physics-informed Neural Networks|Raissi, Perdikaris e Karniadakis, 2019]]; [[2021 - Karniadakis - Physics-informed Machine Learning|Karniadakis et al., 2021]]), com perdas auxiliares ([[2023 - Sheth - Auxiliary Losses for Concept-based Models|Sheth e Ebrahimi Kahou, 2023]]) como em [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]].
- [[02-Revisao Bibliografica#Tabela 1|Tabela 1]]: linha da Tabela 1. Sinal de entrada: velocidade das rodas; representação: espectro e perdas físicas; saída: estado do amortecedor; diferença em relação a este trabalho: classes discretas.
- [[3.6 Modelos avaliados|Seção 3.6]]: Foram ainda avaliados o Random Forest ([[2009 - Hastie - Elements of Statistical Learning|Hastie, Tibshirani e Friedman, 2009]]), nas formulações de classificação e de regressão, a rede de memória de longo e curto prazo ([[1997 - Hochreiter - Long Short-Term Memory|Hochreiter e Schmidhuber, 1997]]), o modelo autorregressivo não linear com entrada exógena ([[1985 - Leontaritis - Input-output Models for Non-linear Systems|Leontaritis e Billings, 1985]]) e uma rede informada pela física ([[2019 - Raissi - Physics-informed Neural Networks|Raissi, Perdikaris e Karniadakis, 2019]]; [[2021 - Karniadakis - Physics-informed Machine Learning|Karniadakis et al., 2021]]) que, inspirada em [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]], penaliza estimativas incompatíveis com a relação esperada entre saúde e frequência.
- [[6.2 Alcance do descritor|Seção 6.2]]: O descritor responde, portanto, principalmente à perda de rigidez, e o sistema não deve ser apresentado como detector de amortecedor desgastado, defeito de natureza dissipativa como o diagnosticado por [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]].
- [[6.5 Comparacao com a literatura|Seção 6.5]]: A comparação direta com a Tabela [[02-Revisao Bibliografica#Tabela 1|1]] é limitada: [[2020 - Zehelein - Diagnosing Automotive Damper Defects|Zehelein, Hemmert-Pottmann e Lienkamp (2020)]] e [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]] classificam o estado do amortecedor em categorias discretas, e [[2022 - Baicoianu - Condition Monitoring of Vehicle Suspension|Băicoianu, Stănoiu e Velea (2022)]] constroem um modelo substituto, de modo que nenhum reporta erro na unidade estimada aqui.
- [[6.5 Comparacao com a literatura|Seção 6.5]]: Além disso, [[2025 - Ott - Physics-informed Auxiliary Losses|Ott et al. (2025)]] validam o diagnóstico em veículo real, o que este trabalho não faz.

Tema: Diagnóstico de suspensão. Lista por tema em [[02-Revisao Bibliografica]].
