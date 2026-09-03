# 03/09/2026 — Teste fora da grade: o sistema mede ou apenas reconhece?

**Código:** `01_CODIGO/analise/Teste_ForaDaGrade.py`
**Dados:** `02_DADOS/processados/features_mfcc/campanha_G_mfcc_fora_da_grade/`
**Figuras:** `fig11_resposta_fora_da_grade.png`, `fig12_erro_fora_da_grade.png`

---

## A dúvida

Todos os resultados até aqui vieram de uma grade fixa: 50, 60, 70, 80, 90 e
100 % de saúde. Isso deixa uma pergunta aberta e incômoda — o sistema **mede** a
degradação, ou apenas aprendeu a reconhecer seis casos de treino?

A distinção não é acadêmica. Uma suspensão real não está em 70 %: está em 73 %,
em 81 %, em qualquer valor. Se os modelos só souberem responder nos pontos da
grade, o trabalho descreve um artefato do experimento e não um instrumento.

## O teste

432 simulações em **55, 63, 73, 81, 88 e 95 %** — nenhum desses valores existe na
grade de treino. Seeds 8000/8100/8200, portanto perfis de via também inéditos.
Nenhum modelo foi retreinado: são exatamente os pesos já salvos.

O teste separa as duas formulações de forma limpa, porque a limitação da
classificação é estrutural e não estatística:

- **Ridge** é regressão — saída contínua, pode responder 73,4;
- **PINN** é classificação — saída é um `argmax` sobre 6 classes, logo só
  consegue devolver 50, 60, 70, 80, 90 ou 100. **73 % é inatingível.**

## Resultado

| deg real | Ridge | erro | PINN | erro | só-assento | erro |
|---|---|---|---|---|---|---|
| 55 | 55,53 | 2,94 | 55,97 | 5,83 | 56,33 | 4,19 |
| 63 | 64,49 | 3,04 | 63,61 | 5,97 | 64,79 | 4,10 |
| 73 | 74,80 | 2,95 | 73,06 | 5,75 | 74,60 | 3,83 |
| 81 | 82,35 | 2,75 | 81,53 | 5,50 | 81,84 | 3,76 |
| 88 | 88,40 | 2,60 | 88,47 | 6,19 | 87,71 | 3,84 |
| 95 | 94,05 | 2,69 | 94,72 | 5,83 | 93,29 | 4,16 |
| **total** | | **2,83** | | **5,85** | | **3,98** |

Valores distintos produzidos nas 432 simulações — **Ridge: 432. PINN: 6.**

## O que isso responde

**A regressão mede.** 2,83 p.p. fora da grade contra 2,58 p.p. dentro dela:
0,25 p.p. de diferença. O modelo interpola entre os níveis vistos porque aprendeu
a relação física — ωₙ ∝ √degf, Equação (7) — e não uma tabela de seis casos.

**A classificação reconhece.** 5,85 p.p., 2,1× pior, e o erro não vem de
imprecisão: vem da quantização. Responder "70 %" para um caso de 73 % já carrega
3 p.p. irredutíveis mesmo com o `argmax` correto. O erro médio da PINN gira em
torno de metade do passo da grade, que é exatamente o esperado.

## A armadilha que quase passou

Na primeira leitura da tabela, a PINN parecia ótima: média 73,06 em 73 %,
81,53 em 81 %. Melhor que a Ridge nesses dois níveis.

É artefato de promediar 70 e 80. **Individualmente, nenhuma predição vale 73.**
A média por nível é uma estatística que esconde por completo a limitação — foi
preciso olhar o erro por amostra e a contagem de valores distintos para enxergá-la.
A Figura 11 mostra isso de forma direta: nuvem contínua à esquerda, faixas
horizontais à direita.

Fica o registro metodológico: em alvo ordinal, **reportar média por nível não
basta**; erro por amostra e cardinalidade da saída são obrigatórios.

## Fecho

Com este teste, as três validações estão completas e concordantes:

| validação | erro do Estágio 2 |
|---|---|
| conjunto de teste interno (864 sims) | 2,58 p.p. |
| cadeia completa em dados externos (48 sims) | 2,43 p.p. |
| fora da grade de treino (432 sims) | 2,83 p.p. |

O desempenho não degrada ao sair do conjunto de treino, ao mudar a origem dos
dados, nem ao pedir valores inéditos. É o argumento mais forte do trabalho a
favor da formulação por regressão, e está escrito em `14_resultados_finais.md`.

**Limite que permanece:** 55–95 % está *dentro* do intervalo de treino
(50–100 %). Isto testa interpolação, não extrapolação. Abaixo de 50 % ou acima de
100 % o comportamento é desconhecido e o modelo linear extrapolaria sem qualquer
garantia física — em produção, saturar a saída no intervalo válido.
