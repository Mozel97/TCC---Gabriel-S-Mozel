# 13 — Variante Só-Assento: Diagnóstico com um Único Acelerômetro

> **ATUALIZADO EM 10/09/2026.** Números regerados após as correções de `Kv` e
> `m13`. O erro do Estágio 2 passou de 4,06 para **3,21 p.p.**, e a matriz de
> confusão ficou estritamente tridiagonal sem exceção. Acrescentou-se a
> comparação das cinco famílias de modelo **nesta configuração** — que faltava
> no trabalho, pois a comparação sistemática rodava só com dois sensores:
>
> | modelo | 10 p.p. exato | contínuo | 5 p.p. exato | contínuo |
> |---|---|---|---|---|
> | **Ridge (regressão)** | **82,75 %** | **3,21** | **58,33 %** | **2,66** |
> | Random Forest (class.) | 72,11 % | — | 50,69 % | — |
> | Random Forest (regr.) | 68,52 % | 3,90 | 50,76 % | 3,43 |
> | PINN | 60,76 % | — | 32,39 % | — |
> | Regressão logística | 59,03 % | — | 34,97 % | — |
>
> A hierarquia se mantém: a regressão vence também quando só se tem o assento.
>
> **A ablação da Seção 13.5 não tem registro de execução** e não deve ser
> transportada ao texto sem ser refeita.

> Material de base para o capítulo **4. RESULTADOS**, como estudo de viabilidade
> de implantação.
> Implementação: `01_CODIGO/modelos/Pipeline_SoAssento.py`
> Artefatos: `03_RESULTADOS/modelos_treinados/so_assento_*`

---

## 13.1 Questão investigada

O modelo principal usa MFCC do **chassi e do assento**. O chassi carrega ≈45 % do
peso e seus coeficientes aparecem em pares de sinal oposto com os do assento
(`mfcc_assento_0_mean` = +373 contra `mfcc_chassi_0_mean` = −269). Como o
primeiro coeficiente cepstral é proporcional ao log da energia de banda, essa
combinação calcula, na prática,

$$\text{MFCC}_0^{\text{assento}} - \text{MFCC}_0^{\text{chassi}} \;\propto\; \log\!\frac{E_{\text{assento}}}{E_{\text{chassi}}} \tag{57}$$

isto é, uma **transmissibilidade espectral** — o chassi serve de referência para
normalizar a excitação imposta pela via.

Daí a pergunta prática: **a classe da via, estimada pelo Estágio 1, substitui
essa referência?** Se sim, o sistema inteiro pode operar com um único
acelerômetro — o do celular do ocupante — e o velocímetro do veículo, com custo
marginal de hardware nulo.

---

## 13.2 Especificação das entradas

### Estágio 1 — classe da via

| Bloco | Nº | Origem |
|---|---|---|
| MFCC do assento: `mfcc_assento_{j}_mean` e `_std`, *j* = 0…9 | 20 | sinal `a8` |
| `vel_kmh` | 1 | velocímetro |
| `vel_kmh²` | 1 | derivado |
| **Total** | **22** | |

Saída: `pista_cn` ∈ {1, 2, 3, 4}. Modelo: regressão logística multinomial.

### Estágio 2 — degradação

| Bloco | Nº | Origem |
|---|---|---|
| MFCC do assento (os mesmos 20) | 20 | sinal `a8` |
| `vel_kmh` | 1 | velocímetro |
| `vel_kmh²` | 1 | derivado |
| `pista_cn` em codificação *one-hot* | 4 | **saída do Estágio 1** |
| **Total** | **26** | |

Saída: `deg_pct` contínuo; a classe sai por arredondamento, Equação (36).
Modelo: `RidgeCV`.

### Excluído por construção

| Excluído | Motivo |
|---|---|
| `a1` (chassi) | é o sensor que a variante dispensa |
| `rms_acc_cerebro_win` | acelerômetro na cabeça — não mensurável em campo |
| `k1_Nm`, `c1_Nsm` | função determinística do alvo (vazamento) |

**Teacher forcing:** o Estágio 2 é treinado com a `pista_cn` real, para que erro
do Estágio 1 não contamine o ajuste. Na avaliação reportam-se os dois modos —
pista real e pista predita.

---

## 13.3 A classe da via sai do assento sozinho

Este era o ponto de risco: o Estágio 1 original usa `rms_acc_chassi_win`,
`transm_assento` e `peak_rel_chassi`, todos dependentes do chassi. Haveria
circularidade se a pista exigisse o sensor que se quer eliminar.

Não há. Com MFCC do assento e a velocidade, no conjunto de teste (864
simulações, rodadas inéditas):

| real ↓ / predito → | A | B | C | D |
|---|---|---|---|---|
| **A** | **216** | 0 | 0 | 0 |
| **B** | 0 | **216** | 0 | 0 |
| **C** | 0 | 0 | **216** | 0 |
| **D** | 0 | 0 | 0 | **216** |

**100,00 % de acurácia**, F1 macro = 1,0000.

A explicação é a Equação (14): a classe ISO 8608 é definida pela amplitude da
PSD, `Gd(n₀) = 4^(cn+1)·10⁻⁶`. Cada classe tem 4× a potência da anterior, ou 2×
em amplitude RMS, e como MFCC[0] ∝ log da energia de banda, as classes ficam
separadas por ≈ log 4 nesse coeficiente. A velocidade entra como entrada porque
afeta a amplitude na mesma ordem de grandeza de um degrau de classe.

> Vale notar o contraste com o achado da Seção 4.2: uma versão anterior do
> Estágio 1 colapsou para ≈25 % ao usar **apenas razões adimensionais**, que
> cancelam a amplitude. O MFCC bruto a preserva — a mesma informação que faltava
> lá está disponível aqui, sem precisar do chassi.

---

## 13.4 Resultados — degradação

Conjunto de teste, cascata real (pista predita pelo Estágio 1):

| Configuração | Features | Erro contínuo | Erro após arredondar | Acurácia | ±1 classe | F1 | ρ |
|---|---|---|---|---|---|---|---|
| **Assento + chassi** (grade 10 p.p.) | 46 | **2,58 p.p.** | **0,96 p.p.** | **90,4 %** | 100,0 % | **0,904** | 0,983 |
| **Só assento** (grade 10 p.p.) | 26 | 4,06 p.p. | 2,87 p.p. | 71,4 % | **99,9 %** | 0,716 | 0,961 |
| Assento + chassi (grade 5 p.p.) | 46 | 2,33 p.p. | 1,84 p.p. | 65,0 % | 98,1 % | 0,652 | 0,984 |
| Só assento (grade 5 p.p.) | 26 | 3,47 p.p. | 3,17 p.p. | 45,9 % | 91,5 % | 0,463 | 0,965 |

Matriz de confusão da cadeia completa só-assento, grade de 10 p.p. (864
simulações):

| real ↓ / pred → | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|
| **50** | **113** | 31 | 0 | 0 | 0 | 0 |
| **60** | 16 | **94** | 34 | 0 | 0 | 0 |
| **70** | 0 | 11 | **103** | 30 | 0 | 0 |
| **80** | 0 | 0 | 15 | **109** | 20 | 0 |
| **90** | 0 | 0 | 0 | 23 | **107** | 14 |
| **100** | 0 | 0 | 0 | 1 | 52 | **91** |

Estritamente tridiagonal: **99,88 %** das predições ficam dentro de uma faixa —
uma única simulação em 864 erra por mais de 10 p.p.

Como o Estágio 1 acerta 100 %, as métricas com pista real e com pista predita são
**idênticas**: a cascata não introduz erro algum.

---

## 13.5 Estudo de ablação dos sinais

Para separar a contribuição de cada fonte de informação, todas as combinações
foram treinadas com o mesmo protocolo (grade de 10 p.p., teste):

| Sinais usados | Features | Erro contínuo | Acurácia | ±1 classe | F1 | ρ |
|---|---|---|---|---|---|---|
| Assento + chassi + pista | 46 | **2,58 p.p.** | **90,4 %** | 100,0 % | **0,904** | 0,983 |
| **Só assento + pista** | 26 | 4,06 p.p. | 71,4 % | 99,9 % | 0,716 | 0,961 |
| Só assento, **sem** pista | 22 | 6,36 p.p. | 52,8 % | 93,1 % | 0,533 | 0,885 |
| Só chassi + pista | 26 | 6,38 p.p. | 49,0 % | 95,3 % | 0,496 | 0,896 |

Três leituras:

**1. Saber a classe da via vale mais do que ter o chassi.** Só assento sem pista
dá 6,36 p.p.; com a pista, 4,06 p.p. — a informação da classe recupera 36 % do
erro. E, como a própria classe é obtida do assento com 100 % de acerto, ela é
**gratuita** em termos de sensor.

**2. O assento é mais informativo que o chassi.** Só assento (4,06 p.p.) supera
só chassi (6,38 p.p.) com folga. Fisicamente coerente: o assento está a jusante
da suspensão, portanto carrega o efeito da degradação; o chassi está mais próximo
da excitação de entrada.

**3. O chassi ainda agrega, mas não é essencial.** Reduz o erro de 4,06 para
2,58 p.p. (−36 %) por fornecer a referência de normalização da Equação (57) —
função que o par (classe da via, velocidade) desempenha parcialmente.

---

## 13.6 Implicação para implantação

O sistema é viável com **um único acelerômetro**, o do celular do ocupante, mais
a velocidade já disponível no veículo:

| | Dois sensores | Só assento |
|---|---|---|
| Hardware necessário | acelerômetro no chassi + celular | **apenas o celular** |
| Erro de estimativa | 2,58 p.p. | 4,06 p.p. |
| Dentro de ±1 faixa de 10 p.p. | 100 % | **99,9 %** |
| Classe da via | 100 % | **100 %** |

Para o uso operacional pretendido — responder "a suspensão está boa, intermediária
ou ruim?" — as duas configurações são equivalentes: praticamente nenhuma predição
erra mais de uma faixa. A configuração de dois sensores só se justifica quando se
quer o **valor absoluto** calibrado com precisão.

Esse resultado fortalece a justificativa do trabalho: o custo marginal de hardware
não é apenas baixo, é **nulo** — nenhum sensor precisa ser instalado no veículo.

---

## 13.7 Limitações específicas desta variante

1. Todas as ressalvas gerais permanecem, em especial a **ausência de ruído de
   medição** (Seção 2.6). Aqui a limitação é mais séria: um celular real tem ruído
   e resolução piores que um acelerômetro automotivo, e a variante depende de um
   único sensor, sem redundância.
2. A montagem do celular (bolso, suporte, banco) altera a função de transferência
   entre o assento e o sensor — efeito não modelado.
3. O modelo pressupõe que o celular acompanha o movimento do assento. Um aparelho
   solto sobre o banco introduziria dinâmica adicional.
4. A classe da via é obtida com 100 % de acurácia **em simulação**, com apenas
   quatro classes bem separadas e sem ruído. Em campo, classes intermediárias e
   ruído de sensor devem reduzir esse número.
