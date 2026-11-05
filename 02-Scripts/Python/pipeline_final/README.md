# Pipeline final: da geração dos dados à classificação

Só o sistema final do TCC: um acelerômetro no assento, regressão logística para a
classe da via e regressão de Ridge para a saúde da suspensão, com a classe
**predita** entrando no segundo estágio. Não há variantes, comparações nem figuras.

A pasta roda **sozinha**: pode ser copiada para qualquer lugar, sem o resto do
repositório. Basta Python com os pacotes de `requirements.txt`. Todas as linhas de
código têm, à direita, um comentário dizendo o que fazem.

## Arquivos

| arquivo | o que faz | entra | sai |
|---|---|---|---|
| `0_gerar_campanha.py` | simula a campanha de treino e grava os atributos | `simulador.py` | `dados/mfcc_vcont/mfcc_seed*.csv` |
| `1_treinar.py` | treina os dois estágios e avalia no conjunto de teste | `dados/mfcc_vcont/mfcc_seed*.csv` | `modelo/` |
| `2_classificar.py` | dá a classe da via e a saúde de registros novos | CSV ou pasta com a aceleração do assento | resultado na tela e CSV por arquivo |
| `simulador.py` | modelo de 20 graus de liberdade e integração de Newmark (usado no passo 0) | classe da via, velocidade, saúde e semente | acelerações do chassi e do assento |
| `perfilestrada.py` | perfil de via da ISO 8608 sob os 4 pneus (usado pelo simulador) | classe e velocidade | deslocamentos da via |
| `mfcc.py` | extrai os atributos cepstrais (usado nos passos 0 e 2) | sinal e taxa de amostragem | 20 números por sinal |
| `dados/mfcc_vcont/` | os 30 CSVs da campanha, cópia dos versionados em `02-Scripts/Python/dados/mfcc_vcont` | — | 3,5 MB |
| `modelo/` | gerado pelo passo 1 | — | 5 pickles, `resultados.json`, `treino.log` |
| `requirements.txt` | pacotes necessários | — | — |

## Como rodar

```bash
cd pipeline_final
pip install -r requirements.txt     # só na primeira vez, fora do ambiente do repositório
python 0_gerar_campanha.py
python 1_treinar.py
python 2_classificar.py <arquivo.csv | pasta>
```

Dentro do repositório, use o ambiente da raiz: `../../../.venv/bin/python` no lugar de
`python`. Para testar o passo 2, há exemplos em
`02-Scripts/Python/6_diagnostico/pacote_banca/exemplos`.

O passo 0 pula as rodadas que já têm CSV. Como a pasta já traz os 30 CSVs, ele não
tem o que fazer e termina na hora. Para refazer a campanha do zero sem tocar nesses
arquivos, aponte `TCC_DADOS` para outra pasta nos passos 0 e 1:

```bash
TCC_DADOS=/tmp/dados python 0_gerar_campanha.py
TCC_DADOS=/tmp/dados python 1_treinar.py
```

Quando o alvo do passo 2 é uma pasta, o detalhamento por arquivo é gravado ao lado
dela, em `<pasta>_resposta_degradacao.csv`. Use `--saida ARQ.csv` para mudar o
destino e `--vel KMH` quando a velocidade não estiver no nome nem nas colunas.

## Passo 0: geração da campanha

- **Simulação:** o modelo de 20 graus de liberdade (`simulador.py`), integrado por
  Newmark com passo de 1 ms, roda 30 s sobre um perfil de via da ISO 8608
  (`perfilestrada.py`). A aceleração do assento e a do chassi saem a 1000 Hz.
- **Campanha C, com velocidades contínuas:** 30 rodadas (sementes de via 1000 a
  3900) × 4 classes de via × 6 velocidades × 6 níveis de saúde (100 a 50 %), total
  de 4.320 simulações. As velocidades de cada rodada são sorteadas entre 20 e
  120 km/h a partir da própria semente, o que dá 180 valores distintos.
- **Delineamento pareado:** as 6 saúdes de um mesmo par (via, velocidade) rodam
  sobre o mesmo perfil de via. Assim, o que muda entre elas é só a degradação.
- **Atributos:** cada linha do CSV é uma simulação, com os identificadores e 40
  atributos (20 do assento e 20 do chassi). O sistema final usa só os do assento;
  os do chassi ficam para manter o formato dos CSVs do projeto.
- **Custo:** cerca de 1,7 s por simulação, ou 2 h de CPU para as 30 rodadas,
  divididas entre os processos (cerca de 30 min com 4). Para usar outros números
  de rodadas e de processos: `0_gerar_campanha.py [n_rodadas] [n_processos]`.
- **Proteção:** rodadas cujo CSV já existe são puladas. Para regerar mesmo assim,
  use `--refazer`.

## Passo 1: treino

- **Dados:** os CSVs do passo 0.
- **Partição por semente de via:** 18 rodadas de treino (1000 a 2700), 6 de
  validação (2800 a 3300) e 6 de teste (3400 a 3900), com 2.592, 864 e 864
  simulações. Vias e velocidades do teste não aparecem no treino.
- **Estágio 1:** regressão logística sobre 22 entradas (20 atributos, velocidade e
  velocidade ao quadrado), que dá a classe da via.
- **Estágio 2:** Ridge sobre 26 entradas (as 22 mais a classe da via em
  um-de-quatro). O α sai de validação cruzada interna ao treino, na grade
  `logspace(-2, 3, 20)`, e resulta em 0,01. O treino usa a classe real; a
  avaliação usa a classe predita.
- **Log:** `modelo/treino.log` registra os dois modelos, com tipo e hiperparâmetros,
  o número de iterações da regressão logística, o α escolhido e as métricas de cada
  partição.

Resultado no teste, com 864 registros, igual à tabela do TCC:

| métrica | valor |
|---|---|
| classe da via, acurácia | 100 % |
| saúde, erro absoluto médio | 3,186 p.p. |
| saúde, coeficiente de determinação | 0,949 |
| saúde, ρ de Spearman | 0,979 |
| saúde em 6 faixas, acerto exato | 82,523 % |
| saúde em 6 faixas, dentro de ±1 faixa | 100 % |

## Passo 2: classificação

Aceita dois formatos de CSV, reconhecidos pelas colunas:

| formato | colunas | velocidade |
|---|---|---|
| celular | `time_s`, `seat_vertical_acceleration_m_s2` | no nome (`..._speed_<v>kmh.csv`) ou em `--vel` |
| TCC | `a8`, `vel_kmh`, `fs`; opcionais `a1`, `pista`, `deg_pct` | coluna `vel_kmh` |

- Registros em taxa diferente de 1000 Hz são reamostrados para 1000 Hz, a taxa do
  treino.
- A duração mínima é de 7,5 s, dois quadros de 5 s; o treino usou 30 s.
- A coluna `a1` (chassi) é ignorada. As colunas `pista` e `deg_pct` servem só para
  mostrar o erro e nunca entram no modelo. Cuidado: `deg_pct` guarda a **saúde**, e
  não a degradação.
- O programa avisa quando a velocidade está fora de 20,5 a 119,5 km/h, quando a
  confiança na classe da via fica abaixo de 90 % e quando a saúde sai de 45 a 105 %.
- O cabeçalho da saída identifica o modelo carregado: campanha, data do treino e
  tipo e parâmetros de cada estágio, lidos dos próprios arquivos de `modelo/`.
- Os arquivos de `modelo/` só carregam com segurança na versão do scikit-learn que
  os gravou (1.9.0). Com outra versão, rode o passo 1 antes: ele leva segundos.

## Conferência (19/10/2026)

Feita numa cópia da pasta fora do repositório, sem acesso a nenhum outro arquivo dele.

- **Simulador:** as matrizes M, K e C e as acelerações do `simulador.py` são idênticas,
  bit a bit, às do simulador do projeto.
- **Geração:** o passo 0 refez as rodadas 1000 e 1100, com 288 simulações. Os dois
  CSVs saíram idênticos byte a byte aos versionados em `02-Scripts/Python/dados/mfcc_vcont`.
  Com os 30 CSVs no lugar, ele pulou todas as rodadas sem alterar nada.
- **Treino:** `modelo/resultados.json` é idêntico, exceto pela data, ao da execução
  definitiva de 10/09/2026 (`03-QA/metricas/so_assento_mfcc_vcont.json`). Os pesos
  são idênticos aos de `modelos_treinados/so_assento_mfcc_vcont/`, com diferença zero
  em todos os parâmetros.
- **Classificação:** foram testados 24 registros dos exemplos do projeto
  (`6_diagnostico/pacote_banca/exemplos` e `6_diagnostico/exemplos`), nos formatos
  TCC e celular, a 1000, 500 e 200 Hz. O resultado é o mesmo do
  `diagnosticar.py --modelo final`, com diferença zero. Nos exemplos do
  `pacote_banca`, acertou 5 de 5 vias, com erro médio de 2,57 p.p., e no teste cego
  deu 59,4 %.

## Cópias e procedência

Para a pasta rodar sozinha, o simulador e os dados foram **copiados**, e não
importados do resto do repositório. Se o simulador do projeto for corrigido, ou a
campanha for refeita, as cópias daqui precisam acompanhar.

| arquivo | origem | o que mudou |
|---|---|---|
| `0_gerar_campanha.py` | `1_simulacao/gerar_campanha_vcont.py` e `2_atributos/gerar_dataset_mfcc.gerar` | só a campanha principal (sem `--offgrid`); usa o simulador e o extrator desta pasta; pula rodadas já geradas |
| `1_treinar.py` | `3_modelos/Pipeline_SoAssento.py`, rodado com `mfcc_vcont` | campanha e grade fixas; dados lidos desta pasta; modelos descritos no log; modelo e log gravados em `modelo/` |
| `2_classificar.py` | `6_diagnostico/exemplos/diagnosticar.py --modelo final` | sem o modelo genérico e sem a calibração; lê o modelo de `modelo/` e o descreve no cabeçalho |
| `simulador.py` | `1_simulacao/DoE_Simulacoes.py` (parâmetros e `build_matrices`) e `2_atributos/gerar_dataset_mfcc.simular` | só o que a campanha final usa; cálculos iguais e na mesma ordem |
| `perfilestrada.py` | `1_simulacao/perfilestrada.py` | nada no código |
| `mfcc.py` | `2_atributos/gerar_dataset_mfcc.py`, seção 0 e `mfcc_frames` | acrescenta a reamostragem para 1000 Hz do `diagnosticar.py` |
| `dados/mfcc_vcont/` | `02-Scripts/Python/dados/mfcc_vcont/` | nada |

Os originais continuam onde estavam, sem alteração. O modelo genérico, a referência
com dois sensores, a PINN, a LSTM, as comparações e as figuras ficam nas demais
pastas de `02-Scripts/Python`.
