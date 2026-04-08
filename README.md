# TCC---Gabriel-S-Mozel

# Predição de Falhas em Suspensão Veicular via Deep Learning (20 GL)

Este repositório contém o framework de simulação e análise desenvolvido para o meu Trabalho de Conclusão de Curso (TCC). O projeto integra **Dinâmica Veicular Avançada** com **Machine Learning** e **Big Data** para diagnosticar o nível de degradação estrutural em sistemas de suspensão.

## 📌 Visão Geral

O projeto utiliza um modelo híbrido de **20 Graus de Liberdade (GL)**, composto por:
* **Modelo de Veículo Completo (*Full Car* - 7 GL):** Representando os movimentos de translação vertical, arfagem (*pitch*) e rolagem (*roll*).
* **Modelo Biodinâmico (13 GL):** Representando a resposta vibracional de 12 segmentos do corpo humano mais o assento, baseado em *Liang & Chiang (2006)* e *Fedatto (2019)*.

O objetivo principal é avaliar e comparar a eficácia das redes neurais **NARX** (Nonlinear AutoRegressive with eXogenous inputs) e **LSTM** (Long Short-Term Memory) na identificação de falhas na suspensão dianteira esquerda, mesmo sob variabilidade de velocidade e tipos de pista.

## 📊 Plano de Experimentos (DoE)

A base de dados foi gerada via simulação numérica (Método de Newmark) totalizando **144 ensaios independentes** de 30 segundos cada:
* **Classes de Pista (ISO 8608):** A (Excelente), B (Boa), C (Regular) e D (Ruim).
* **Velocidades:** 20, 40, 60, 80, 100 e 120 km/h.
* **Níveis de Integridade (Saúde):** 100%, 90%, 80%, 70%, 60% e 50% de $K$ e $C$ nominais.

## 📂 Dicionário de Dados (`dataset_ML.parquet`)

| Variável | Unidade | Descrição |
| :--- | :---: | :--- |
| `sim_id` | - | ID único da simulação |
| `pista_cn` | - | Categoria da via (1:A a 4:D) - **Target Estágio 1** |
| `vel_kmh` | km/h | Velocidade do veículo |
| `deg_pct` | % | Saúde da suspensão - **Target Estágio 2** |
| `rms_acc_chassi_win` | m/s² | RMS da aceleração vertical da carroceria |
| `rms_acc_assento_win` | m/s² | RMS da aceleração na base do banco |
| `rms_acc_cerebro_win` | m/s² | RMS da aceleração na cabeça (Conforto Humano) |
| `peak_acc_assento` | m/s² | Aceleração máxima registrada na janela |
| `kurtosis_assento` | - | Curtose (indica picos de impacto) |
| `crest_assento` | - | Fator de Crista (Relação Pico/RMS) |

## 🛠️ Tecnologias e Ferramentas

* **MATLAB:** Implementação do modelo de 20 GL e integração de Newmark.
* **Python (PySpark/Pandas):** Treinamento das redes neurais e manipulação de Big Data.
* **Databricks:** Ambiente de processamento distribuído e armazenamento em nuvem.
* **Apache Parquet:** Formato de armazenamento colunar para alta performance.

## 🚀 Como Utilizar

1.  **MATLAB:** Execute o script `DoE_Simulacoes.m` para gerar as séries temporais e o dataset consolidado.
2.  **Cloud/Databricks:** Importe o arquivo `dataset_ML.parquet` gerado na pasta `/resultados`.
3.  **Python:** Utilize os notebooks de treinamento para realizar a classificação de pistas e a regressão do nível de falha.

---

**Autor:** Gabriel S. Mozel
**Local:** Porto Alegre, RS - Brasil
**Instituição:** UFRGS - Engenharia