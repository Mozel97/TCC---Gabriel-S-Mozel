---
tipo: referencia
chave: folz2021
autores: "Folz, K. J."
ano: 2021
titulo: "Aprendizado de máquina para detecção de anomalias em máquinas rotativas por sinais de vibração"
veiculo: "Trabalho de Conclusão de Curso (Engenharia Mecânica), Universidade Federal do Rio Grande do Sul"
tema: "Monitoramento de condição"
citada_em:
  - "2.1"
  - "2.3"
pdf: "01-Documentacao/Referencias/artigos/Herbert/2021 - Klaus Jürgen - Aprendizado de máquina para detecção de anomalias em máquinas rotativas por sinais de vibração.pdf"
aliases:
  - folz2021
  - "Folz (2021)"
tags:
  - referencia
---

> [!quote] Folz (2021)
> Folz, K. J. **Aprendizado de máquina para detecção de anomalias em máquinas rotativas por sinais de vibração**. Trabalho de Conclusão de Curso (Engenharia Mecânica), Universidade Federal do Rio Grande do Sul, Porto Alegre, 2021. Orientador: Herbert Martins Gomes.

## Resumo

> A manutenção de máquinas requer o contínuo aperfeiçoamento de técnicas e equipamentos para o monitoramento de parâmetros de funcionamento dos equipamentos. Os ganhos financeiros em evitar problemas catastróficos e em cascata em plantas industriais devido às falhas supera, em muito, gastos com monitoramento investimentos em novas tecnologias. Em máquinas rotativas, a vibração é um dos parâmetros mais investigados, visto que a ele está geralmente associado desbalanceamentos, desalinhamentos, defeitos em mancais e rolamentos. O uso de técnicas de aprendizado de máquina vem se tornando uma área de intensa pesquisa, muito em parte do relativo sucesso destas metodologias na classificação de defeitos, prognósticos de tempo de vida útil, além da possibilidade de tratamento online e em tempo real do monitoramento de máquinas. Este trabalho propõe a análise de técnicas existentes de aprendizado de máquinas para a classificação de defeitos em máquinas baseando-se em medidas de sinais de vibração e sinal sonoro do motor tomadas em pontos estratégicos das máquinas monitoradas. Prevê-se a construção de ferramentas que poderão prever e classificar defeitos em máquinas com acurácia e eficiência.
>
> Palavras-chave: aprendizado de máquina; vibração; diagnóstico de falhas; manutenção preditiva.

**Objetivo (trecho do trabalho, Seção 1.2).** Com os dados de vibração da Machinery Fault Database (MAFAULDA, 2014), do Laboratório de Sinais, Multimídia e Telecomunicações da UFRJ, desenvolver em Python um modelo de classificação de falhas em máquinas rotativas, comparando Máquinas de Vetores de Suporte (SVM) e Floresta Aleatória (Random Forest) treinadas sobre os coeficientes cepstrais em escala mel. Os coeficientes vêm de dois acelerômetros de 3 canais instalados em um rolamento do eixo de um motor de ¼ CV. Métricas: curva ROC, acurácia média, F1 e matriz de confusão.

*Texto trazido do cofre antigo (2024).*

PDF: `01-Documentacao/Referencias/artigos/Herbert/2021 - Klaus Jürgen - Aprendizado de máquina para detecção de anomalias em máquinas rotativas por sinais de vibração.pdf` (cópia local, fora do git)

---

## Como o TCC usa

- [[02-Revisao Bibliografica#2.1 Monitoramento de condição por vibração|Seção 2.1]]: No grupo de pesquisa deste trabalho, [[2021 - Menegazzo - Deteccao de Falhas por Analise Sonora|Menegazzo (2021)]] classifica anomalias de um componente industrial a partir de gravações sonoras, e [[2021 - Folz - Aprendizado de Maquina para Deteccao de Anomalias|Folz (2021)]], defeitos de máquinas rotativas a partir de vibração e de som.
- [[02-Revisao Bibliografica#Tabela 1|Tabela 1]]: linha da Tabela 1. Sinal de entrada: vibração e som de rotativas; representação: MFCC; saída: classe de defeito; diferença em relação a este trabalho: pontos fixos na máquina.

Tema: Monitoramento de condição. Lista por tema em [[02-Revisao Bibliografica]].
