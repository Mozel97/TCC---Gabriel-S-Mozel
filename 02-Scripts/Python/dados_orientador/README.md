# Dados do orientador: conversão, diagnóstico e resultados

Análise do dataset do projeto MATLAB do orientador
(`02-Scripts/MATLAB/projeto_orientador/`). Os dados ficam em
`02-Scripts/Python/dados/orientador/`, fora do git: `dataset_original/` (840 CSVs),
`dataset_1/` e `dataset_2/` (enviados depois) e `convertido/` (saída de
`converter_herbert.py`).

## Scripts, na ordem de uso

Os desta pasta tratam só dos dados do orientador. Os que nasceram nesta análise, mas
servem ao trabalho todo, estão nas pastas de etapa.

| Arquivo | O que faz |
|---|---|
| `converter_herbert.py` | Converte os 840 CSVs dele para o formato de intercâmbio, **reamostrando para 1000 Hz** |
| `conversao_manual.py` | Conversão manual anterior, com caminhos fixos no fim do arquivo |
| `avaliar_herbert.py` | Roda o modelo só assento do TCC, sem retreinar, e reporta o erro contínuo |
| `experimento_controlado.py` | Separa as causas da divergência: passo de tempo × anomalia no `Kv` |
| `replicar_rf_professor.py` | Reproduz o Random Forest dele e compara cortes de validação |
| `gerar_campanha_herbert.py` | Gera treino na parametrização dele (`VELOCIDADES_PROF=1` usa as 15 velocidades exatas; `SAIDA_CAMP` muda a pasta de saída) |
| `treinar_dominio_herbert.py` | Retreina os dois estágios nessa campanha e avalia nos 840 arquivos |
| `../4_avaliacao/convergencia_dt.py` | Mostra que o passo dele não resolve o modo de 114 Hz do modelo biodinâmico |
| `../1_simulacao/gerar_campanha_generica.py` | Campanha de treino com aleatorização de domínio, só com dados deste trabalho |
| `../1_simulacao/gerar_campanha_vcont.py` | Campanha com velocidades sorteadas continuamente, sem grade |
| `../3_modelos/treinar_generico.py` | Ajusta a cadeia genérica e avalia nas duas frentes |
| `../6_diagnostico/responder_pasta.py` | Diagnostica um arquivo ou uma pasta inteira |
| `../4_avaliacao/testar_todos_modelos.py` | Roda todos os modelos disponíveis e gera relatório comparativo |
| `../3_modelos/comparacao_so_assento.py` | Compara a configuração de sensor único com a de dois sensores |
| `../../../03-QA/verificacao/conferir_base.py` | Confere os 60 escalares e a `Kv` contra o `Carro_biod.m` validado |
| `../3_modelos/reconstruir_chassi.py` | Estima o sinal do chassi a partir do assento |
| `../1_simulacao/regerar_tudo.py` | Orquestra a regeração das campanhas C, DEF, G, B e A |
| `../4_avaliacao/linhas_de_base.py` | Linhas de base triviais, teste de permutação e validação cruzada por semente (k = 5) |
| `../5_figuras/figuras_fundamentacao.py` | Figuras de convergência, invariância e varredura de velocidade. A varredura usa registros de **30 s** desde 14/09; com 20 s o sistema final erra 33 p.p. a 20 km/h só pela duração |
| `../7_documento/exportar_documento.py` | Exporta o relatório longo em PDF e em DOCX a partir do HTML |

Saídas: modelos em `modelos_treinados/modelo_generico/` e
`modelos_treinados/modelo_dominio_herbert/`; predições e relatórios em
`03-QA/metricas/orientador/`; logs das campanhas em `03-QA/logs/campanhas/`. O texto
abaixo é o registro da análise feita em 09 e 10/09/2026.

## As três divergências que quebravam a inferência

1. **Taxa de amostragem variável.** Ele usa `dt = 1/(10*v*nmax)`, logo `fs = 25*v[m/s]`
   (139 a 833 Hz), contra 1000 Hz fixos no treino. Como `mfcc_frames` aplica FFT não
   normalizada, o quadro de 5 s muda de tamanho e o coeficiente `c0` desloca ~−13.
   O coeficiente da Ridge sobre `c0` vale ~+373 → erro da ordem de 10³ p.p.
   **Corrigido por reamostragem polifásica para 1000 Hz.**

2. **Anomalia no `Kv`.** A linha 2 da submatriz de rigidez usa `c3*w`/`c4*w` no
   Python deste projeto, onde o MATLAB — e o código do professor — usam `k3*w`/`k4*w`.
   É divergência **introduzida pela conversão**, não herdada do modelo original.
   Custa ~15 % de amplitude no assento sob condições idênticas.

3. **Passo de tempo insuficiente.** O critério dele dimensiona o passo pela banda da
   **excitação da via**, não pelos modos do sistema. O GL 19 responde a 114 Hz; a
   21,8 km/h o passo dá **1,33 pontos por período** desse modo. Newmark é
   incondicionalmente estável, então nada diverge: o modo é amortecido e distorcido
   numericamente, e a distorção chega ao assento pelo acoplamento `k9`/`c9`.
   O erro colapsa acima de ~2,8 pontos por período.

## Por que o resultado dele dá 100 %

`cfg.roadSeed = 1` é fixo para todo o dataset, e `phase = 2*pi*rand(nls,2)` é sorteado
igual em toda chamada. Para uma mesma velocidade, as 4 classes ISO diferem **apenas
pela amplitude** — razão de RMS exatamente 2,000000 entre classes vizinhas. Como
`computeMfccFeatures.m` divide o sinal pelo pico, as quatro viram **o mesmo sinal**
(diferença relativa 0,000000 %).

Logo o dataset tem 840 arquivos mas **210 sinais únicos, cada um em 4 cópias**. O
sorteio por arquivo colocou uma cópia idêntica de **252 das 252** amostras de
validação dentro do treino.

| avaliação | acurácia |
|---|---|
| como está no código dele (por arquivo, com duplicatas) | 100,00 % |
| sinais únicos, velocidades inéditas | **7,62 %** (acaso 7,14 %) |

Há ainda dois defeitos menores: o `cvpartition` estratificado é calculado e
**descartado** por um `randperm` logo abaixo (daí suportes de 13 a 23 por classe onde
o estratificado daria 18), e os fatores 0,586063 e 0,589758 colidem na pasta
`damage_41pct_factor_0p59`, onde 60 simulações foram sobrescritas e perdidas.

## Modelo generico — o que se entrega

`modelo_generico/`, treinado **exclusivamente com simulacoes deste trabalho**.
Nenhum dado do professor entra no ajuste; os 840 arquivos dele sao teste externo.

Tres mudancas, todas voltadas a operar num veiculo real:

1. **Atributos invariantes a aquisicao** (`mfcc_generico.py`). A FFT passa a ser
   escalada para densidade espectral de potencia e a energia de banda integrada
   em `df`. O `c0` deixa de depender da taxa de amostragem: varia 0,04 unidade
   entre 160 e 832 Hz, contra 16 no extrator antigo.
2. **`Kv` corrigido** — `k3*w`/`k4*w`, como no MATLAB de referencia.
3. **Aleatorizacao de dominio**: de cada simulacao saem 5 leituras com taxa
   (150-1000 Hz), duracao (12-30 s) e ruido MEMS (0-400 ug/raizHz) sorteados;
   as velocidades tambem sao sorteadas (72 valores em 20-120 km/h em vez de 6
   fixos). A simulacao continua a 1000 Hz, que resolve todos os modos — a taxa
   e aplicada por reamostragem, que e o que hardware faz.

### Resultados nos 840 arquivos do professor

| modelo | treino | todas | >= 45 km/h | via | rho |
|---|---|---|---|---|---|
| do TCC, sem reamostrar | dados do TCC | 757,31 p.p. | — | — | — |
| do TCC, reamostrado | dados do TCC | 42,81 p.p. | 27,83 p.p. | 84,40 % | — |
| ajustado ao dominio dele | parametrizacao dele | 3,96 p.p. | 3,57 p.p. | 100 % | 0,9705 |
| **generico** | **so dados do TCC** | **3,60 p.p.** | **2,94 p.p.** | **100 %** | **0,9847** |

O generico **supera** o que foi ajustado a parametrizacao do professor, sem ter
visto um unico arquivo dele. Faixa predita 54,0 a 100,0 % — satura sozinha no
limite fisico. Teste interno, em perfis de via ineditos: 3,91 p.p.

O que cada peca compra, medido:

| variante | dados do professor (>= 45 km/h) | via |
|---|---|---|
| so leitura limpa de 1000 Hz | 3,87 p.p. | 100 % |
| com aleatorizacao de dominio | **2,94 p.p.** | 100 % |

### Vies residual e calibracao

O modelo comprime a escala em ~6 %: `real = 1,0629*predito - 8,535`. Resta um
erro de 3,52 p.p. na resposta agregada por pasta, quase todo sistematico.
Com uma reta ajustada em pastas de referencia (validado deixando cada pasta de
fora do ajuste):

| pastas de referencia | erro |
|---|---|
| nenhuma | 3,52 p.p. |
| 2 | 1,70 p.p. |
| 3 | 1,36 p.p. |
| 4 | 1,23 p.p. |
| todas menos a respondida | **0,92 p.p.** (pior 2,20) |

Calibrar um instrumento com padroes conhecidos e procedimento normal — nao e
ajuste ao conjunto de teste, desde que as referencias sejam distintas do caso
respondido.

### Como responder uma simulacao

    python responder_pasta.py <arquivo.csv ou pasta>
    python responder_pasta.py <pasta> --calibrar 1.0629,-8.535
    python responder_pasta.py <pasta> --modelo dominio     # o ajustado a ele

Por padrao usa o modelo generico e descarta arquivos abaixo de 45 km/h.
Nao ha mais necessidade de reamostrar: o extrator e invariante.
