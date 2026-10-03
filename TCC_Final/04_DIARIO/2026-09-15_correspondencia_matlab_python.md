# 15/09/2026 (5) — Correspondência MATLAB–Python: o texto passa a afirmar só o que foi conferido

Apontamento da revisão: *"Equivalência MATLAB–Python afirmada além da evidência.
O objetivo específico da 1.2 ainda diz 'verificando a equivalência numérica', e a
B.5 diz que a conferência 'confirmou a equivalência'. O teste V3 continua não
feito."*

**Escopo desta passada: só texto.** Nenhum experimento novo. O teste V3 (rodar
MATLAB e Python com os mesmos parâmetros e a mesma fase de via e comparar as
séries ponto a ponto) **não será feito neste trabalho**. Fica declarado como
limitação (6.4) e como trabalho futuro (6.5), o que o texto já fazia.

---

## 1. O que havia de errado

| onde | problema |
|---|---|
| 1.2, objetivo específico | "verificando a equivalência numérica" — nunca houve comparação de respostas |
| 3.1, título e texto | "Verificação Numérica"; "a conversão foi verificada" |
| 6.4 | "a correspondência … foi estabelecida comparando parâmetros" — "estabelecida" é forte demais |
| B.5, texto | "confirmou a equivalência entre as implementações" |
| **B.5, desatualizada** | dizia que a correção do `Kv` "implicaria regerar as 14 400 simulações, e não foi realizada" — **foi realizada em 10/09** |
| **B.5, título** | "Anomalia herdada do modelo original", enquanto o próprio texto concluía que **não** era herdada |
| **m13 sem destino** | 5.8.1 e A.10 citam "as correções de `Kv` e `m13` descritas no Apêndice B", mas o m13 não aparecia em lugar nenhum do apêndice |
| B.7 | "a equivalência … foi estabelecida por conferência" |

E um fato que o texto omitia: o Python **diverge de propósito** do MATLAB em dois
pontos, a massa do segmento 13 (32,697 contra 62,697 kg) e o passo de integração
(1 ms fixo contra `1/(10·v·nmax)`). Sem essas duas escolhas, as implementações não
dariam a mesma resposta nem mesmo com a conversão perfeita.

## 2. O que mudou

Cópia anterior em `LATEX_TCC/TCC_artefato_revisado.html.bak-antes-matlab-python`.

| onde | agora |
|---|---|
| 1.2 | "conferindo parâmetros, matrizes e índices de graus de liberdade contra o código de origem" |
| 3.1 | título "Conversão do Simulador e Conferência da Implementação"; "a conversão foi conferida"; a ressalva ganha as duas diferenças deliberadas (passo de integração, 2.2.1; massa do segmento 13, B.5) |
| 6.4 | "Correspondência … conferida no código, não por execução"; a comparação por execução "não foi realizada … e está fora do escopo deste trabalho"; as duas diferenças deliberadas |
| B.5 | reescrita: "Divergências da conversão e sua correção". Descreve a conferência como de código; o `Kv` (1 404,7 no lugar de 63 437,5 e 36 975,0, introduzido pela conversão); o m13 (62,697 ativo na base, 32,697 comentado; só 32,697 fecha os ~90 kg; a implementação independente da 5.8.3 usa o mesmo valor); a correção de 10/09 com as 14 400 simulações regeradas; o efeito (+10,8 %, +4,7 %, +15,2 % no RMS do assento) |
| B.7 | "a correspondência … apoia-se apenas na conferência de matrizes e parâmetros" |

A referência "correções de `Kv` e `m13` descritas no Apêndice B", na 5.8.1 e no
A.10, passou a ter destino.

## 3. O que continua valendo

- A limitação da 6.4 (um erro no laço de integração ou na síntese do perfil que
  preservasse as matrizes não seria capturado) permanece, e é a ressalva de maior
  alcance sobre a base numérica.
- O arquivo `01_CODIGO/simulacao/DoE_Simulacoes.m` e a base `Carro_biod.m`
  **mantêm 62,697 kg**. Decisão: não alterar a implementação de origem, que está
  preservada justamente para rastrear a conversão. A divergência fica
  documentada na B.5.

Fonte dos números: `2026-09-10_correcoes_simulador_e_grade_de_velocidades.md`, seção 2.
