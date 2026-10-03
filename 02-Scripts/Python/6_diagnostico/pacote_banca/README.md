# Diagnóstico de degradação de suspensão por vibração — sistema final

Software que acompanha o TCC *Análise de vibrações utilizando machine learning
para detecção de degradação de suspensão veicular*, de Gabriel Silva Mozel.

Contém **apenas o modelo final**, o que venceu a comparação entre métodos, com
o mínimo necessário para executá-lo e conferi-lo.

---

## O que este software faz

Recebe um CSV com a **aceleração vertical do assento** de um veículo em
movimento e responde duas coisas:

1. a **classe de rugosidade da via** (A a D, pela ISO 8608);
2. a **saúde da suspensão dianteira esquerda**, em porcentagem, de onde sai a
   degradação como 100 menos esse valor.

Nenhuma das duas é informada ao modelo. A classe da via é predita no primeiro
estágio e alimenta o segundo. O sistema usa **um único acelerômetro**: a coluna
de aceleração do chassi, quando presente no arquivo, é ignorada.

---

## Como executar

Requer Python 3.10 ou superior.

```bash
pip install -r requirements.txt
python diagnosticar.py
```

O caminho do arquivo é informado **dentro do código**, não por linha de
comando. Abra `diagnosticar.py` e edite a variável no alto do arquivo:

```python
CAMINHO = "exemplos"                                  # pasta inteira
CAMINHO = "exemplos/ex3_pistaC_vel080_saude070.csv"   # um arquivo
CAMINHO = "/caminho/absoluto/ensaio.csv"              # fora do pacote
```

Para gravar um CSV com uma linha por arquivo diagnosticado, preencha
`SAIDA_CSV` no mesmo bloco.

### Conferir o pacote

```bash
python verificar.py
```

Roda três conferências e imprime o resultado de cada uma: que a predição em
numpy reproduz os objetos `scikit-learn` originais, que os exemplos dão erro
compatível com o conjunto de teste, e que as métricas gravadas são as citadas
no relatório.

---

## Formato do CSV de entrada

Uma linha por amostra, com cabeçalho:

| coluna | conteúdo | obrigatória |
|---|---|---|
| `a8` | aceleração vertical do assento, em m/s² | **sim** |
| `vel_kmh` | velocidade do veículo, em km/h | **sim** |
| `fs` | taxa de amostragem, em Hz | **sim** |
| `a1` | aceleração do chassi | não — não é usada pelo modelo final |
| `pista` | classe de via A a D, gabarito | não — só para calcular o erro |
| `deg_pct` | **saúde** da suspensão em %, gabarito | não — só para calcular o erro |

**Cuidado com o nome `deg_pct`.** A coluna guarda a **saúde** (50 a 100 %), não
a degradação. A degradação é 100 menos esse valor. O nome vem do formato de
intercâmbio original do projeto e foi preservado para não quebrar arquivos já
existentes.

`vel_kmh` e `fs` são lidas da primeira linha e valem para todo o registro.
Registros em taxa diferente de 1000 Hz são reamostrados para 1000 Hz, que é a
taxa do treinamento. A duração mínima é de 5 s, um quadro do extrator; o
treinamento usou 30 s, que é a duração recomendada.

---

## Exemplos fornecidos

Seis simulações em `exemplos/`, geradas com o simulador de 20 graus de
liberdade **após as correções de 10/09/2026** e com sementes de perfil de via
5001 a 5006, que **não** foram usadas no treinamento (1000 a 2700), na
validação (2800 a 3300) nem no teste (3400 a 3900). São, portanto, vias que o
modelo nunca viu.

| arquivo | via | velocidade | saúde real |
|---|---|---|---|
| `ex1_pistaA_vel035_saude100.csv` | A | 35 km/h | 100 % |
| `ex2_pistaB_vel062_saude090.csv` | B | 62 km/h | 90 % |
| `ex3_pistaC_vel080_saude070.csv` | C | 80 km/h | 70 % |
| `ex4_pistaD_vel105_saude050.csv` | D | 105 km/h | 50 % |
| `ex5_pistaB_vel095_saude080.csv` | B | 95 km/h | 80 % |
| `ex6_pistaC_vel048_cego.csv` | — | 48 km/h | **omitida: teste cego** |

O gabarito do teste cego está em `exemplos/_GABARITO_teste_cego.txt`, em
arquivo separado para quem quiser primeiro rodar às cegas.

Resultado obtido nesses exemplos: **5 de 5 classes de via corretas** e **erro
médio de 2,57 p.p.**, com máximo de 3,11 p.p. No teste cego, o sistema responde
59,4 % de saúde contra 60 % reais.

---

## Desempenho relatado no TCC

Conjunto de teste de **864 registros**, com perfis de via e velocidades
ausentes do treinamento:

| métrica | valor |
|---|---|
| classe de via, acurácia | 100,00 % (99,91 ± 0,15 % em validação cruzada por semente) |
| saúde, erro absoluto médio | **3,19 p.p.** |
| saúde, coeficiente de determinação | 0,949 |
| saúde, ρ de Spearman | 0,979 |
| saúde discretizada em 6 faixas, acerto exato | 82,52 % |
| saúde discretizada, dentro de ±1 faixa | 100,00 % |

Os mesmos números estão em `modelo/metricas_teste.json`, extraídos do
artefato de treinamento, e `verificar.py` confronta um com o outro.

---

## Estrutura do pacote

```
pacote_banca/
├── diagnosticar.py      ENTRADA PRINCIPAL. O caminho do CSV é editado aqui.
├── verificar.py         confere o pacote contra o relatório
├── leitura.py           leitura do CSV e reamostragem
├── mfcc.py              extração dos 20 atributos cepstrais
├── modelo_final.py      cascata de dois estágios, predição em numpy
├── requirements.txt
├── exemplos/            seis simulações, uma delas cega
└── modelo/
    ├── parametros.json          pesos usados na execução
    ├── metricas_teste.json      desempenho no conjunto de teste
    └── pickles_originais/       objetos scikit-learn do treinamento
```

### Por que os pesos estão em JSON, e não só nos pickles

Um pickle do `scikit-learn` só carrega com confiança na versão que o gravou.
Para que este pacote rode em qualquer máquina, os pesos foram exportados para
`modelo/parametros.json` e a predição foi reescrita em numpy: são uma
padronização, um produto matriz-vetor com softmax no primeiro estágio e um
produto escalar no segundo. Os pickles originais ficam em
`modelo/pickles_originais/` como procedência, e `verificar.py` confirma que os
dois caminhos dão o mesmo resultado — a diferença medida na saúde é zero, e na
confiança da classe é da ordem de 10⁻¹⁶, ruído de ponto flutuante.

---

## Como o modelo funciona

**Extração.** O sinal do assento é cortado em quadros de 5 s com 50 % de
sobreposição. De cada quadro saem 10 coeficientes cepstrais em escala mel,
adaptada à banda de 0,5 a 50 Hz da dinâmica veicular. Os atributos do registro
são a média e o desvio de cada coeficiente ao longo dos quadros: 20 números.

**Por que representação espectral.** A degradação reduz rigidez e amortecimento
da suspensão pelo mesmo fator, o que desloca a frequência natural do modo de
corpo (de cerca de 1,5 Hz com saúde 100 % para cerca de 1,06 Hz com 50 %) sem
alterar a amplitude total do sinal. Descritores de amplitude, como RMS e
curtose por janela, mostraram correlação de apenas |r| ≈ 0,15 com a saúde. O
efeito é espectral.

**Estágio 1.** Regressão logística multinomial sobre os 20 atributos mais a
velocidade e seu quadrado, 22 entradas, devolvendo a classe de via.

**Estágio 2.** Regressão de Ridge, com α = 0,01, sobre as 22 entradas mais a
codificação um-de-quatro da classe **predita**, 26 entradas, devolvendo a saúde
em porcentagem.

---

## Limitações

- **Todos os dados são de simulação numérica.** Não há ensaio em veículo real.
- O treinamento cobre **20,5 a 119,5 km/h** e **saúde de 50 a 100 %**. Fora
  dessas faixas o modelo extrapola, e o programa avisa quando isso ocorre.
- A degradação é modelada como **redução proporcional de rigidez e
  amortecimento** de um único canto da suspensão, o dianteiro esquerdo.
- O sinal de entrada é a aceleração **no assento**. Medição em outro ponto,
  como um celular no bolso do ocupante, não foi avaliada.
- A confiança da classe de via fica com frequência entre 75 e 90 %. Como cada
  1 % de erro na classe custa cerca de 1 p.p. na saúde, o programa sinaliza
  quando a confiança cai abaixo de 90 %.

---

## Procedência dos arquivos

| item | origem no repositório completo |
|---|---|
| pesos do modelo | `02-Scripts/Python/modelos_treinados/so_assento_mfcc_vcont/`, gerado em 10/09/2026 13:05 |
| extrator | `02-Scripts/Python/2_atributos/gerar_dataset_mfcc.py`, seções 0 e 1 |
| simulador dos exemplos | `02-Scripts/Python/1_simulacao/DoE_Simulacoes.py`, após as correções de 10/09/2026 |

As correções de 10/09/2026 no simulador foram duas, conferidas contra a base
validada em MATLAB: a matriz de rigidez `Kv`, que usava os coeficientes de
amortecimento `c3` e `c4` onde deveria usar as rigidezes `k3` e `k4`, e a massa
`m13`, de 62,697 para 32,697 kg. Simulações geradas antes dessa data são
incompatíveis com este modelo e não devem ser usadas como entrada.
