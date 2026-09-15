# 06_EXEMPLOS — Como diagnosticar uma suspensão, com as saídas esperadas

Seis exemplos prontos para rodar. Cada um traz a saída que você deve obter, para
conferir se o ambiente está certo e para entender o que o sistema responde.

As entradas foram geradas pelo **simulador corrigido** (Kv e m13 conferidos
contra `Carro_biod.m`), com sementes de via a partir de 910 001 — disjuntas de
qualquer campanha de treino. `python gerar_exemplos.py` as regera bit a bit.

---

## Antes de começar

Use o ambiente do projeto:

```bash
cd TCC_Final/06_EXEMPLOS
../../Python/.venv/bin/python diagnosticar.py --help
```

Ou crie um ambiente novo com `pip install -r ../01_CODIGO/requirements.txt`.
O `diagnosticar.py` não depende de `Python/`: lê o simulador e o extrator de
`../01_CODIGO/` e os modelos de `../03_RESULTADOS/modelos_treinados/`, então roda
de qualquer diretório.

## Rodar tudo de uma vez

```bash
bash rodar_exemplos.sh
```

Grava as saídas completas em `_saidas_exemplos.txt`.

---

## Os exemplos

| # | Pasta | O que ensina | Gabarito | Resposta |
|---|---|---|---|---|
| 1 | `ex1_arquivo_unico/` | diagnosticar um registro | 85 % | 84,0 % |
| 2 | `ex2_pasta_veiculo/` | agregar vários registros; calibrar | 70 % | 73,9 % → 70,0 % calibrado |
| 3 | `ex3_celular_ruidoso/` | por que usar o modelo genérico | 85 % | genérico 84,9 %; final 73,3 % ± 47 |
| 4 | `ex4_formato_tcc/` | formato de intercâmbio e teste cego | 60 % e ? | 61,9 % e 84,5 % |
| 5 | `ex5_teste_cego/` | aplicar sem saber a resposta | no fim deste arquivo | 66,9 % |
| 6 | — | gerar o espectro de qualquer condição | — | figura |

### Exemplo 1 — um arquivo

Um registro de 30 s a 1000 Hz, via B, 70 km/h, saúde 85 %.

```
$ python diagnosticar.py ex1_arquivo_unico/seat_accel_road_B_speed_7.000000e+01kmh.csv
modelo: generico   (03_RESULTADOS/modelos_treinados/modelo_generico)

seat_accel_road_B_speed_7.000000e+01kmh.csv
  formato celular | fs 1000,0 Hz | 30,0 s | 70,0 km/h
  via predita : B   (confianca 96,4 %)   gabarito B
  SAUDE       : 84,0 %   ->   DEGRADACAO 16,0 %
```

A velocidade vem do nome (`speed_7.000000e+01kmh`) e a classe da via é
**predita** — a letra `B` do nome serve só para mostrar o gabarito. Com
`--modelo final` a resposta é 84,4 %, com confiança de 83,4 % na via e o aviso
`classe da via incerta`.

### Exemplo 2 — uma pasta com vários registros do mesmo veículo

Seis registros de 30 s, vias A a D, 55 a 116 km/h, saúde 70 %. O nome da pasta
(`damage_30pct_factor_0p70`) informa o gabarito.

```
$ python diagnosticar.py ex2_pasta_veiculo/damage_30pct_factor_0p70
...
==================================================================
  6 registros | vias preditas: A=1, B=2, C=2, D=1
  SAUDE MEDIA : 73,9 %   (desvio 4,59, IC 95 % da media 70,2 a 77,6 %)
  DEGRADACAO  : 26,1 %
  gabarito    : 70,0 % em 6 de 6 registros   (predito nesses 73,9 %; erro da media 3,90 p.p.; erro medio por registro 4,21 p.p.)
==================================================================
```

Registros isolados erram de 0,2 a 9,9 p.p.; a média dos seis erra 3,9. O viés é
sempre para cima nesta faixa — o modelo comprime a escala em direção ao centro
do intervalo (ver a Seção 5.4.2 do relatório). Uma reta de calibração o remove:

```
$ python diagnosticar.py ex2_pasta_veiculo/damage_30pct_factor_0p70 --calibrar 1.0629,-8.535
...
  SAUDE MEDIA : 70,0 %   (desvio 4,88, IC 95 % da media 66,1 a 73,9 %)
  gabarito    : 70,0 % em 6 de 6 registros   (predito nesses 70,0 %; erro da media 0,02 p.p.; ...)
```

> Esta reta foi ajustada nas simulações externas do professor (Seção 5.8 do
> relatório). Aqui ela acerta por coincidência de faixa; num veículo real,
> ajuste a sua com dois ou três casos de referência conhecidos.

A resposta por arquivo fica em `ex2_pasta_veiculo/damage_30pct_factor_0p70_resposta_degradacao.csv`,
**ao lado** da pasta, para não se misturar às entradas.

### Exemplo 3 — o celular: 200 Hz, 20 s, ruído de 300 µg/√Hz

Quatro registros como os de um telefone: taxa baixa, registro curto e ruído de
sensor. Saúde 85 %.

```
$ python diagnosticar.py ex3_celular_ruidoso/damage_15pct_factor_0p85
  SAUDE MEDIA : 84,9 %   (desvio 6,01, IC 95 % da media 79,0 a 90,8 %)
  gabarito    : 85,0 % em 4 de 4 registros   (predito nesses 84,9 %; erro da media 0,09 p.p.; erro medio por registro 4,33 p.p.)

$ python diagnosticar.py ex3_celular_ruidoso/damage_15pct_factor_0p85 --modelo final
  SAUDE MEDIA : 73,3 %   (desvio 47,19, IC 95 % da media 27,0 a 119,5 %)
  gabarito    : 85,0 % em 4 de 4 registros   (predito nesses 73,3 %; erro da media 11,73 p.p.; erro medio por registro 29,42 p.p.)
```

O modelo final desaba — um dos registros sai com 2,7 % de saúde e via errada.
**Não é a taxa de amostragem**: a 200 Hz sem ruído ele erra 1,64 p.p., o mesmo
que a 1000 Hz. **É o ruído**, que ele nunca viu no treino:

| taxa | ruído [µg/√Hz] | sistema final | genérico |
|---|---|---|---|
| 1000 Hz | 0 | 1,64 p.p. | 1,93 p.p. |
| 1000 Hz | 100 | 8,74 p.p. | 2,43 p.p. |
| 1000 Hz | 300 | 14,62 p.p. | 2,90 p.p. |
| 200 Hz | 0 | 1,64 p.p. | 1,96 p.p. |
| 200 Hz | 300 | 14,80 p.p. | 2,96 p.p. |

(via B, 80 km/h, saúde 85 e 65 %, três vias cada —
`python ../01_CODIGO/analise/Robustez_Aquisicao.py`)

**Para dados de celular, use o modelo genérico** — é o padrão do `diagnosticar.py`.

### Exemplo 4 — o formato de intercâmbio do TCC

O formato que troca simulações com o MATLAB: colunas `a1, a8, vel_kmh, pista,
deg_pct, fs`. Um arquivo com gabarito (60 %) e um cego (`degNA`).

```
$ python diagnosticar.py ex4_formato_tcc
sim_012_pistaC_vel080_deg060.csv
  formato TCC | fs 1000,0 Hz | 30,0 s | 80,0 km/h
  via predita : C   (confianca 97,4 %)   gabarito C
  SAUDE       : 61,9 %   ->   DEGRADACAO 38,1 %   gabarito 60,0 %  (erro 1,92 p.p.)

sim_013_pistaB_vel100_degNA.csv
  formato TCC | fs 1000,0 Hz | 30,0 s | 100,0 km/h
  via predita : B   (confianca 95,5 %)   gabarito B
  SAUDE       : 84,5 %   ->   DEGRADACAO 15,5 %
```

O mesmo formato roda também a cadeia completa com os cinco modelos do trabalho
— essa precisa ser executada a partir de `Python/`:

```
$ cd ../../Python
$ python Teste_Final.py ../TCC_Final/06_EXEMPLOS/ex4_formato_tcc
```

Respostas para o arquivo de 60 %: só-assento 59,7 %, Ridge MFCC 58,6 %, PINN
50 % (a PINN classifica em faixas de 10 p.p.), Ridge estatístico 64,5 %, LSTM
PhysicsAux 72,6 %. Para o arquivo cego, só-assento 87,4 % e Ridge MFCC 87,2 %.

### Exemplo 5 — teste cego

Cinco registros a 500 Hz, 25 s, ruído de 150 µg/√Hz. Nada no nome indica a saúde.

```
$ python diagnosticar.py ex5_teste_cego/veiculo_misterioso
  5 registros | vias preditas: A=1, B=2, C=1, D=1
  SAUDE MEDIA : 66,9 %   (desvio 1,54, IC 95 % da media 65,5 a 68,2 %)
  DEGRADACAO  : 33,1 %
```

Tente adivinhar antes de ler o gabarito no fim deste arquivo.

### Exemplo 6 — o espectro de qualquer condição

```bash
python ../01_CODIGO/analise/Figura_FFT_Degradacao.py --pista B --vel 60 --saida ex6_espectro
```

Simula a mesma via na mesma velocidade para os seis graus de saúde e desenha a
FFT da aceleração do assento, os modos deslocados e a diferença por banda mel
(~1 min). Grava a figura e duas tabelas em `ex6_espectro/`. A versão do
relatório é `--pista C --vel 80` (Seção 5.1.2).

---

## Usar um registro seu

1. Fixe o telefone no assento, sem folga. Grave a aceleração **vertical** por
   20 a 30 s, em velocidade constante entre 20 e 120 km/h.
2. Deixe o CSV com duas colunas, `time_s` e `seat_vertical_acceleration_m_s2`.
   Aplicativos de registro de sensores exportam os três eixos: fique só com o
   vertical. A gravidade não atrapalha — o extrator remove a média de cada quadro.
3. Ponha a velocidade no nome (`meu_trajeto_speed_8.000000e+01kmh.csv`) ou passe
   `--vel 80`.
4. Junte vários registros do mesmo veículo numa pasta e diagnostique a pasta: a
   média de cinco ou mais registros é bem mais estável que um registro isolado.

## Opções do `diagnosticar.py`

| opção | efeito |
|---|---|
| `--modelo generico` | padrão; qualquer taxa de 150 a 1000 Hz, tolera ruído de sensor |
| `--modelo final` | o sistema final do relatório (Tabela 10); treinado a 1000 Hz sem ruído |
| `--vel KMH` | velocidade, quando não está no nome nem nas colunas |
| `--calibrar a,b` | aplica `saúde = a·predita + b` |
| `--saida ARQ.csv` | onde gravar o detalhamento por arquivo |

Avisos que podem aparecer: `classe da via incerta` (confiança abaixo de 0,9 —
cada 1 % de erro na via custa cerca de 1 p.p. na saúde), `velocidade fora da
faixa de treino` e `saúde fora do intervalo de treino`.

## Arquivos desta pasta

| arquivo | o que é |
|---|---|
| `diagnosticar.py` | o diagnóstico — lê arquivo ou pasta, nos dois formatos |
| `gerar_exemplos.py` | regera as entradas dos exemplos 1 a 5 |
| `rodar_exemplos.sh` | roda todos os exemplos |
| `_saidas_exemplos.txt` | as saídas completas, geradas por `rodar_exemplos.sh` |
| `_manifesto_gerado.csv` | as condições de cada arquivo — **contém o gabarito do exemplo 5** |

## Gabarito do exemplo 5

A saúde simulada é **63 %**. O sistema respondeu 66,9 % — erro de 3,9 p.p. na
média, de novo para cima, pela mesma compressão de escala do exemplo 2.
