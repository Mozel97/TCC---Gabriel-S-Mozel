# Detecção de Degradação de Suspensão Veicular via Aprendizado de Máquina

Trabalho de Conclusão de Curso — **Gabriel S. Mozel**
UFRGS · Engenharia Mecânica · Porto Alegre, RS

---

## Visão geral

O projeto estima a **degradação da suspensão dianteira esquerda** de um veículo em
movimento a partir de vibração, **sem nenhum conhecimento prévio do perfil da
via** — a classe da estrada é predita, não informada.

A planta é um modelo biodinâmico veicular de **20 graus de liberdade**
(Fedatto, 2019): *full car* de 7 GL acoplado a um corpo humano sentado de 13 GL.
Integração por Newmark-β; perfis de via sintetizados conforme a **ISO 8608**
(classes A a D).

---

## A versão final — duas configurações

O sistema foi fechado em **duas configurações**, ambas treinadas, validadas e
testadas em dados externos. A diferença entre elas é **quantos acelerômetros o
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
| **A · completo** | `rms_acc_chassi_win`, `transm_assento`, `kurtosis_assento`, `crest_assento`, `peak_rel_chassi`, `vel_kmh` — **6**, em sequência temporal | 10 MFCC × (média, desvio) × (chassi, assento) = 40, mais `vel_kmh`, `vel_kmh²` e 4 *one-hot* da pista predita — **46** |
| **B · só assento** | 10 MFCC × (média, desvio) do assento = 20, mais `vel_kmh`, `vel_kmh²` — **22** | as mesmas 22, mais 4 *one-hot* da pista predita — **26** |

> `pista` e `deg_pct` são **gabarito**: nenhum modelo os recebe como entrada. A
> classe da via que alimenta o Estágio 2 é sempre a **predita** pelo Estágio 1.

### Desempenho lado a lado

| | A · chassi + assento | B · só o assento |
|---|---|---|
| Sensores exigidos | 2 acelerômetros | **1 acelerômetro (celular)** |
| Hardware a instalar no veículo | 1 (chassi) | **nenhum** |
| **Estágio 1** — acurácia / F1 (teste) | 99,0 % / **0,990** | **100 %** / **1,000** |
| **Estágio 2** — erro absoluto médio | **2,58 p.p.** | 4,06 p.p. |
| Estágio 2 — dentro de ±1 faixa de 10 p.p. | **100 %** | **99,88 %** |
| Estágio 2 — acurácia exata em 6 faixas | 90,4 % | 71,4 % |
| Estágio 2 — *R*² / ρ de Spearman | 0,965 / 0,983 | 0,913 / 0,961 |
| Erro em simulações externas (cascata) | **2,43 p.p.** | 3,44 p.p. |
| Erro em graus fora da grade de treino | **2,83 p.p.** | 3,98 p.p. |

Retirar o acelerômetro do chassi custa **1,5 p.p. de erro** — e a classe da via
fica ainda mais fácil, porque o MFCC do assento carrega a amplitude absoluta que
a transmissibilidade normalizava. Na configuração B o Estágio 1 acerta 100 %, de
modo que **a cascata não perde nada**: predizer a pista dá exatamente o mesmo
resultado que informá-la.

---

## 👉 Comece por `TCC_Final/`

Toda a documentação, dados, modelos, figuras e resultados estão consolidados em
**[`TCC_Final/`](TCC_Final/)**. Esta raiz contém o ambiente de trabalho.

| Onde | O quê |
|---|---|
| **[`TCC_Final/README.md`](TCC_Final/README.md)** | Mapa geral e resultados |
| **[`TCC_Final/TUTORIAL.md`](TCC_Final/TUTORIAL.md)** | Como gerar dados, treinar, validar e testar |
| [`TCC_Final/00_DOCUMENTACAO/`](TCC_Final/00_DOCUMENTACAO/) | 14 documentos: metodologia, equações (1)–(56), resultados, referências |
| [`TCC_Final/03_RESULTADOS/`](TCC_Final/03_RESULTADOS/) | Modelos, logs, métricas e **14 figuras** |
| [`TCC_Final/05_INTERCAMBIO/`](TCC_Final/05_INTERCAMBIO/) | Formato de troca com o MATLAB e teste final |
| [`Python/`](Python/) | Ambiente de execução (venv, scripts, dados via symlink) |
| [`MATLAB/`](MATLAB/) | Código original de simulação, mantido como referência |
| [`diario/`](diario/) | Diário cronológico de desenvolvimento (espelhado em `TCC_Final/04_DIARIO/`) |

---

## As três validações

Nenhum modelo recebe a classe da via ou o grau de degradação como entrada em
qualquer dos testes; ambos são preditos.

| Teste | O que verifica | N | Estágio 1 | Estágio 2 (A) |
|---|---|---|---|---|
| Conjunto de teste interno | Generalização para perfis de via inéditos | 864 | F1 = 0,990 | **2,58 p.p.** |
| Cadeia completa, dados externos | Operação a partir do sinal bruto | 48 | **100,00 %** | **2,43 p.p.** |
| **Graus fora da grade de treino** | Se o sistema **mede** ou apenas **reconhece** | 432 | **100,00 %** | **2,83 p.p.** |

### O teste decisivo — graus que não existem no treino

Todos os modelos foram treinados em seis níveis discretos (50, 60, …, 100 %). Um
veículo real não está em 70 %: está em 73 %. Simulamos 432 casos em **55, 63,
73, 81, 88 e 95 %** — nenhum visto por qualquer modelo.

| Modelo | Erro | Valores distintos produzidos em 432 simulações |
|---|---|---|
| **Ridge, completo (regressão)** | **2,83 p.p.** | **432 — contínuo** |
| Ridge, só assento (regressão) | 3,98 p.p. | contínuo |
| PINN (classificação) | 5,85 p.p. | **6 — apenas a grade de treino** |

O erro da regressão fora da grade é praticamente o de dentro (2,83 contra
2,58 p.p.): o modelo aprendeu a **grandeza física**, não a reconhecer seis
rótulos. A classificação não consegue responder "73 %" **por construção** — e o
erro médio dela tende a metade do passo da grade.

Detalhes e matrizes de confusão:
[`14_resultados_finais.md`](TCC_Final/00_DOCUMENTACAO/14_resultados_finais.md).

---

## Começando

```bash
cd Python
python3 -m venv .venv
./.venv/bin/pip install --index-url https://download.pytorch.org/whl/cpu torch
./.venv/bin/pip install -r requirements.txt
```

Use sempre `./.venv/bin/python` — os pacotes estão só no venv. No VSCode:
`Ctrl+Shift+P` → *Python: Select Interpreter* → `Python/.venv/bin/python`.

```bash
# gerar dados (uma rodada de 144 simulações, ~5 min)
./.venv/bin/python gerar_dataset_mfcc.py 1000 0

# treinar as duas configurações finais (~2 s cada)
./.venv/bin/python Regressao_Degradacao_Pipeline.py mfcc 10   # A · completo
./.venv/bin/python Pipeline_SoAssento.py                      # B · só assento

# comparar todos os modelos e gerar as figuras 1–10
./.venv/bin/python Comparacao_Modelos.py

# figuras 11–12 (fora da grade) e 13–14 (espectro e MFCC)
./.venv/bin/python Teste_ForaDaGrade.py
./.venv/bin/python Figuras_Espectro_MFCC.py

# rodar a cadeia completa em simulações externas (roda A e B juntas)
./.venv/bin/python Teste_Final.py ../TCC_Final/05_INTERCAMBIO/exemplos
```

---

## Scripts

### Simulação e dados
| Script | Função |
|---|---|
| `DoE_Simulacoes.py` | Plano de experimentos (4 pistas × 6 velocidades × 6 degradações) e integrador de Newmark-β |
| `perfilestrada.py` | Síntese de perfil de via ISO 8608 |
| `gerar_dataset_mfcc.py` | Simula e extrai MFCCs direto do sinal bruto, sem gravar `.npz` |

### Modelos
| Script | Tarefa | Estado |
|---|---|---|
| `Regressao_Degradacao_Pipeline.py` | Degradação — Ridge sobre 46 features MFCC | **final · configuração A** |
| `Pipeline_SoAssento.py` | Via **e** degradação apenas com o assento | **final · configuração B** |
| `LSTM_PhysicsAux_Pipeline.py` | Via + degradação, perdas auxiliares (Ott et al., 2025) | **Estágio 1 da configuração A** |
| `PINN_Degradacao_Pipeline.py` | Degradação — rede com perdas ordinal e física | comparação |
| `Degradacao_Classificador_Pipeline.py` | Degradação — Ridge sobre estatísticas | linha de base |
| `LSTM_Pipeline.py` / `NARX_Pipeline.py` | Pipelines originais | ⚠ ver nota abaixo |

### Análise e interoperabilidade
| Script | Função |
|---|---|
| `Comparacao_Modelos.py` | Reavalia todos os modelos — figuras 1 a 10 |
| `Teste_ForaDaGrade.py` | Teste em graus inéditos (55…95 %) — figuras 11 e 12 |
| `Figuras_Espectro_MFCC.py` | Espectro e pipeline MFCC — figuras 13 e 14 |
| `Teste_Final.py` | Cadeia completa sobre simulações externas, com matrizes de confusão |
| `interop_csv.py` | Formato CSV de troca com o MATLAB |
| `exportar_csv_intercambio.py` | Converte `.npz` para o formato de troca |
| `Inferencia_Dados.py` | Inferência dos pipelines originais em campanhas independentes |

> ⚠ **Os pipelines LSTM/NARX originais usam `rms_acc_cerebro_win`** — aceleração
> da cabeça (DOF 20), que **não é mensurável em campo**. Eles não participam do
> teste final por esse motivo. Mantidos para efeito de comparação histórica.

---

## Trocando simulações com o MATLAB

Formato simétrico: um CSV por simulação, com `a1`, `a8`, `vel_kmh`, `pista`,
`deg_pct` e `fs`. `pista` e `deg_pct` são **gabarito** — nenhum modelo os recebe.

**A coluna `a1` é opcional.** Sem ela, o arquivo ainda roda na configuração B
(só assento) — que é justamente o cenário de quem só tem o celular.

```bash
# exportar simulações para enviar
./.venv/bin/python exportar_csv_intercambio.py dados/resultados_fixedphase /tmp/envio --n 20

# teste cego (sem gabarito de degradação)
./.venv/bin/python exportar_csv_intercambio.py dados/resultados_10 /tmp/cego --n 20 --cego

# rodar sobre o que foi recebido — roda as duas configurações
./.venv/bin/python Teste_Final.py /tmp/recebido
```

Especificação completa e o trecho de MATLAB para gerar os arquivos:
[`TCC_Final/05_INTERCAMBIO/README.md`](TCC_Final/05_INTERCAMBIO/README.md).

---

## Achados metodológicos

1. **A representação pesa mais que o modelo.** O mesmo modelo vai de F1 = 0,209
   para 0,904 ao trocar features estatísticas por MFCC. A degradação escala `k₁` e
   `c₁` pelo mesmo fator, logo `ωₙ ∝ √d` e `ζ ∝ √d` — o efeito é **espectral**, e
   descritores no tempo são cegos a ele (|r| ≈ 0,15 contra 0,999 do MFCC).
2. **O RMS não é só fraco: ele satura.** Entre 100 % e 50 % de saúde o RMS do
   assento cai apenas 3,1 %, e os casos de 60 % e 50 % produzem o *mesmo* valor.
   Nenhum classificador separa duas classes que compartilham o valor da feature.
   O centroide espectral, na mesma comparação, cai 17 % de forma monotônica.
   Figura 13.
3. **Não existe um "pico que desliza".** Há **dois modos** do corpo do veículo
   (≈1,2 e ≈1,8 Hz) e a degradação faz a energia **migrar** de um para o outro.
   A frequência de pico assume só dois valores em seis níveis — descontínua e,
   por isso, uma feature ruim apesar de intuitiva.
4. **Delineamento experimental.** Sortear um perfil de via por simulação
   mascarava o efeito da degradação; fixá-lo por grupo (via, velocidade) o revela.
   Descoberto ao verificar a conversão MATLAB→Python.
5. **Regressão vence classificação — e a diferença é qualitativa.** Fora da grade
   de treino a regressão mantém o erro (2,83 contra 2,58 p.p.) enquanto a
   classificação dobra (5,85 p.p.), porque só consegue emitir os seis valores que
   viu. Uma responde "quanto resta da suspensão"; a outra, "com qual dos seis
   casos de treino este mais se parece".
6. **Conhecimento na perda vale mais quando falta dado.** A penalidade ordinal
   ajuda no regime escasso; os termos physics-informed reduzem a variância entre
   inicializações (≈3×) mais do que elevam a média.
7. **Um sensor irreal invalidava os modelos iniciais** — só detectado ao tentar
   rodá-los em dados externos.
8. **Um único acelerômetro basta.** A configuração B sobe o erro de 2,58 para
   4,06 p.p., mas mantém 99,88 % das predições dentro de uma faixa e acerta
   100 % da classe da via. O custo marginal de hardware passa de baixo a **nulo**.

---

## Limitações

- As simulações **não têm ruído de medição**: a única fonte de aleatoriedade é a
  fase do perfil de via. Os resultados são um limite superior otimista frente a
  hardware real — o que vale em dobro para a configuração B, que não tem
  redundância de sensor.
- Validação exclusivamente numérica — sem ensaio em veículo instrumentado.
- Degradação em uma única roda, com rigidez e amortecimento caindo na mesma
  proporção (no desgaste real o amortecedor deteriora mais rápido).
- Regime estacionário: velocidade constante, sem curvas nem frenagem.
- Janela de 30 s: adequado a diagnóstico periódico, não a detecção instantânea.
- Os graus testados fora da grade (55–95 %) estão **dentro** do intervalo de
  treino: isso valida **interpolação**, não extrapolação. Abaixo de 50 % ou acima
  de 100 % o comportamento é desconhecido.

Lista completa e priorizada de melhorias:
[`TCC_Final/00_DOCUMENTACAO/07_replicacao.md`](TCC_Final/00_DOCUMENTACAO/07_replicacao.md).

---

## Referência principal

OTT, L. et al. **Physics-informed Auxiliary Losses for Learning Generalisable
Diagnostic Models for Suspension Dampers.** IEEE Intelligent Vehicles Symposium
(IV), 2025. Bibliografia completa em
[`TCC_Final/00_DOCUMENTACAO/09_referencias.md`](TCC_Final/00_DOCUMENTACAO/09_referencias.md).
