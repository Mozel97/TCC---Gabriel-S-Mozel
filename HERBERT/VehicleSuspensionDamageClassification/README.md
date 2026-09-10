# Classificação de danos na suspensão — veículo de 20 GDL

Este projeto integra o modelo vertical veicular/biodinâmico de 20 graus de
liberdade de `Dynamic Vehicle and biodynamic` ao pipeline MFCC + Random Forest
de `CM-master - Mod`. Os dois projetos originais permanecem inalterados.

## O que é gerado

O script de geração executa todas as combinações de:

- velocidades: 20, 30, ..., 100 km/h;
- pistas ISO 8608: A, B, C e D;
- fatores simultâneos de rigidez `k1` e amortecimento `c1` da suspensão
  dianteira esquerda: 1.0, 0.9, 0.8, 0.7, 0.6 e 0.5.

São 216 simulações. Cada CSV contém `time_s` e
`seat_vertical_acceleration_m_s2`. A pasta saudável (`factor_1p0`) é mantida
como referência, enquanto as outras cinco pastas são as classes usadas pelo
classificador:

```text
dataset/
  healthy_factor_1p0/
  damage_10pct_factor_0p9/
  damage_20pct_factor_0p8/
  damage_30pct_factor_0p7/
  damage_40pct_factor_0p6/
  damage_50pct_factor_0p5/
  manifest.csv
```

Cada classe tem 36 sinais (9 velocidades × 4 pistas). O perfil aleatório é
reprodutível e emparelhado entre fatores, permitindo comparar condições de
dano sob a mesma realização de pista.

## Requisitos

- MATLAB R2023b ou compatível;
- Audio Toolbox (`mfcc`);
- Statistics and Machine Learning Toolbox (`TreeBagger`, `cvpartition`);
- Signal Processing Toolbox (`hamming`).

## Uso

Abra esta pasta no MATLAB e execute, nesta ordem:

```matlab
main_generate_dataset
main_train_validate
```

O primeiro script pode demorar porque resolve 216 análises de 20 GDL. O
segundo lê apenas as cinco classes de dano, extrai MFCCs, faz uma divisão
estratificada 80/20 e treina 100 árvores. A semente é fixa para
reprodutibilidade.

Resultados são gravados em `results/`:

- `trained_random_forest.mat`;
- `validation_results.mat`;
- `validation_predictions.csv`;
- `metrics_per_class.csv` (precisão, revocação e F1 por classe);
- `confusion_matrix.csv` e `confusion_matrix.png`;

A acurácia global também é exibida no Command Window.

## Organização do código

- `main_generate_dataset.m`: entrada para simulação e criação dos CSVs;
- `main_train_validate.m`: entrada para treinamento e validação;
- `src/simulateVehicle20DOF.m`: matrizes e integração Newmark do modelo original;
- `src/generateRoadProfile.m`: equações de `perfilestrada.m`, sem gráficos;
- `src/computeMfccFeatures.m`: adaptação de `computeFeatures.m` para aceleração;
- `src/trainValidateClassifier.m`: classificação multiclasse e métricas;
- `src/readAccelerationCsv.m`: leitura e validação dos CSVs.

## Decisões de adaptação

O GDL 8 continua sendo o assento, como no arquivo original. O método de
Newmark, parâmetros físicos e formulação ISO 8608 foram preservados. Para
execução em lote, gráficos, animação, transmissibilidade e pós-processamento
ISO 2631 do script original foram retirados do caminho de simulação.

O classificador original achatava a matriz MFCC inteira, exigindo sinais com
o mesmo comprimento e taxa de amostragem. Aqui cada sinal produz um vetor de
dimensão fixa com média e desvio-padrão dos MFCCs e de suas diferenças
temporais. Isso mantém MFCC + Random Forest e permite comparar CSVs cuja taxa
de amostragem muda com a velocidade.

Para alterar parâmetros, edite `src/defaultConfiguration.m`.

