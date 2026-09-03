# TCC — Detecção de Degradação de Suspensão Veicular por Vibração e Aprendizado de Máquina

**Gabriel S. Mozel** · UFRGS · Engenharia Mecânica

Pasta consolidada com **todo** o material do trabalho: código, dados brutos,
dados processados, modelos treinados, logs, figuras, os testes finais em dados
externos e a documentação metodológica completa — organizada para (a) servir de
base direta à redação do TCC e (b) permitir replicação e continuação.

---

## O problema em uma frase

Estimar, a partir de vibração medida por **acelerômetros já disponíveis em
campo**, qual a **classe da via** ISO 8608 percorrida e qual o **grau de
degradação** da suspensão dianteira esquerda, **sem conhecimento prévio do perfil
da estrada** — a classe da via é predita pelo próprio sistema, não informada.

---

## A versão final — duas configurações

O trabalho fecha em **duas configurações completas**, ambas treinadas, validadas
e testadas em dados externos. A diferença entre elas é **quantos acelerômetros o
veículo precisa ter**.

### A · Pipeline completo — chassi + assento

```
 acelerômetro do chassi   a1 ─┐
                              ├─ 6 features de janela (1 s) ──▶┌──────────────────────┐
 acelerômetro do assento  a8 ─┤                                │ ESTÁGIO 1  LSTM      │─▶ A/B/C/D
 velocidade          vel_kmh ─┘                                └──────────┬───────────┘
                              │                                           │ pista PREDITA
                              │                                ┌──────────▼───────────┐
                              └─ 40 MFCC + vel + vel² ────────▶│ ESTÁGIO 2  Ridge     │─▶ 50…100 %
                                        + 4 one-hot da pista   │ 46 features          │   (contínuo)
                                                               └──────────────────────┘
```

### B · Só o assento — o celular basta

Remove o acelerômetro do chassi. **Nenhum sensor precisa ser instalado no
veículo**: um celular no banco e a velocidade do painel (OBD-II) bastam.

```
 acelerômetro do assento  a8 ─┐
                              ├─ 20 MFCC + vel + vel² ────────▶┌──────────────────────┐
 velocidade          vel_kmh ─┘         22 features            │ ESTÁGIO 1  Log. mult.│─▶ A/B/C/D
                              │                                └──────────┬───────────┘
                              │                                           │ pista PREDITA
                              │                                ┌──────────▼───────────┐
                              └─ as mesmas 22 features ───────▶│ ESTÁGIO 2  Ridge     │─▶ 50…100 %
                                        + 4 one-hot da pista   │ 26 features          │   (contínuo)
                                                               └──────────────────────┘
```

### Entradas exatas de cada estágio

| | Estágio 1 — classe da via | Estágio 2 — degradação |
|---|---|---|
| **A · completo** | `rms_acc_chassi_win`, `transm_assento`, `kurtosis_assento`, `crest_assento`, `peak_rel_chassi`, `vel_kmh` — **6 features**, em sequências de 10 janelas (5 s de contexto) | 10 MFCC × (média, desvio) × (chassi, assento) = 40, mais `vel_kmh`, `vel_kmh²` e 4 *one-hot* da pista predita — **46 features** |
| **B · só assento** | 10 MFCC × (média, desvio) do assento = 20, mais `vel_kmh`, `vel_kmh²` — **22 features** | as mesmas 22, mais 4 *one-hot* da pista predita — **26 features** |

> **`pista` e `deg_pct` são gabarito.** Nenhum modelo os recebe como entrada; a
> classe da via que alimenta o Estágio 2 é sempre a **predita** pelo Estágio 1.
> Detalhamento completo em `13_variante_so_assento.md`.

### Desempenho lado a lado

| | A · chassi + assento | B · só o assento |
|---|---|---|
| Sensores exigidos | 2 acelerômetros | **1 acelerômetro (celular)** |
| Hardware a instalar no veículo | 1 (chassi) | **nenhum** |
| Modelo do Estágio 1 | LSTM (2×32) sobre features de janela | Regressão logística multinomial sobre MFCC |
| Modelo do Estágio 2 | RidgeCV (α = 0,01) | RidgeCV (α = 0,01) |
| **Estágio 1** — acurácia / F1 macro (teste) | 99,00 % / **0,9900** | **100,00 %** / **1,0000** |
| **Estágio 2** — erro absoluto médio | **2,58 p.p.** | 4,06 p.p. |
| Estágio 2 — dentro de ±1 faixa de 10 p.p. | **100,00 %** | 99,88 % |
| Estágio 2 — acurácia exata em 6 faixas | **90,4 %** | 71,4 % |
| Estágio 2 — F1 macro em 6 faixas | **0,904** | 0,716 |
| Estágio 2 — *R*² / ρ de Spearman | **0,965 / 0,983** | 0,913 / 0,961 |
| Erro em simulações externas (cascata) | **2,43 p.p.** | 3,44 p.p. |
| Erro em graus fora da grade de treino | **2,83 p.p.** | 3,98 p.p. |

**O que o chassi compra:** 1,5 p.p. de erro no Estágio 2. Nada no Estágio 1 — ali
a configuração B é até **melhor** (100 % contra 99 %), porque o MFCC do assento
preserva a **amplitude absoluta**, que é exatamente o que define a classe ISO 8608,
enquanto a transmissibilidade usada na configuração A a normaliza para fora.

**Não há circularidade nem perda por cascata.** Na configuração B o Estágio 1
acerta 100 %, de modo que alimentar o Estágio 2 com a pista *predita* dá
exatamente o mesmo resultado que informar a pista real — as duas colunas do
`resultados.json` são idênticas.

---

## Mapa da pasta

| Arquivo / Pasta | Conteúdo |
|---|---|
| `TUTORIAL.md` | **Guia prático** — gerar dados, treinar, validar, testar |
| `00_DOCUMENTACAO/` | **Comece aqui.** Metodologia, equações, resultados, referências |
| `01_CODIGO/` | Simulação, features, modelos, análise e interoperabilidade |
| `02_DADOS/` | Brutos (`.npz`, 25 GB), processados (CSV) e metadados |
| `03_RESULTADOS/` | Modelos treinados, logs, métricas e **14 figuras** |
| `04_DIARIO/` | Diário cronológico (12 entradas, abr–set/2026) |
| `05_INTERCAMBIO/` | **Formato de troca com o MATLAB + teste final em dados externos** |

### Documentação — ordem de leitura

| # | Documento | Uso no TCC |
|---|---|---|
| 01 | `01_visao_geral_e_objetivos.md` | Introdução, motivação, objetivo |
| 02 | `02_fundamentacao_modelo_fisico.md` | FUNDAMENTAÇÃO — 20 GL, Newmark, ISO 8608, eq. (1)–(18) |
| 03 | `03_metodologia_geracao_dados.md` | CASO DE ESTUDO — DoE, campanhas, eq. (19) |
| 04 | `04_metodologia_features.md` | Features estatísticas e MFCC, eq. (20)–(29) · **§4.5: por que o espectro e não o tempo** |
| 05 | `05_metodologia_modelos.md` | Arquiteturas e funções de perda, eq. (30)–(43) |
| 06 | `06_resultados_e_validacao.md` | RESULTADOS — tabelas e matrizes de confusão |
| 07 | `07_replicacao.md` | Apêndice — reproduzir do zero |
| 08 | `08_catalogo_de_dados.md` | Apêndice — dicionário de dados |
| 09 | `09_referencias.md` | Referências ABNT |
| 10 | `10_mapa_para_o_tcc.md` | **Mapeamento seção a seção** para o template |
| 11 | `11_metodo_ridge.md` | **O método Ridge** — formulação, eq. (44)–(56) |
| 12 | `12_comparacao_modelos.md` | **Comparação de todos os modelos**, com figuras |
| 13 | `13_variante_so_assento.md` | **Configuração B** — diagnóstico com um único acelerômetro |
| 14 | `14_resultados_finais.md` | **Resultados finais** — as três validações e o teste fora da grade |

---

## As três validações

Nenhum modelo recebe a classe da via ou o grau de degradação como entrada em
qualquer dos testes.

| # | Teste | O que verifica | N |
|---|---|---|---|
| 1 | Conjunto de teste interno | Generalização para perfis de via inéditos | 864 |
| 2 | Simulações externas, cadeia completa | Operação a partir do sinal bruto | 48 |
| 3 | **Graus fora da grade de treino** | Se o sistema **mede** ou apenas **reconhece** | 432 |

| Validação | Estágio 1 | Estágio 2 · A | Estágio 2 · B |
|---|---|---|---|
| Interna (864 sims) | F1 = 0,990 | **2,58 p.p.** | 4,06 p.p. |
| Externa em cascata (48 sims) | **100,00 %** | **2,43 p.p.** | 3,44 p.p. |
| Fora da grade (432 sims) | **100,00 %** | **2,83 p.p.** | 3,98 p.p. |

O desempenho é **estável nas três condições**. Não há degradação ao sair do
conjunto de treino, ao mudar a origem dos dados nem ao pedir valores inéditos.

### Teste 2 — cadeia completa em dados externos

48 simulações inéditas, entrando **apenas** com `a1`, `a8` e a velocidade.

| Estágio | Resultado |
|---|---|
| 1 — classe da via | **100,00 %** de acurácia (48/48), F1 = 1,0000 |
| 2 — degradação (Ridge MFCC) | 85,42 % exato, **100 %** dentro de ±1 classe, **erro 2,43 p.p.** |
| 2 — degradação (só assento) | 79,17 % exato, **100 %** dentro de ±1 classe, erro 3,44 p.p. |

### Teste 3 — graus que não existem no treino

432 simulações em 55, 63, **73**, **81**, 88 e 95 % — nenhum desses valores está
na grade de treino (50, 60, …, 100).

| Modelo | Erro | Valores distintos produzidos em 432 simulações |
|---|---|---|
| **Ridge, completo (regressão)** | **2,83 p.p.** | **432 — contínuo** |
| Ridge, só assento (regressão) | 3,98 p.p. | contínuo |
| PINN (classificação) | 5,85 p.p. | **6 — apenas a grade de treino** |

O erro da regressão fora da grade é praticamente o de dentro (2,83 contra
2,58 p.p.): o modelo aprendeu a **grandeza física**, não a reconhecer seis
rótulos. A classificação não consegue responder "73 %" **por construção**.

Detalhes, matrizes de confusão e o formato de arquivo em
`14_resultados_finais.md` e `05_INTERCAMBIO/README.md`.

O caminho até esses números — incluindo o que **não** funcionou e por quê — está
em `06_resultados_e_validacao.md`. É material de discussão tanto quanto o
resultado final.

---

## Início rápido

```bash
cd ../Python
python3 -m venv .venv
./.venv/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch
./.venv/bin/pip install -r requirements.txt

# 1) extrair MFCCs de uma rodada (~5 min)
./.venv/bin/python gerar_dataset_mfcc.py 1000 0

# 2) treinar as duas configurações finais (~2 s cada)
./.venv/bin/python Regressao_Degradacao_Pipeline.py mfcc 10   # A · completo
./.venv/bin/python Pipeline_SoAssento.py                      # B · só assento

# 3) comparar todos os modelos e gerar as figuras
./.venv/bin/python Comparacao_Modelos.py        # figuras 1–10
./.venv/bin/python Teste_ForaDaGrade.py         # figuras 11–12
./.venv/bin/python Figuras_Espectro_MFCC.py     # figuras 13–14

# 4) rodar a cadeia completa em simulações externas (A e B juntas)
./.venv/bin/python Teste_Final.py ../TCC_Final/05_INTERCAMBIO/exemplos
```

**Guia completo: `TUTORIAL.md`.**

---

## Achados metodológicos

Oito resultados que valem tanto quanto os números, todos documentados com a
evidência que os sustenta:

1. **A representação pesa mais que o modelo.** Trocar features estatísticas por
   MFCC levou o mesmo modelo de F1 = 0,209 para 0,904. Descritores no tempo são
   praticamente cegos à degradação (|r| ≈ 0,15); o envelope espectral chega a
   |r| = 0,999 — resultado previsto pelas Equações (7) e (8).
2. **O RMS não é apenas fraco: ele satura.** Entre 100 % e 50 % de saúde o RMS do
   assento cai só 3,1 %, e os casos de 60 % e 50 % produzem o **mesmo** valor
   (1,2873 m/s²). Nenhum classificador separa duas classes que compartilham o
   valor da feature. O centroide espectral, na mesma comparação, cai 17,0 % de
   forma monotônica. Figura 13, §4.5.
3. **Não existe um "pico que desliza".** Há **dois modos** do corpo do veículo
   (≈1,2 e ≈1,8 Hz) e a degradação faz a energia **migrar** de um para o outro.
   A frequência de pico assume apenas dois valores ao longo de seis níveis de
   degradação — é descontínua e, por isso, uma feature ruim apesar de intuitiva.
   Foi o que motivou descrever o **envelope** espectral inteiro.
4. **Um efeito de delineamento experimental mascarava tudo.** Sortear um perfil
   de via distinto por simulação escondia o efeito da degradação; fixá-lo dentro
   de cada grupo (via, velocidade) o revela. O achado veio da verificação da
   conversão MATLAB→Python.
5. **Regressão vence classificação — e a diferença é qualitativa.** Fora da grade
   de treino a regressão mantém o erro (2,83 contra 2,58 p.p.) enquanto a
   classificação dobra (5,85 p.p.), porque só consegue emitir os seis valores que
   viu. Uma responde "quanto resta da suspensão"; a outra, "com qual dos seis
   casos de treino este mais se parece".
6. **Conhecimento estrutural na perda vale mais quando há menos dado.** A
   penalidade ordinal ajuda no regime escasso e se torna dispensável depois; os
   termos physics-informed reduzem a **variância** entre inicializações (≈3×)
   mais do que elevam a média.
7. **Um sensor irreal invalidava os modelos iniciais.** Os pipelines LSTM/NARX
   originais usavam `rms_acc_cerebro_win` — aceleração da cabeça (DOF 20), não
   mensurável em campo. Só foi detectado ao tentar rodá-los em dados externos.
8. **Um único acelerômetro basta.** A configuração B sobe o erro de 2,58 para
   4,06 p.p., mas **99,88 %** das predições continuam dentro de uma faixa e a
   classe da via sobe para 100 %. O custo marginal de hardware passa de baixo a
   **nulo** — nenhum sensor precisa ser instalado no veículo.

---

## Aviso sobre os dados

As simulações **não contêm ruído de medição**. A única fonte de aleatoriedade é a
fase do perfil de via (§2.6 de `02_fundamentacao_modelo_fisico.md`). Os
resultados são, portanto, um **limite superior otimista** frente a um
acelerômetro real, que acrescentaria ruído de sensor, quantização, deriva
térmica e ressonância de fixação. Isso vale **em dobro para a configuração B**,
que depende de um único sensor e não tem redundância. Incluir ruído sintético é o
primeiro item da lista de melhorias em `07_replicacao.md`.

Vale também registrar o limite do Teste 3: os graus avaliados fora da grade
(55–95 %) estão **dentro** do intervalo de treino (50–100 %), de modo que o teste
valida **interpolação**, não extrapolação. Abaixo de 50 % ou acima de 100 % o
comportamento é desconhecido e o modelo linear extrapolaria sem qualquer
garantia física.
