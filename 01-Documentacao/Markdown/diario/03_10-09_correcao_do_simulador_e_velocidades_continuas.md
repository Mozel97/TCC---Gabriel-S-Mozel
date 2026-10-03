# Fase 3 (10/09): correção do simulador e velocidades contínuas

Duas divergências do simulador contra a base validada (Kv e m13), regeração das 14 400 simulações, o defeito da grade de seis velocidades e a campanha com velocidades contínuas que sustenta o sistema final.

As entradas abaixo são as originais, na íntegra e em ordem cronológica; só os títulos foram rebaixados um nível. Os caminhos de arquivo citados são os da estrutura antiga; a correspondência com a nova está em `../mapa_antigo_novo.md`.

## Entradas

1. 2026-09-10_correcoes_simulador_e_grade_de_velocidades

---

<!-- entrada original: TCC_Final/04_DIARIO/2026-09-10_correcoes_simulador_e_grade_de_velocidades.md -->

## 10/09/2026 — Duas correções no simulador e um defeito na grade de velocidades

**Código:** `01_CODIGO/simulacao/DoE_Simulacoes.py` (linhas 113 e 141)
**Scripts novos:** `Python/herbert/` — conferência, conversão, retreino e diagnóstico
**Dados:** todas as 14 400 simulações regeradas; campanha C refeita com velocidades contínuas

---

### O que motivou

O professor enviou 840 simulações geradas pelo projeto dele
(`HERBERT/VehicleSuspensionDamageClassification/`), com a mesma base física.
Ao tentar diagnosticá-las com o modelo daqui, o erro deu **757 p.p.** — três
ordens de grandeza acima do esperado. A investigação que se seguiu encontrou
três coisas distintas, e só a primeira era o que eu procurava.

---

### 1. A FFT do MFCC não é normalizada

`mfcc_frames` usa `|FFT(x·w)|²` cru. A magnitude escala com o número de
amostras do quadro, e o quadro tem 5 s fixos — logo `5·fs` amostras. O
professor usa `dt = 1/(10·v·nmax)`, então `fs` varia de 139 a 833 Hz com a
velocidade, contra 1000 Hz fixos aqui.

Medido: o coeficiente `c0` desloca **16 unidades** entre 160 e 832 Hz. O
coeficiente da Ridge sobre `c0` vale ~+261. Só isso explica o erro de 10³ p.p.

**Correção imediata:** reamostrar para 1000 Hz antes de extrair. Levou o erro
de 757 para 42,81 p.p.

**Correção de fundo** (`Python/herbert/mfcc_generico.py`): escalar a FFT para
densidade espectral de potência e integrar a energia de banda em `df`.

```
P[k] = |FFT(x·w)|² · 2/(fs·U),  U = Σw²     [(m/s²)²/Hz]
E_m  = Σ H_m[k]·P[k] · df,      df = fs/N   [(m/s²)²]
```

`E_m` passa a ser potência de banda em unidade física, independente de `fs` e
do comprimento do quadro. Verificado: `c0` varia **0,04** entre 160 e 832 Hz.

O extrator antigo ficou intocado — os modelos já treinados seguem válidos com
ele. O novo é o que permite um modelo servir a qualquer hardware de aquisição,
que é a premissa para uso em veículo real.

---

### 2. Duas divergências contra a base validada `Carro_biod.m`

Transcrevi a base inteira para `Python/herbert/conferir_base.py` e comparei
entrada a entrada com o Python daqui e com o código do professor.

#### `Kv`, linha 141 — erro de conversão

A linha 2 da submatriz de rigidez usava `c3·w` e `c4·w` — coeficientes de
**amortecimento** — nas duas posições onde a base usa `k3·w` e `k4·w`.

| | `Kv[2,6]` | `Kv[2,7]` |
|---|---|---|
| base `Carro_biod.m` | 63 437,5 | 36 975,0 |
| `DoE_Simulacoes.m` | 63 437,5 | 36 975,0 |
| código do professor | 63 437,5 | 36 975,0 |
| **Python daqui** | **1 404,7** | **1 404,7** |

O teste que fecha o caso: a matriz de rigidez tem de ser simétrica.
`Kv[6,2]` vale 63 437,5 em todas as versões; com 1 404,7 em `Kv[2,6]` a matriz
**deixa de ser simétrica**, o que é fisicamente impossível.

`k3 = 87 500 N/m` contra `c3 = 1 937,5 N·s/m` — nem a unidade é a mesma. O
acoplamento entre rolagem e o eixo traseiro ficava 26 a 45× menor.

> **Correção a um registro anterior.** O diário de 01/09 afirma que a anomalia
> estava "presente identicamente em MATLAB e Python". Está errado: o MATLAB
> sempre esteve correto. É divergência introduzida pela conversão. A linha 172
> (`Cv`) continua com `c3`/`c4`, que ali é o certo.

#### `m13`, linha 113 — massa do torso

A base traz `m13 = 62.697` com `%32.697` comentado ao lado, e o cabeçalho do
bloco diz "Total mass ~90kg". Só 32,697 fecha os 90 kg — com 62,697 o
biodinâmico soma 121,3 kg. O código do professor usa 32,697.

Decidido adotar **32,697**. A base `.m` continua com 62,697 ativo e deve ser
corrigida também, senão o problema se repete.

#### Custo medido

Pista C, 60 km/h, saúde 80 %, mesma semente de via:

| | RMS do assento | diferença |
|---|---|---|
| base validada | 0,7148 | — |
| só o `Kv` do Python | 0,7923 | +10,8 % |
| só o `m13` do professor | 0,7487 | +4,7 % |
| as duas juntas | 0,8237 | +15,2 % |

#### O `dt` — divergência mantida por decisão

A base usa `dt = 1/(10·fmax)` com `fmax = v·nmax`, ou seja, dependente da
velocidade. O Python daqui usa 0,001 s fixo. **O professor seguiu a base; foi
este projeto que divergiu.**

Teste de convergência: a 21,8 km/h o passo da base dá **1,33 ponto por período**
do modo de 114 Hz do GL 19. Newmark é incondicionalmente estável, então nada
diverge — o modo é numericamente amortecido e distorcido, e a distorção chega
ao assento pelo acoplamento `k9`/`c9`. A solução só converge abaixo de ~1 ms.

Decidido **manter `dt = 0,001 s`**, como desvio consciente da base. Precisa
constar no texto com o argumento de convergência.

---

### 3. Regeração e o que mudou nos resultados

14 400 simulações regeradas em 145 min (`Python/herbert/regerar_tudo.py`).
**Todos os erros caíram** — nenhuma conclusão do trabalho se inverteu.

| configuração | antes | depois |
|---|---|---|
| Sistema final — só assento, 10 p.p. | 4,06 p.p. | **3,21 p.p.** |
| Sistema final — só assento, 5 p.p. | 3,47 p.p. | **2,23 p.p.** |
| Referência — dois sensores, 10 p.p. | 2,58 p.p. | **2,25 p.p.** |
| Referência — dois sensores, 5 p.p. | 2,33 p.p. | **2,10 p.p.** |
| Fora da grade — Ridge | 2,83 p.p. | **2,47 p.p.** |
| Fora da grade — só assento | 3,98 p.p. | **3,00 p.p.** |

A matriz de confusão do sistema final passou a ser estritamente tridiagonal
**sem exceção** — nenhuma das 864 simulações erra por mais de uma faixa.

O teste fora da grade também **fechou a pendência do Apêndice B**: a contagem
de valores distintos agora está registrada. Sobre as 432 simulações, a
regressão produziu **432 valores distintos**; a PINN, **seis**.

---

### 4. O achado mais sério: a grade de seis velocidades

Uma simulação do professor a **47,69 km/h** produziu respostas de 9,7 a 59,8 %
entre quatro modelos independentes. A causa não era o arquivo.

Dois coeficientes estavam **+11,4σ** e **−9,6σ** fora da distribuição de
treino, enquanto `c0` caía certinho entre pista B a 40 e a 60 km/h. Ou seja: a
energia interpola, a **forma** do espectro não.

Varredura em simulações de saúde conhecida — pistas B e C, saúde 70 e 90 %,
sementes de via inéditas:

| velocidade | modelo da grade de 6 | classe da via | modelo contínuo |
|---|---|---|---|
| 20 · | 3,08 | 100 % | 3,67 |
| **30** | **182,39** | **0 %** | 3,68 |
| 40 · | 1,78 | 100 % | 2,15 |
| **45** | **66,10** | **62 %** | 4,80 |
| **47,7** | **49,41** | **50 %** | 10,27 |
| **50 a 56** | **49,41** | **50 %** | 4,22 a 6,33 |
| 60 · | 3,85 | 100 % | 1,87 |
| 70 a 120 | 1,86 a 9,73 | 100 % | 2,32 a 4,87 |
| **média** | **32,59** | | **4,24** |
| **pior** | **235,63** | | **12,35** |

*(· = velocidade da grade de treino)*

**O modelo colapsa entre os pontos da grade abaixo de 60 km/h.** O Estágio 1
falha junto — 0 % de acerto na classe da via a 30 km/h — e como o Estágio 2 é
muito sensível à classe (trocar uma classe muda a resposta em ~90 p.p.), o erro
se propaga.

#### Por que nunca apareceu

**O conjunto de teste usa as mesmas seis velocidades do treino.** Os 3,21 p.p.
do sistema final são medidos exclusivamente em 20, 40, 60, 80, 100 e 120 km/h.
Entre elas o modelo nunca foi avaliado, e num veículo real a velocidade é
contínua. As simulações do professor, com velocidades arbitrárias, foram o
primeiro conjunto a exercitar essa região.

Isto é um defeito de **delineamento**, da mesma família do agrupamento de
sementes descoberto em 01/09: o experimento não media o que se supunha medir.

#### A correção

Campanha C regerada com velocidades **sorteadas continuamente** por semente
(`Python/herbert/gerar_campanha_vcont.py`): 180 valores distintos entre 20,5 e
120,0 km/h em vez de seis, maior lacuna de 2,9 km/h, 41 valores na faixa
crítica de 40 a 60. Como o particionamento é por semente, **as velocidades do
teste não aparecem no treino** — passa a haver teste de generalização em
velocidade, além de em perfil de via.

| | grade de 6 | contínuas |
|---|---|---|
| Sistema final — erro contínuo | 3,21 p.p. | 3,19 p.p. |
| Sistema final — após arredondar | 1,75 p.p. | 1,75 p.p. |
| Estágio 1 | 100,00 % | 100,00 % |
| Referência — erro contínuo | 2,25 p.p. | 2,26 p.p. |
| **Varredura de velocidade — média** | **32,59 p.p.** | **4,24 p.p.** |
| **Varredura — pior caso** | **235,63 p.p.** | **12,35 p.p.** |

O número do conjunto de teste **não melhora** — 3,21 contra 3,19. O que muda é
a robustez: a campanha contínua não torna o modelo melhor onde ele já era bom,
**elimina o colapso onde ele quebrava**. E o faz sob um teste mais exigente.

> Cuidado ao ler as saídas do pipeline: a linha de resumo imprime o erro **após
> arredondar à faixa**, não o contínuo. Comparar um com o outro produz uma
> melhora fictícia de 45 %. O erro contínuo está no `resultados.json`, em
> `mae_continuo`.

---

### 5. Comparação de modelos na configuração de sensor único

Faltava no trabalho: a comparação sistemática rodava só sobre os 46 atributos
da configuração de dois sensores. Como o sistema final dispensa o chassi,
`Python/herbert/comparacao_so_assento.py` reajusta as cinco famílias sobre os
26 atributos do assento.

| modelo | formulação | 10 p.p. exato | contínuo | 5 p.p. exato | contínuo |
|---|---|---|---|---|---|
| **Ridge** | regressão | **82,75 %** | **3,21** | **58,33 %** | **2,66** |
| Random Forest | classificação | 72,11 % | — | 50,69 % | — |
| Random Forest | regressão | 68,52 % | 3,90 | 50,76 % | 3,43 |
| PINN | classificação | 60,76 % | — | 32,39 % | — |
| Regressão logística | classificação | 59,03 % | — | 34,97 % | — |

A hierarquia se mantém nas duas grades: **a regressão vence também quando só
se tem o assento**, o que valida a escolha de formulação onde ela importa.

*Ressalva:* a linha da PINN é piso, não teto — treinada com 400 épocas fixas,
sem varredura de λ, ao contrário da pipeline completa.

---

### 6. Não dá para dispensar o chassi por reconstrução

Testado, já que a pergunta é natural: estimar os 20 MFCC do chassi a partir dos
20 do assento e alimentar o modelo de referência.

| | erro |
|---|---|
| referência, chassi **verdadeiro** | 2,25 p.p. |
| só-assento, sem chassi nenhum | 3,21 p.p. |
| referência, chassi **reconstruído** | 3,70 p.p. |

A reconstrução dos coeficientes é boa (R² médio 0,861; as médias passam de
0,998), mas a cadeia completa **piora**. Era previsível: uma estimativa
`â₁ = f(a₈)` não carrega informação que `a₈` já não contenha, e o modelo de
referência passa a operar fora da distribuição em que foi ajustado.

O fato de a reconstrução não superar o modelo só-assento é, na verdade,
confirmação de que este já extrai tudo que existe no sinal do assento.

Fisicamente: pela linha 8 da matriz de rigidez, o assento acopla ao chassi por
`ka` **e** à pelve do ocupante por `k9`. Duas incógnitas, uma equação. E o
sistema tem quatro entradas independentes, então a razão entre duas saídas não
é função de transferência fixa.

---

### 7. Modelo genérico, para uso em veículo real

`Python/herbert/modelo_generico/` — mesma arquitetura de dois estágios,
treinada **exclusivamente com simulações deste trabalho**, com três mudanças
voltadas a hardware desconhecido:

1. atributos invariantes à taxa de amostragem (item 1);
2. `Kv` corrigido;
3. aleatorização de domínio: 5 leituras por simulação com taxa (150–1000 Hz),
   duração (12–30 s) e ruído MEMS (0–400 µg/√Hz) sorteados, e velocidades
   contínuas.

Avaliado nos 840 arquivos do professor, que nunca entraram no ajuste:

| modelo | treinado com | todas | ≥45 km/h | via | ρ |
|---|---|---|---|---|---|
| do TCC, sem reamostrar | dados do TCC | 757,31 p.p. | — | — | — |
| do TCC, reamostrado | dados do TCC | 42,81 p.p. | 27,83 p.p. | 84,40 % | — |
| ajustado ao domínio dele | parametrização dele | 3,96 p.p. | 3,57 p.p. | 100 % | 0,9705 |
| **genérico** | **só dados do TCC** | **2,83 p.p.** | **2,22 p.p.** | **100 %** | **0,9837** |

O genérico **supera** o que foi ajustado à parametrização do professor, sem ter
visto um arquivo dele.

---

### 8. Sobre o projeto do professor

O `main_train_validate.m` dele reporta **100 % de acurácia** em 14 classes.
Não se sustenta.

Com `cfg.roadSeed = 1` fixo e `phase = 2π·rand(nls,2)` sorteado igual em toda
chamada, para uma mesma velocidade as 4 classes ISO diferem **apenas pela
amplitude** — razão de RMS exatamente 2,000000. Como `computeMfccFeatures.m`
divide o sinal pelo pico, as quatro viram **o mesmo sinal**: diferença relativa
0,000000 %.

O dataset tem 840 arquivos mas **210 sinais únicos, cada um em 4 cópias**. O
sorteio por arquivo colocou cópia idêntica de **252 das 252** amostras de
validação dentro do treino.

| avaliação | acurácia |
|---|---|
| como está no código dele | 100,00 % |
| sinais únicos, velocidades inéditas | **7,62 %** (acaso 7,14 %) |

Outros dois defeitos: o `cvpartition` estratificado é calculado e **descartado**
por um `randperm` logo abaixo; e os fatores 0,586063 e 0,589758 colidem na
pasta `damage_41pct_factor_0p59`, onde 60 simulações foram sobrescritas.

---

### Próximos passos

1. Regerar D/E/F e G no esquema de velocidades contínuas, e refazer a
   comparação de modelos e o teste fora da grade sobre elas.
2. Investigar o resíduo de 10,27 p.p. a 47,7 km/h na varredura — único ponto
   acima de 7, pode ser ruído de duas sementes.
3. Rodar a validação externa em cadeia completa incluindo o sistema de sensor
   único, fechando a última ressalva do Apêndice B.
4. Corrigir `m13` também no `Carro_biod.m`.
5. Pedir ao professor a coluna `a1` nos CSVs: permitiria rodar os nove modelos
   e comparar as duas configurações de sensoriamento em dados externos.
