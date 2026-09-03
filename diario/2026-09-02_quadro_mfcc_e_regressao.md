# Diário de Desenvolvimento — 02/09/2026 (parte 3)

## Comprimento do quadro MFCC e a troca de classificação por regressão

Continuação de `2026-09-02_grade_5pp_resolucao.md`. Duas perguntas:

1. O limite de resolução do método é mesmo a **resolução espectral** do MFCC?
   (quadros de 10 s dariam 0,1 Hz contra os 0,2 Hz dos quadros de 5 s)
2. Vale tratar a degradação como **regressão** em vez de N classes?

A segunda pergunta surgiu por acaso, ao testar features, e produziu o resultado
mais forte de toda a sessão.

**Novos dados:** `Python/dados/mfcc_5pp_f10/`, `mfcc_5pp_f15/` (30 rodadas cada)
**Novo código:** `Python/Regressao_Degradacao_Pipeline.py`

---

## 1. Experimento do comprimento de quadro

### Otimização da geração

O custo por simulação é dominado pela integração de Newmark (~1,7 s); a FFT e o
banco de filtros custam milissegundos. `gerar_dataset_mfcc.py` foi modificado
para extrair MFCCs de **vários comprimentos de quadro na mesma passada**:

```bash
python gerar_dataset_mfcc.py 5000 100 5 10,15   # grava em mfcc_5pp_f10/ e _f15/
```

Assim os três conjuntos (5 s, 10 s, 15 s) usam **exatamente as mesmas
simulações e os mesmos perfis de via** — comparação pareada perfeita.

| Quadro | Resolução | Quadros por simulação (sinal de 30 s, 50 % overlap) |
|---|---|---|
| 5 s | 0,200 Hz | 11 |
| 10 s | 0,100 Hz | 5 |
| 15 s | 0,067 Hz | 3 |

### Medição prévia de sinal e ruído

Antes de gastar ~1 h de geração, mediu-se diretamente, em ensaio controlado
(pista A, 60 km/h, 11 níveis de degradação × 4 perfis de via):

- **sinal** = separação média entre níveis vizinhos (5 pp) no espaço MFCC;
- **ruído** = desvio entre perfis de via diferentes, no mesmo nível.

| Quadro | Sinal (5 pp) | Ruído (via) | d′ = sinal/ruído |
|---|---|---|---|
| 5 s | 0,0654 | 0,1061 | 0,612 |
| 10 s | 0,0646 | 0,0960 | 0,687 |
| 15 s | 0,0648 | 0,0890 | 0,772 |

**A hipótese estava errada no mecanismo, certa na previsão.** O sinal é
praticamente **constante** entre os comprimentos (0,065) — quadros mais longos
**não revelam mais sinal**. O que melhora é o **ruído**, que cai 16 % de 5 s para
15 s.

A explicação correta: um quadro mais longo coloca **mais raias de FFT dentro de
cada filtro mel**, reduzindo a variância da estimativa de energia por banda
(redução de variância tipo Bartlett, mas dentro da banda, não entre segmentos).
Não é resolução — é estatística.

Isso também explica por que a resolução não ajuda: 5 pp de degradação deslocam a
ressonância em ≈0,04 Hz, que continua abaixo de 0,067 Hz mesmo com quadros de
15 s. Nenhum dos comprimentos testados resolve o deslocamento; todos apenas
estimam a energia de banda com mais ou menos variância.

### Resultado com a PINN (média ± desvio de 3 inicializações)

| Quadro | Config selecionada | val F1 | teste F1 | erro (p.p.) |
|---|---|---|---|---|
| 5 s | C — PINN completa | 0,3767 ± 0,0121 | 0,3355 ± 0,0281 | 4,65 ± 0,33 |
| **10 s** | A — só CE | 0,3795 ± 0,0108 | **0,4009 ± 0,0105** | **4,14 ± 0,18** |
| 15 s | B — CE + ordinal | 0,3930 ± 0,0157 | 0,4079 ± 0,0073 | 4,39 ± 0,10 |

Comparando a **mesma configuração** nos três conjuntos (remove o confundidor de
configs diferentes):

| Config | 5 s | 10 s | 15 s |
|---|---|---|---|
| A — só CE | 4,74 ± 0,12 pp | **4,14 ± 0,18 pp** | 4,48 ± 0,10 pp |
| B — CE + ordinal | 4,69 ± 0,16 pp | **4,00 ± 0,04 pp** | 4,39 ± 0,10 pp |

**Ótimo em 10 s**, com leve regressão em 15 s. Faz sentido: quadros mais longos
reduzem a variância por banda, mas sobram menos quadros para promediar (3 em
15 s), e as features de desvio-padrão entre quadros ficam pouco confiáveis com
apenas 3 amostras.

> Atenção ao comparar matrizes de confusão de execução única: a rodada `init42`
> do quadro de 5 s deu 4,22 pp, bem melhor que sua própria média de 4,65 ± 0,33.
> Foi um sorteio favorável. Só as médias de 3 inicializações sustentam conclusão.

---

## 2. Regressão × classificação — o resultado mais forte da sessão

Ao testar se as features de desvio-padrão atrapalhavam em 15 s, usei uma **Ridge
simples** como modelo rápido de sondagem. Ela bateu a PINN com folga enorme. O
teste foi então formalizado em `Regressao_Degradacao_Pipeline.py`, com
**features idênticas** (40 MFCC + vel + vel² + pista one-hot) e o **mesmo split
por rodada**.

| Dataset | Modelo | F1 macro | Acurácia | Erro (p.p.) |
|---|---|---|---|---|
| 10 pp, quadro 5 s | PINN (6 classes) | 0,650 | 64,9 % | 3,60 |
| 10 pp, quadro 5 s | **Ridge** | **0,904** | **90,4 %** | **0,96** |
| 5 pp, quadro 10 s | PINN (11 classes) | 0,401 | 39,6 % | 4,14 |
| 5 pp, quadro 10 s | **Ridge** | **0,652** | **65,0 %** | **1,84** |

### Matriz de confusão — Ridge, grade de 10 pp, teste (864 sims)

```
 real ↓ \ pred →    50    60    70    80    90   100
       50          138     6     0     0     0     0
       60            5   127    12     0     0     0
       70            0     3   130    11     0     0
       80            0     0     1   135     8     0
       90            0     0     0     5   135     4
      100            0     0     0     0    28   116
```

Acurácia 90,39 % | **100 % dentro de ±1 classe** | F1 macro 0,9043.

### A métrica que realmente importa

O modelo de regressão entrega uma estimativa **contínua**, e é ela a grandeza
física de interesse:

| Dataset | Erro absoluto médio | Mediana | Percentil 90 | R² | Spearman |
|---|---|---|---|---|---|
| 10 pp, quadro 5 s | 2,58 pp | 2,27 pp | 5,18 pp | 0,9645 | 0,9827 |
| 5 pp, quadro 5 s | 2,45 pp | — | — | — | 0,9833 |
| **5 pp, quadro 10 s** | **2,33 pp** | — | — | — | **0,9843** |
| 5 pp, quadro 15 s | 2,50 pp | — | — | — | 0,9820 |

**O erro contínuo é ≈2,3–2,6 pp em todas as configurações.** A acurácia de
classificação é apenas consequência de como esse valor é discretizado:

- arredondar um valor com ±2,4 pp de erro para uma grade de **10 pp** quase
  sempre acerta → 90 % de acurácia;
- para uma grade de **5 pp** (meio passo = 2,5 pp, da ordem do próprio erro)
  acerta ~65 %.

As duas "acurácias" descrevem o mesmo estimador. Isso resolve de forma limpa a
aparente contradição entre os experimentos anteriores.

### Por que a regressão ganha tão claramente

A relação MFCC → degradação é suave e quase monotônica (|r| até 0,999). Tratar o
alvo como N classes independentes **descarta essa estrutura**: a rede precisa
aprender N−1 fronteiras de decisão do zero, a partir de dados limitados. A
regressão regularizada aproveita a suavidade diretamente — é o viés indutivo
correto para o problema.

Vale notar que isso já havia aparecido em 01/09, quando a Ridge foi o único
modelo a generalizar sobre features estatísticas (F1 = 0,209). Naquele momento a
limitação era a representação; com MFCC, o mesmo modelo salta para 0,904.

---

## 3. Conclusões

1. **O gargalo não era a resolução espectral.** Quadros mais longos ajudam por
   reduzir a variância da estimativa de energia por banda, não por resolver o
   deslocamento de ressonância (≈0,04 Hz, abaixo de qualquer quadro testado).
   O ótimo fica em **10 s**.
2. **O modelo final deve ser regressão, não classificação.** Ridge sobre MFCC
   entrega **2,33 pp de erro absoluto médio** (ρ = 0,984), contra 4,14 pp da
   PINN de 11 classes — com um modelo incomparavelmente mais simples,
   determinístico e interpretável.
3. **A métrica a reportar no TCC é o erro em pontos percentuais**, não o F1. O
   F1 depende arbitrariamente da grade escolhida; o erro contínuo, não.

---

## 4. Próximos passos

1. Rodar a regressão também no Estágio 1 (via) para verificar se a simplificação
   se sustenta lá — embora o LSTM já esteja em 0,99 e não haja muito espaço.
2. Testar quadro de 10 s **na grade de 10 pp** (só foi testado em 5 pp);
   pela tendência, deve baixar o erro contínuo de 2,58 para ≈2,3 pp.
3. Reavaliar a PINN como **regressora** (cabeça linear em vez de softmax),
   mantendo o resíduo físico — permitiria testar se os termos physics-informed
   agregam algo quando o viés indutivo já está correto.
4. Manter o ruído de sensor sintético como prioridade: todos esses números são
   limite superior otimista.

---

## Referências

- Código: `Python/Regressao_Degradacao_Pipeline.py`, `Python/gerar_dataset_mfcc.py`
- Dados: `Python/dados/mfcc_5pp_f10/`, `mfcc_5pp_f15/` (30 rodadas cada)
- Modelos: `Python/models/regressao_*/`
- Análises anteriores: `2026-09-02_pinn_mfcc_degradacao.md`,
  `2026-09-02_grade_5pp_resolucao.md`
