# 14 — Resultados Finais e Validação Externa

> **VERSÃO DEFINITIVA, 15/09/2026.** O relatório passa a reportar o sistema final
> por uma única execução: a da campanha de **velocidades contínuas**
> (`metricas/so_assento_mfcc_vcont.json`, 10/09 13:05) — **3,19 p.p.**, R² 0,949,
> ρ 0,979, 82,52 % exato, 100,00 % em ±1 faixa; Estágio 1 100,00 % no teste
> (99,91 ± 0,15 % em validação cruzada). Referência de dois sensores na mesma
> campanha: **2,26 p.p.** Fora da grade em saúde e velocidade, com os modelos
> definitivos: **3,00 e 2,38 p.p.** (`metricas/teste_fora_da_grade_vcont.csv`). Os
> valores de 3,21 p.p. abaixo são da campanha em grade e ficam como comparação
> entre delineamentos. Ver `04_DIARIO/2026-09-15_versao_definitiva_dos_resultados.md`.
>
> **Validação 2 reexecutada (15/09)** sobre as mesmas 48 condições, regeradas pelo
> simulador corrigido: final **6,53 p.p.** (2,70 sem duas vias trocadas a 20 km/h),
> referência 4,75, genérico 3,42 (`metricas/validacao2_reexecucao_metricas.json`).
> O 3,44 p.p. da Seção 14.3 abaixo é registro histórico **não verificado**.

> **ATUALIZADO EM 10/09/2026.** Duas correções no simulador, conferidas contra
> a base validada `Carro_biod.m`, tornaram obsoletos os números anteriores:
> `Kv` linha 141 (`c3·w`/`c4·w` → `k3·w`/`k4·w`) e `m13` linha 113
> (62,697 → 32,697 kg). As 14 400 simulações foram regeradas e todos os erros
> caíram. A campanha C foi ainda refeita com **velocidades contínuas**, após a
> descoberta de que a grade de seis velocidades escondia um colapso do modelo
> entre seus pontos. Ver `04_DIARIO/2026-09-10_correcoes_simulador_e_grade_de_velocidades.md`.
>
> | configuração | antes | depois |
> |---|---|---|
> | Sistema final — só assento, 10 p.p. | 4,06 p.p. | **3,21 p.p.** |
> | Sistema final — só assento, 5 p.p. | 3,47 p.p. | **2,66 p.p.** (2,23 é o erro após arredondamento) |
> | Referência — dois sensores, 10 p.p. | 2,58 p.p. | **2,25 p.p.** |
> | Referência — dois sensores, 5 p.p. | 2,33 p.p. | **2,10 p.p.** |
> | Fora da grade — Ridge | 2,83 p.p. | **2,47 p.p.** |
> | Fora da grade — só assento | 3,98 p.p. | **3,00 p.p.** |
>
> Com velocidades contínuas o erro do sistema final fica em **3,19 p.p.**, sob
> um teste mais exigente (velocidades do teste ausentes do treino), e a
> varredura de velocidade cai de **32,59 para 4,24 p.p.** de erro médio.
>
> **Revisão de 14/09/2026 — contexto de referência e intervalo de confiança.**
> O sistema final passou a ter linhas de base, teste de permutação e validação
> cruzada por semente (`Python/herbert/linhas_de_base.py`, campanha contínua):
>
> | previsor | erro |
> |---|---|
> | sorteio uniforme em [50, 100] | 18,66 p.p. |
> | média do treino / só `v`,`v²` / só a classe da via | 15,00 p.p. |
> | **cadeia completa, 26 atributos** | **3,19 p.p.** (4,7× melhor que a média) |
> | rótulos embaralhados (5×) | 15,08 ± 0,10 p.p. — sem vazamento |
>
> | validação cruzada, k = 5 | média ± desvio | IC 95 % |
> |---|---|---|
> | acurácia do Estágio 1 | 99,91 ± 0,15 % | 99,78 a 100,00 |
> | erro, classe real | 3,21 ± 0,04 p.p. | 3,17 a 3,24 |
> | erro, classe predita | 3,29 ± 0,11 p.p. | 3,19 a 3,39 |
>
> Consequências: o "100,00 %" do Estágio 1 é da partição de referência, não do
> modelo; diferenças abaixo de ~0,1 p.p. entre configurações não são
> interpretáveis; cada 1 % de erro na classe da via custa ~1 p.p. no Estágio 2.
>
> **Sobre os números da varredura de velocidade.** Os 32,59 → 4,24 p.p. acima
> vêm da primeira varredura (10/09). A varredura refeita em 14/09, com quinze
> velocidades e sementes inéditas, dá **46,74 → 6,82 p.p.** — é a que consta da
> Seção 5.6.3 do relatório na versão 9. **Corrigido na versão 10:** aquela
> varredura usava registros de 20 s, e o erro de 47,58 p.p. do modelo contínuo a
> 20 km/h vinha da duração, não de extrapolação. Com 30 s, a duração do treino,
> a varredura dá **47,16 → 3,81 p.p.** (fora da grade, 76,44 → 3,69), e 3,15 p.p.
> a 20 km/h.
>
> **Campanha fatorial de 14/09 (484 simulações, oito métodos, cascata completa):**
> Ridge MFCC contínuo (chassi + assento) 2,54 · só-assento contínuo 3,12 ·
> genérico 3,36 · PINN (grade) 6,76 · Ridge MFCC referência (grade) 7,84 ·
> LSTM PhysicsAux 13,91 · Ridge estatístico 16,30 · só-assento da Tabela 10
> (grade) 23,70 p.p. Todos os modelos treinados na grade desabam fora dela.
> Ver `erro_por_condicao_resumo.csv`.
>
> **Pendência do teste 2 resolvida em parte:** a contagem de valores distintos
> fora da grade agora está registrada — Ridge **432**, PINN **6**. A linha do
> sistema de sensor único na validação externa segue não reproduzida.

> Seção de fechamento do capítulo **4. RESULTADOS**. Consolida as três
> validações independentes do sistema e o teste que sustenta a escolha da
> formulação por regressão.
> Reprodução: `01_CODIGO/interop/Teste_Final.py`, `01_CODIGO/analise/Teste_ForaDaGrade.py`

---

## 14.1 As três validações

O sistema foi submetido a três testes de generalização progressivamente mais
exigentes. Em nenhum deles qualquer modelo recebeu a classe da via ou o grau de
degradação como entrada — ambos são **preditos**, e os valores reais servem
apenas para calcular as métricas.

| # | Teste | O que verifica | N |
|---|---|---|---|
| 1 | Conjunto de teste interno | Generalização para perfis de via inéditos | 864 |
| 2 | Simulações externas, cadeia completa | Operação a partir do sinal bruto, com a via predita | 48 |
| 3 | **Graus fora da grade de treino** | Se o sistema mede uma grandeza contínua ou apenas reconhece rótulos | 432 |

---

## 14.2 Teste 1 — conjunto de teste interno

Seis campanhas cujos perfis de via nenhum modelo viu (split por rodada).

| Etapa | Métrica | Valor |
|---|---|---|
| Estágio 1 — classe da via | F1 macro | **0,990** |
| Estágio 2 — degradação | Erro absoluto médio | **2,58 p.p.** |
| Estágio 2 — em 6 faixas de 10 p.p. | Acurácia / dentro de ±1 faixa | 90,4 % / **100 %** |
| Estágio 2 | *R*² / ρ de Spearman | 0,965 / 0,983 |

Tabelas completas e a comparação entre os cinco modelos: `12_comparacao_modelos.md`.

---

## 14.3 Teste 2 — cadeia completa em simulações externas

48 simulações no formato de intercâmbio (`05_INTERCAMBIO/`), entrando **apenas**
com os sinais de aceleração `a1`, `a8` e a velocidade. A classe da via é predita
pelo Estágio 1 e é essa predição — não o valor real — que alimenta o Estágio 2.

### Estágio 1

| real ↓ / predito → | A | B | C | D |
|---|---|---|---|---|
| **A** | **12** | 0 | 0 | 0 |
| **B** | 0 | **12** | 0 | 0 |
| **C** | 0 | 0 | **12** | 0 |
| **D** | 0 | 0 | 0 | **12** |

**100,00 %** de acurácia; confiança média do voto majoritário 99,5 %.

### Estágio 2, em cascata

| Modelo | Acurácia | Dentro de ±1 classe | F1 macro | Erro (p.p.) |
|---|---|---|---|---|
| **Ridge MFCC** | **85,42 %** | **100,00 %** | **0,8337** | **2,43** |
| Só-assento | 79,17 % | 100,00 % | 0,7675 | 3,44 |
| PINN MFCC | 52,08 % | 100,00 % | 0,5218 | 4,79 |
| Ridge estatístico | 20,83 % | 72,92 % | 0,1883 | 11,36 |
| LSTM PhysicsAux | 14,58 % | 58,33 % | 0,0929 | 14,59 |

O erro de **2,43 p.p.** em dados totalmente externos é consistente com os
2,58 p.p. do teste interno — a cascata não degrada o desempenho, e o Estágio 1
não introduz erro por acertar 100 %.

---

## 14.4 Teste 3 — graus fora da grade de treino

### O que se testa

Todos os modelos foram treinados em seis níveis discretos (50, 60, 70, 80, 90,
100 %). Um veículo real não tem a suspensão exatamente em 70 %: a degradação é
**contínua**. Se o sistema só souber responder nos valores da grade, é um
artefato do experimento, não um instrumento de medida.

Simularam-se 432 casos em **55, 63, 73, 81, 88 e 95 %** — nenhum deles visto por
qualquer modelo. O teste separa de forma limpa as duas formulações:

- **regressão** (Ridge): saída contínua, pode interpolar entre os níveis vistos;
- **classificação** (PINN): saída é um `argmax` sobre 6 classes, logo só consegue
  devolver valores da grade — 73 % é inatingível por construção.

### Resposta média por nível

| Degradação real | Ridge | erro | PINN | erro | Só-assento | erro |
|---|---|---|---|---|---|---|
| 55 % | 55,53 | 2,94 | 55,97 | 5,83 | 56,33 | 4,19 |
| 63 % | 64,49 | 3,04 | 63,61 | 5,97 | 64,79 | 4,10 |
| **73 %** | **74,80** | **2,95** | 73,06 | 5,75 | 74,60 | 3,83 |
| **81 %** | **82,35** | **2,75** | 81,53 | 5,50 | 81,84 | 3,76 |
| 88 % | 88,40 | 2,60 | 88,47 | 6,19 | 87,71 | 3,84 |
| 95 % | 94,05 | 2,69 | 94,72 | 5,83 | 93,29 | 4,16 |
| **Total** | | **2,83** | | **5,85** | | **3,98** |

![Resposta fora da grade](../03_RESULTADOS/figuras/fig11_resposta_fora_da_grade.png)

![Erro por nível fora da grade](../03_RESULTADOS/figuras/fig12_erro_fora_da_grade.png)

### Leitura

**A regressão interpola; a classificação quantiza.** No gráfico da esquerda a
nuvem de predições da Ridge acompanha a diagonal de forma contínua. No da
direita, as predições da PINN formam **faixas horizontais** — ela só consegue
responder 50, 60, 70, 80, 90 ou 100. Em números: sobre as 432 simulações a Ridge
produziu **432 valores distintos**; a PINN, **6**.

**O erro da regressão fora da grade é praticamente o mesmo de dentro.** 2,83 p.p.
contra 2,58 p.p. — apenas 0,25 p.p. de diferença. A linha pontilhada da Figura 12
mostra que o erro em cada nível inédito fica junto da referência interna. Isto é
a evidência de que o modelo aprendeu a **grandeza física**, e não a reconhecer
seis rótulos.

**A classificação perde 2,1×.** O erro sobe de 2,83 para 5,85 p.p., e a razão é
estrutural, não estatística: mesmo com o `argmax` correto, a resposta "70 %" para
um caso de 73 % já carrega 3 p.p. de erro irredutível. O erro médio da PINN
aproxima-se de metade do passo da grade — exatamente o que se espera de uma
saída quantizada.

**A média da PINN parece boa e não é.** Na tabela, a média das predições da PINN
em 73 % dá 73,06 — aparentemente perfeita. É artefato de promediar 50/60/70/80:
individualmente, nenhuma predição vale 73. Reportar apenas a média por nível
esconderia completamente a limitação; é o erro por amostra que a revela.

**A variante só-assento também interpola** (3,98 p.p.), confirmando que a
propriedade vem da formulação por regressão, não do par de sensores.

---

## 14.5 Síntese das validações

| Teste | Estágio 1 | Estágio 2 (erro) | Observação |
|---|---|---|---|
| Interno (864 sims) | F1 = 0,990 | 2,58 p.p. | perfis de via inéditos |
| Externo, cascata (48 sims) | 100,00 % | 2,43 p.p. | do sinal bruto à predição |
| Fora da grade (432 sims) | 100,00 % | 2,83 p.p. | valores nunca vistos |
| Só-assento, fora da grade | 100,00 % | 3,98 p.p. | um único acelerômetro |

O desempenho é **estável nas três condições**: 2,4 a 2,8 p.p. de erro. Não há
degradação ao sair do conjunto de treino, ao mudar a origem dos dados nem ao
pedir valores fora da grade.

---

## 14.6 Conclusão sobre a formulação

O teste fora da grade encerra a questão levantada na Seção 6.4-d. A superioridade
da regressão sobre a classificação não é apenas de desempenho médio — é de
**natureza da resposta**:

| | Regressão (Ridge) | Classificação (PINN) |
|---|---|---|
| Saídas possíveis | contínuas | 6 valores fixos |
| Erro dentro da grade | 2,58 p.p. | 3,60 p.p. |
| Erro fora da grade | **2,83 p.p.** | **5,85 p.p.** |
| Degradação ao sair da grade | +0,25 p.p. | +2,25 p.p. |
| Responde "73 %"? | **sim** | **não, por construção** |

Para um instrumento de diagnóstico, essa diferença é qualitativa. A classificação
responde "a qual dos seis casos de treino este se parece mais"; a regressão
responde "quanto de saúde resta na suspensão" — que é a pergunta do problema.

---

## 14.7 Limitações que permanecem

1. **Ausência de ruído de medição** nas simulações — a única fonte estocástica é
   a fase do perfil de via. Todos os números são um limite superior otimista
   frente a hardware real. Vale especialmente para a variante só-assento, que
   depende de um único sensor e não tem redundância.
2. **Validação exclusivamente numérica** — sem ensaio em veículo instrumentado.
3. **Degradação em uma única roda**, com rigidez e amortecimento caindo na mesma
   proporção. No desgaste real o amortecedor deteriora mais rápido que a mola, o
   que desacopla ωₙ de ζ e muda a assinatura espectral.
4. **Regime estacionário** — velocidade constante, sem curvas, frenagem ou
   aceleração.
5. **Janela de 30 s** — o método é adequado a diagnóstico periódico, não a
   detecção instantânea.
6. **Faixa de extrapolação não testada.** Os valores fora da grade testados
   (55–95 %) estão *dentro* do intervalo de treino (50–100 %). O comportamento
   abaixo de 50 % ou acima de 100 % permanece desconhecido, e o modelo linear
   continuaria extrapolando sem qualquer garantia física — uma implementação em
   produção deve saturar a saída no intervalo válido.
