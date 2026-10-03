# 03. Atributos e modelos

Condensa os antigos `04_metodologia_features.md`, `05_metodologia_modelos.md`,
`11_metodo_ridge.md` e `13_variante_so_assento.md`. Código: `02-Scripts/Python/2_atributos/`
e `02-Scripts/Python/3_modelos/`.

## 3.1 Atributos estatísticos de janela (primeira abordagem)

Calculados por `DoE_Simulacoes.run_doe` em janelas de 1 s com passo de 0,5 s (59 por
simulação): valor eficaz, pico, curtose não excedente (normal = 3, convenção do MATLAB), fator
de crista, transmissibilidade (eficaz do assento / eficaz do chassi) e pico relativo (pico do
assento / eficaz do chassi).

Resultado:

- **Via.** A classe é separável por amplitude, porque o eficaz do chassi dobra de uma classe
  para a seguinte.
- **Saúde.** Nenhum desses descritores, nem as razões adimensionais, recuperou a saúde: em
  módulo, a correlação com a saúde dentro de cada classe ficou abaixo de 0,15.
- **Estágio 1 só com razões adimensionais.** Uma versão que deu ao Estágio 1 apenas as razões
  colapsou para cerca de 25 % de acerto. Cada estágio precisa da representação da própria
  física: amplitude para a via, forma espectral para a saúde.

## 3.2 Coeficientes cepstrais em escala mel (MFCC)

Por quadro de 5 s com avanço de 2,5 s (11 quadros em 30 s, resolução de 0,2 Hz):

1. remoção da média e janela de Hann;
2. espectro de potência;
3. energia em *M* = 24 filtros triangulares em escala mel reescalada;
4. logaritmo e DCT-II, retendo *Q* = 10 coeficientes.

$$c_q = \sum_{m=1}^{M} \log(E_m + \varepsilon)\cos\!\left[\frac{\pi q (2m-1)}{2M}\right],\qquad q = 0,\dots,9$$

A escala mel padrão é quase linear abaixo de 1 kHz. Por isso o eixo de frequência é
multiplicado por 160 antes da conversão (50 Hz ↔ 8 kHz), o que dá um banco de filtros
aproximadamente log-espaçado na banda veicular de **0,5 a 50 Hz**. Abaixo de 0,5 Hz predominam
deriva e desvio de zero de um sensor real; acima de 50 Hz a dinâmica de interesse é
desprezível.

Agregação por simulação: média e desvio padrão de cada coeficiente ao longo dos quadros, o que
dá **20 atributos por sensor**. Num quadro de 5 s, o deslocamento total do modo 2 entre 100 e
50 % (0,24 Hz) é da ordem da resolução, e um degrau de 10 p.p. (0,03 a 0,07 Hz) fica abaixo
dela: o descritor acompanha a redistribuição de energia na banda, não o pico.

O logaritmo torna um ganho constante do sensor um deslocamento aditivo, que se concentra em
`c0`. É por isso que o Estágio 2 responde ao nível do sinal (cerca de 16 p.p./dB).

**MFCC genérico** (`2_atributos/mfcc_generico.py`): a mesma cadeia sobre a densidade espectral
de potência normalizada (Apêndice A do texto), o que torna os coeficientes comparáveis entre
taxas de amostragem distintas. Usado pelo modelo genérico e pelo `diagnosticar.py` dos
exemplos.

## 3.3 Arquitetura em cascata

| Configuração | Estágio 1 (classe de via) | Estágio 2 (saúde) |
|---|---|---|
| **Sistema final, só assento** | regressão logística sobre 20 MFCC do assento + *v* + *v*² (22 atributos) | Ridge (α = 0,01) sobre os mesmos 22 + classe predita em *one-hot* (26) |
| Referência, assento e chassi | a do sistema final (classe predita) ou classe informada | Ridge sobre 40 MFCC + *v* + *v*² + classe (46) |
| Primeira versão (até 09/09) | LSTM sobre 6 atributos de janela em sequência | Ridge sobre 46 atributos |

O Estágio 2 é treinado com a classe real e avaliado com a classe **predita** (cascata), como
em operação. Os atributos são padronizados com média e desvio do treino (*z*-score; MinMax
para [−1, 1] no NARX, como o `mapminmax` do MATLAB).

Ridge: minimiza ‖**y** − **Xβ**‖² + α‖**β**‖². A saída é contínua; quando uma classe é
necessária, arredonda-se para o nível mais próximo da grade. A formulação contínua aproveita a
ordem dos níveis e responde a níveis não vistos (Seção 4.6 de `04_resultados.md`).

## 3.4 Modelos avaliados

| Modelo | Script | Entrada | Pasta em `modelos_treinados/` |
|---|---|---|---|
| NARX (2 atrasos, tanh) | `NARX_Pipeline.py` | atributos de janela (abril) | `narx_*.pt`, `scaler_X.pkl`, `scaler_pista.pkl`, `scaler_y.pkl` |
| LSTM (2 camadas, 32 unidades, dropout 0,2) | `LSTM_Pipeline.py` | atributos de janela em sequência | `lstm_*.pt`, `scaler_*_lstm.pkl` |
| LSTM com perdas auxiliares (Ott et al., 2025) | `LSTM_PhysicsAux_Pipeline.py` | razões adimensionais | `physics_aux/` |
| Ridge classificadora, campanha B | `Degradacao_Classificador_Pipeline.py` | atributos de janela | `degradacao/` |
| PINN (encoder 64-32, cabeças de classe e física) | `PINN_Degradacao_Pipeline.py <dados>` | 40 MFCC + *v* + *v*² + via | `pinn_degradacao_<dados>/` |
| Ridge, dois sensores | `Regressao_Degradacao_Pipeline.py <dados>` | 46 atributos | `regressao_<dados>/` |
| **Cascata só assento** | `Pipeline_SoAssento.py <dados>` | 22 e 26 atributos | `so_assento_<dados>/` |
| Random Forest, regressão logística, PINN, Ridge (comparação) | `Comparacao_Modelos.py`, `comparacao_so_assento.py` | 46 ou 26 atributos | (não gravam modelos) |
| Modelo genérico | `treinar_generico.py` | MFCC genérico | `modelo_generico/` |
| Domínio do orientador | `dados_orientador/treinar_dominio_herbert.py` | MFCC | `modelo_dominio_herbert/` |

`<dados>` é a subpasta de `dados/`: `mfcc`, `mfcc_5pp`, `mfcc_5pp_f10`, `mfcc_5pp_f15` ou
`mfcc_vcont`. O sistema final é `so_assento_mfcc_vcont`, e a referência,
`regressao_mfcc_vcont`.

**Perda da PINN:** ℒ = ℒCE + λord·ℒord + λphys·ℒphys + λres·ℒres.

- **ℒord:** distância ordinal esperada, termos linear e quadrático normalizados por (K−1).
- **ℒphys:** erro da cabeça física, que estima √*s*.
- **ℒres:** coerência entre a saúde esperada pela distribuição de classes e a cabeça física.
- **Ajuste dos pesos:** os λ saem de uma varredura em duas etapas pelo F1 macro de validação.
  O ensaio de ablação compara CE puro, CE + ordinal e a PINN completa
  (`pinn_A_*`, `pinn_B_*`, `pinn_C_*`).

**Treinamento das redes:**

- **Otimização:** Adam (lr 10⁻³, decaimento 10⁻⁴), ReduceLROnPlateau, corte de gradiente em 1,0
  e lote de 64.
- **Épocas e parada:** até 400 épocas (PINN) ou 500 (LSTM, NARX), com parada antecipada pelo F1
  macro de validação.
- **Sementes:** 42, 43 e 44.

**Modelo genérico.**

- **Treino:** leituras com taxa de 150 a 1000 Hz, duração de 12 a 30 s e ruído branco de 0 a
  400 µg/√Hz, todos sorteados, e velocidades contínuas (`gerar_campanha_generica.py`).
- **Uso:** destina-se a hardware desconhecido. Sob ruído MEMS erra 2,4 a 2,9 p.p.; o sistema
  final, nas mesmas condições, erra 8,7 a 14,6 p.p.

## 3.5 Métricas

As métricas principais são:

- erro absoluto médio contínuo, em pontos percentuais (p.p.);
- coeficiente de determinação *R*²;
- correlação de Spearman.

Para leitura por faixas, a estimativa é discretizada em seis faixas de 10 p.p., que dão:

- acurácia exata;
- fração dentro de ±1 faixa;
- F1 macro;
- matriz de confusão.

O **sobreajuste** é o F1 macro de treino menos o de teste.

> Atenção ao ler as saídas: a linha de resumo de alguns pipelines imprime o erro **após** a
> discretização (por exemplo, 0,51 p.p. na comparação de modelos). O erro contínuo está em
> `resultados.json`, na chave `mae_continuo`.
