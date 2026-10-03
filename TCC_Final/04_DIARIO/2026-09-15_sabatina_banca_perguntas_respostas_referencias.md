# 15/09/2026 — Sabatina simulada: perguntas da banca, respostas, referências e o que fazer

Sessão de preparação para a defesa. O trabalho foi submetido à banca descrita
em `Revisor/prompt.txt`: um professor titular de dinâmica veicular, vibrações e
aprendizado de máquina, que ataca fraquezas reais com física correta, não
aceita adjetivo como resposta e dá o ponto quando a resposta é quantitativa. As
oito linhas de ataque do prompt (A a H) foram percorridas uma a uma.

A diferença em relação à revisão de 14/09 é que **cada pergunta foi respondida
com número**. Onde o repositório não tinha o número, ele foi produzido hoje por
`01_CODIGO/analise/Sabatina_Confundidores.py` (≈ 7 min; saídas em
`03_RESULTADOS/metricas/sabatina_*.csv`).

**O dia em três frases.**

1. **O sistema não enxerga amortecedor gasto.** Com só o amortecedor a 50 %, o
   sistema final lê **97 % de saúde**. O que ele mede é a mola.
2. **O Estágio 2 lê nível de energia, a ≈ 16 p.p. por dB no assento.** Tudo o
   que muda o nível sem mudar a suspensão vira degradação: ganho do sensor,
   pressão do pneu, carga, massa do ocupante, fixação do celular.
3. **A cascata não quebra na passagem entre estágios; quebra entre as classes
   de via.** Uma rugosidade a meio degrau entre B e C custa **45 a 52 p.p.** Vias
   reais não se distribuem em quatro níveis discretos.

---

## 0. Como ler esta entrada

Cada linha de ataque segue o mesmo roteiro:

| campo | o que contém |
|---|---|
| **Pergunta** | como a banca vai formular, na voz dela |
| **Onde dói** | a fraqueza real, com a seção do texto que a expõe |
| **Resposta que se sustenta** | o que dizer, com número e física |
| **Réplica da banca** | onde a resposta ainda cede, para não ser pego de surpresa |
| **Existe solução? Por que não foi usada?** | o que a literatura já faz e por que o TCC não fez |
| **Onde ler** | livro ou artigo, com o capítulo quando cabe |
| **Ação** | o teste que fecha a questão, com a identificação do catálogo de 14/09 |

As referências completas estão na Seção 7. As marcadas com ⚠ precisam ser
conferidas na fonte antes de entrar no texto.

---

## 1. Números novos produzidos hoje

Condição comum, salvo indicação: vias B e C, 80 km/h, sementes 940 001 a
940 003 (fora de todo treino), saúde 100, 75 e 50 %; seis registros por
célula. Os dois modelos são os de `06_EXEMPLOS/diagnosticar.py`: o **final**
(`so_assento_mfcc_vcont`, o do Resumo) e o **genérico** (treinado com taxa,
duração e ruído sorteados).

### 1.1 Referência nesta condição

| modelo | viés médio | erro médio | acerto da via |
|---|---|---|---|
| final | −1,8 p.p. | 3,1 p.p. | 100 % |
| genérico | −1,2 p.p. | 3,2 p.p. | 100 % |

Nas tabelas abaixo, **Δ** é o viés da condição menos esse viés de referência.
É o efeito do fator, descontada a compressão de escala que o modelo já tem.

### 1.2 Mola e amortecedor separados (teste F1 do catálogo)

Análise modal (`sabatina_modal.csv`):

| caso | modo 2 (rolagem/arfagem) | ζ do modo 2 ≈ | modo 8 (salto da roda 1) |
|---|---|---|---|
| íntegro | 1,603 Hz | 0,105 | 9,30 Hz |
| k e c a 50 % (Eq. 10 do texto) | 1,362 Hz (−15,0 %) | 0,093 | 8,54 Hz |
| **só k a 50 %** | 1,362 Hz (−15,0 %) | 0,144 | 8,54 Hz |
| **só c a 50 %** | **1,603 Hz (0,0 %)** | **0,078 (−25 %)** | **9,30 Hz** |

O ζ vem dos autovalores do sistema em espaço de estados, associados aos modos
pela ordem de |λ|. É indicativo, não exato.

O que os modelos treinados leem (`sabatina_confundidores_resumo.csv`):

| saúde real | só amortecedor: final / genérico | só mola: final / genérico |
|---|---|---|
| 75 % | **95,4 / 94,8 %** | 77,0 / 78,0 % |
| 50 % | **97,2 / 96,0 %** | 56,1 / 58,7 % |

Quando só o amortecedor degrada, o RMS do assento **sobe** 16 % (1,029 contra
0,888 m/s² do íntegro) e o modelo lê "suspensão saudável".

### 1.3 A sensibilidade ao nível: ≈ 16 p.p. por dB

Teste de ganho (`sabatina_extra_resumo.csv`): o mesmo sinal multiplicado por um
fator, sem nenhuma mudança de forma espectral.

| ganho do sensor | Δ final | Δ genérico |
|---|---|---|
| +3 % | +4,0 p.p. | +3,9 p.p. |
| −3 % | −4,1 p.p. | −4,0 p.p. |
| +5 % | +6,6 p.p. | +6,5 p.p. |
| −5 % | −6,9 p.p. | −6,8 p.p. |

Isso dá **1,35 p.p. por 1 % de ganho, ou 15,6 p.p./dB**. O mesmo número sai por
outra via, dos coeficientes da Ridge do sistema final:

| atributo (padronizado) | coeficiente |
|---|---|
| `c0_mean` | **+187,5** |
| `c1_mean` | **+124,7** |
| `v` | −65,5 |
| classe A / D | +61,0 / −60,8 |
| classe B / C | +20,3 / −20,5 |
| soma dos \|coef.\| dos 10 `c*_std` | **2,9** |

Trocar a classe de via para a vizinha desloca a predição em ≈ 94 p.p. O degrau
de classe vale 6,02 dB, e **94 / 6,02 = 15,6 p.p./dB**, o mesmo número do teste
de ganho. O Estágio 2 é, em boa parte, um medidor de nível no assento
normalizado pela classe e pela velocidade. Os dez desvios-padrão por quadro não
contribuem com nada: dos 26 atributos, 16 trabalham.

A degradação real de 100 → 50 % baixa o nível do assento em 0,81 dB. Pela
regra, isso responde por ≈ 13 dos 50 p.p. O restante (≈ 3/4) vem da **forma**
(`c1`, `c3`, …). O sinal de forma existe, mas o canal de nível entra sem
filtro nenhum.

### 1.4 Fatores não controlados (testes F4, F6, R4, R7 e F8)

| condição | nível no assento | Δ final | previsto por 15,6 p.p./dB | erro final / genérico | via certa (final) |
|---|---|---|---|---|---|
| ocupante 60 kg (massas escaladas) | +0,36 dB | **+5,9** | +5,7 | 5,1 / 5,7 | 100 % |
| ocupante 110 kg | −0,31 dB | **−2,2** | −4,9 | 4,3 / 3,8 | 100 % |
| pneu com rigidez −20 % | −0,94 dB | **−15,3** | −14,8 | 17,1 / 12,6 | 100 % |
| carga +150 kg na massa suspensa | −0,46 dB | **−9,2** | −7,2 | 11,0 / 10,0 | 100 % |
| velocidade informada 75 (real 80) | — | +5,4 | — | 4,8 / 3,7 | 100 % |
| velocidade informada 85 (real 80) | — | −5,0 | — | 6,8 / 4,1 | 100 % |
| buraco 3 cm × 1 m, um no registro | — | −7,0 | — | **14,1** / 4,1 | 89 % |
| celular sobre espuma, 25 Hz, ζ = 0,10 | — | +9,4 | — | 7,9 / 6,9 | 100 % |
| celular sobre suporte, 6 Hz, Q ≈ 3,3 | — | +44,7 | — | **43** / 52 | 78 % |
| celular sobre suporte, 4 Hz, Q = 2 | — | +74,5 | — | **73** / 90 | **0 %** |

A regra de 15,6 p.p./dB prevê o viés do pneu, do ocupante leve e da carga dentro
de 2 p.p. **Não** se aplica a mudanças de forma, como a do amortecedor ou a da
fixação do celular.

### 1.5 Rugosidade entre as classes (bloco `via`)

`G_d(n_0) = 4^(c_n+1)·10⁻⁶` com `c_n` contínuo entre B (2) e C (3).
Arquivo `sabatina_via_intermediaria_resumo.csv`.

| c_n | nível relativo a B | classe atribuída | viés final (saúde 100 / 75 / 50) |
|---|---|---|---|
| 2,25 | +1,5 dB | B, B, B | **+18,9 / +23,9 / +22,6** |
| 2,50 | +3,0 dB | oscila B/C | erro de **52 / 49 / 48 p.p.** |
| 2,75 | −1,5 dB abaixo de C | C, C, C | **−28,4 / −23,3 / −24,6** |

O genérico erra o mesmo. Se a rugosidade real se distribui uniformemente dentro
de cada faixa de classe, o desvio médio em relação ao centro é de 1,5 dB. Isso
dá **≈ 20–25 p.p. de erro esperado só pela rugosidade**, uma ordem de grandeza
acima dos 3,21 p.p. do Resumo.

### 1.6 Validade do modelo linear: o pneu sai do chão? (bloco `dlc`)

Coeficiente de carga dinâmica do pneu dianteiro esquerdo, DLC = σ(F_pneu)/F_estática,
no domínio da frequência com o mesmo espectro de via e a mesma coerência entre
trilhas do simulador (`sabatina_dlc.csv`). A última coluna é a fração do tempo
em que o modelo linear pede força de **tração** no pneu, P(F < 0) = Φ(−1/DLC).
No veículo real, isso é perda de contato.

| via, velocidade | DLC (íntegro / 50 %) | P(F_pneu < 0) | curso 3σ da suspensão |
|---|---|---|---|
| A a C, até 120 km/h | ≤ 0,27 / ≤ 0,31 | ≤ 0,06 % | ≤ 42 / 56 mm |
| D, 40 km/h | 0,31 / 0,35 | 0,05 / 0,23 % | 48 / 66 mm |
| **D, 80 km/h** | **0,44 / 0,50** | **1,2 / 2,3 %** | **70 / 92 mm** |
| **D, 120 km/h** | **0,54 / 0,62** | **3,2 / 5,3 %** | **85 / 111 mm** |

### 1.7 A mola cedida muda a atitude estática (bloco `modal`)

| k₁ | rolagem estática | arfagem estática | assento | carga estática no pneu DE |
|---|---|---|---|---|
| 100 % | −0,23° | −1,58° | −132 mm | 5 877 N |
| 75 % | −0,66° | −1,38° | −140 mm | 5 653 N |
| 50 % | **−1,43°** | **−1,04°** | **−153 mm** | 5 260 N |

Uma mola enfraquecida inclina a carroceria em **1,2°** de rolagem. Um
inclinômetro de celular resolve décimos de grau. É um sinal DC, e o pipeline
o descarta: o banco mel começa em 0,5 Hz.

### 1.8 Newmark: alongamento de período no passo adotado (1 ms)

Regra trapezoidal (aceleração média): Ω̄ = 2·arctg(Ω/2), com Ω = ω·Δt.

| modo | pontos por período | alongamento do período |
|---|---|---|
| 1,6 Hz (modo 2) | 625 | 0,001 % |
| 9,3 Hz (salto) | 108 | 0,03 % |
| 59,8 Hz (modo 19) | 16,7 | 1,2 % |
| 114 Hz (GL 19 **isolado**) | 8,8 | 4,1 % |
| **237,3 Hz (modo 20, maior autovalor)** | **4,2** | **16 %** |

---

## 2. Onde a própria banca erra — pontos que o aluno pode ganhar

Uma banca justa aceita correção feita com número. O prompt tem cinco premissas
que não conferem com o trabalho:

| premissa do prompt | o que o trabalho mostra | quem ganha o ponto |
|---|---|---|
| "Δt fixo em 0,5 ms" | O texto (2.2.1) e o código (`dt = 0.001`) usam **1 ms** | o aluno, **mas** perde outro: ver 3.B |
| "amortecimento de Rayleigh" | `C` é montada de **amortecedores discretos** (`Cv`, `Cb`); não é proporcional, os modos são complexos | o aluno: C é simétrica e semidefinida positiva, o sistema é dissipativo, e a estabilidade física vale sem Rayleigh |
| "celular sobre espuma ressoa em 4–8 Hz" | Celular **sozinho** sobre a espuma: k ≈ E·A/t; com E ≈ 20–60 kPa ⚠, A ≈ 0,01 m², t ≈ 0,06–0,1 m, k ≈ 2–10 kN/m, e m ≈ 0,2 kg → **≈ 16–35 Hz**. 4–8 Hz é o celular **no bolso**, sobre o ocupante (ressonância do corpo sentado em 4–6 Hz; Fairley e Griffin, 1989) | empate: os dois casos fazem mal (Seção 1.4: 25 Hz → +9 p.p.; 4–6 Hz → 43–90 p.p.) |
| "pressão do pneu e carga mudam o RMS da ordem de um degrau de classe" | Pneu −20 %: **−0,94 dB**; carga +150 kg: **−0,46 dB**; degrau de classe: **6,02 dB**. O Estágio 1 acertou 100 % em todos | o aluno, no Estágio 1. A banca, no Estágio 2: −15 e −9 p.p. |
| "entre 25 e 35 km/h o Estágio 2 vai a 180 p.p." | Era o delineamento antigo, de seis velocidades. Com velocidade contínua e 30 s, a varredura dá 3,15 p.p. a 20 km/h (5.6.3) | o aluno, desde que admita a sensibilidade à duração: 33,5 p.p. com 20 s a 20 km/h |

---

## 3. As oito linhas de ataque

### A. O mecanismo: rigidez e amortecimento degradados juntos

**Pergunta.** "Sua Equação 10 aplica o mesmo `d` à mola e ao amortecedor, e todo
o método se apoia no deslocamento de ωₙ ∝ √k. Amortecedor gasto perde
amortecimento; a mola continua com a mesma rigidez. Com `d` só em `c`, o modo 2
se move? Quanto dos seus 3 p.p. vem de ωₙ e quanto de Q? Mostre que o método
sobrevive."

**Onde dói.** A Seção 6.4 admite a simplificação em uma frase ("desacopla ωₙ de
ζ"), mas nunca a quantifica, e o título fala em "degradação de suspensão". A
Equação 10 cita Ott et al. (2024) como apoio à perda conjunta. ⚠ Conferir se
eles degradam k e c juntos ou só a curva força–velocidade do amortecedor.

**Resposta que se sustenta.** Não sobrevive, e hoje isso tem número (Seção 1.2).
Com só o amortecedor a 50 %, o modo 2 fica em 1,603 Hz, o ζ cai ≈ 25 % e o
sistema lê 97 % de saúde. Com só a mola a 50 %, lê 56 %. Quase toda a
capacidade de discriminação vem de k. A de c é nula, ou até contrária: o
amortecedor gasto **aumenta** o RMS do assento em 16 %, e a regra de nível da
Seção 1.3 empurra a leitura para "saudável".

A informação sobre c não some do sinal. ζ de 0,105 para 0,078 eleva o pico do
modo 2 em ≈ 20·log(0,105/0,078) ≈ 2,6 dB. Mas isso fica no **mesmo canal de
nível** que a via, o pneu, a carga e o ganho do sensor ocupam (Seção 1.4). Um
modelo retreinado com c independente pode aprender, e terá de separar 2,6 dB de
pico de um ruído de nível que chega a 1 dB só com pneu e carga.

Há um segundo problema, do lado da mola. Molas helicoidais não perdem 50 % de
rigidez em serviço: k = G·d⁴/(8·D³·n_a) depende da geometria (Wahl, 1963). Mola
falha por **assentamento** (perda de altura livre, com a rigidez quase intacta)
ou por **fratura** (perda de espiras ativas, em que k até sobe). O caso
"k × 0,5" corresponde a mola quebrada ou bolsa pneumática vazando, e não a
desgaste. Assentamento muda a atitude estática, não a dinâmica linear (Seção
1.7), e o pipeline descarta o DC.

A frase que responde: *"Em d aplicado só a c, o sistema lê 97 % para um
amortecedor a 50 %: o método, como treinado, detecta perda de rigidez da mola,
não desgaste de amortecedor. A informação de amortecimento está no sinal como
~2,6 dB de pico no modo 2, mas no mesmo canal de nível contaminado pela via e
pelo sensor."*

**Réplica da banca.** "Então o título deveria ser 'detecção de perda de rigidez
da mola dianteira esquerda'. E a mola real não perde rigidez. Qual falha real
seu sistema detecta?" A resposta honesta: mola quebrada, ou suspensão
pneumática com vazamento. Assentamento só pelo DC, que o método não usa.

**Existe solução? Por que não foi usada?**
- *Identificação paramétrica com modelo* de k e c por roda, a partir de sinais de
  série (ESC, altura de rodagem): escola de Isermann (Weispfenning e Isermann,
  1997; Börner et al., 2002 ⚠). Não foi usada porque exige sensor no veículo, o
  que o título exclui.
- *Análise modal operacional* (só saída): SSI por referência (Peeters e De Roeck,
  1999; Brincker e Ventura, 2015) estima fᵢ **e ζᵢ** por modo, e ζ é exatamente o
  que o amortecedor muda. O custo é uma variância alta na estimativa de ζ
  (tipicamente dezenas de por cento com registros curtos ⚠), que precisa ser
  quantificada contra a mudança de 25 %.
- *Resposta transiente* a excitação conhecida (lombada, frenagem), com
  decremento logarítmico: é o ensaio de oficina (EUSAMA/Boge ⚠) levado ao
  movimento.
- *Aprendizado com defeitos reais de amortecedor*: Zehelein et al. (2020), já
  citado. Eles treinam com amortecedores defeituosos, não com k × d, e é o
  contraponto mais direto.
- Por que o TCC não fez: a parametrização por um único `d` veio do simulador de
  base e de Ott et al. (2024), e o trabalho priorizou uma variável de saída.
  Explicável, mas o texto precisa dizer o que isso custa.

**Onde ler.** Dixon, *The Shock Absorber Handbook*, sobre modos de falha e
degradação de amortecedores; Wahl, *Mechanical Springs*, sobre rigidez e
relaxação de molas; Gillespie, *Fundamentals of Vehicle Dynamics*, cap. 5
(*ride*); Isermann (2006, 2011); Brincker e Ventura (2015).

**Ação.** F1 **executado em parte hoje** (resultado negativo). Para fechar:
campanha com `d_k` e `d_c` independentes (grade 2D), Ridge com duas saídas e
erro reportado **separadamente** para cada uma. ~2 h de simulação. No texto:
levar o número para 6.4 e **reformular o Resumo**.

---

### B. Linearidade e Newmark

**Pergunta 1.** "Um integrador incondicionalmente estável não mascara
instabilidade física, mas só porque seu sistema é linear e, por construção,
não pode se comportar mal. Suspensão degradada tem salto de roda com perda de
contato do pneu e abertura de válvula do amortecedor. Justifique a linearidade
**no caso degradado**."

**Onde dói.** Nenhum lugar do texto verifica se o regime simulado respeita as
hipóteses do modelo linear. O pneu é uma mola bilateral: puxa o carro para o
chão quando deveria sair dele.

**Resposta que se sustenta.** Com número (Seção 1.6): a linearidade é
defensável nas classes A a C em toda a faixa de velocidade (DLC ≤ 0,31;
tração no pneu em ≤ 0,06 % do tempo). **Não é** defensável na classe D a partir
de 80 km/h: DLC de 0,44 a 0,62, com tração em 1,2 a 5,3 % do tempo, e curso 3σ
de 70 a 111 mm, da ordem do curso até o batente em veículos de passeio
(⚠ conferir para o veículo de Fedatto). O pior caso é exatamente o degradado. A
classe D é ¼ das simulações e, com velocidade uniforme em 20–120 km/h, ≈ 40 %
delas estão acima de 80 km/h: **≈ 10 % do conjunto de treino está num regime
fisicamente inválido para o modelo.**

Sobre o amortecedor: amortecedores reais são assimétricos (extensão mais dura
que compressão, tipicamente de 2 a 3 vezes ⚠) e degressivos, com válvula de
alívio (Dixon, 2007; Duym, 2000). A assimetria gera 2º harmônico, e a soma de
modos gera intermodulação. O MFCC é um descritor de magnitude e não quebra com
isso, mas a leitura modal da Seção 2.4 deixa de valer.

**Réplica da banca.** "Então retire a classe D das afirmações, ou modele o
contato unilateral." Correto: o menor custo é restringir o domínio declarado a
A–C. Modelar contato exige integrador não linear (Newton por passo) e muda o
simulador de base.

**Pergunta 2.** "Seu Δt é ditado por um modo de 114 Hz do ocupante. O corpo
inteiro ressoa abaixo de ~15–50 Hz. Esse modo é físico, ou artefato do modelo
de parâmetros concentrados que você deixa 'contaminar o descritor do assento'?"

**Onde dói — e é pior do que a banca sabe.** A Seção 2.2.1 se contradiz duas vezes:
1. Diz que o GL 19 "impõe Δt ≤ 0,88 ms" e, dois parágrafos depois, "adota-se
   Δt = 1 ms, o que satisfaz a Equação 5". **Não satisfaz**: 1 ms dá 8,8 pontos
   por período a 114 Hz.
2. A Equação 5 define f_max como o **maior autovalor** do problema generalizado.
   Ele não é 114 Hz; 114,1 Hz é o GL 19 isolado, √(1,8·10⁶/3,5)/2π. O maior
   autovalor do modelo acoplado é **237,3 Hz** (modo 20, GL 18-19-20, em
   `modos_20gl.csv`). Pela equação do próprio texto, **Δt ≤ 0,42 ms**.

**Resposta que se sustenta.** Reescrever o critério pela banda que o descritor
usa, e mostrar que é suficiente (Seção 1.8). A regra trapezoidal não tem
amortecimento numérico: os modos altos mantêm a amplitude e erram só a
frequência (16 % a 237 Hz). O banco mel vai até 50 Hz, onde o pior erro é de
1,2 % (modo de 59,8 Hz, já fora da banda). Os modos de diagnóstico (1,4–9,3 Hz)
têm erro abaixo de 0,03 %. A convergência da Figura 3 confirma: 0,07 a 0,47
unidades de descritor a 1 ms. O critério honesto é "Δt tal que os modos **na
banda de análise** tenham ≥ 10 pontos por período, verificado por
convergência", não "o modo mais rápido".

Os modos de 60 e 237 Hz são artefatos do modelo de parâmetros concentrados: uma
cabeça de 1,5 kg sobre 156 kN/m e 3,5 kg sobre 1,8 MN/m. O corpo sentado ressoa
em 4–6 Hz, com um segundo pico em 8–12 Hz (Fairley e Griffin, 1989; Griffin,
1990). A frase "contamina o descritor espectral" não tem número por trás: ou se
calcula a FRF do assento a 114 e 237 Hz, ou se retira a frase.

**Um achado lateral.** A convergência não é monótona a 60 km/h: 1,2 ms dá erro
0,085 e 1 ms dá 0,47. Truncamento puro não faz isso. Hipótese a verificar: a
quantização do atraso entre eixos, `round(tdef/dt)` (a 60 km/h, 1,2 ms cai quase
exato em 134 passos, e 1 ms arredonda 160,8 para 161), ou algum efeito da
síntese do perfil.

**Existe solução? Por que não foi usada?** HHT-α (Hilber, Hughes e Taylor,
1977) ou Newmark com γ > 0,5 dissipam numericamente os modos altos espúrios;
Newton–Raphson por passo (Bathe) resolve contato e amortecedor não lineares.
Para detectar não linearidade nos dados: coerência, distorção harmônica,
transformada de Hilbert (Worden e Tomlinson, 2001). O TCC não usou porque o
modelo de base é linear e o trabalho herdou o integrador.

**Onde ler.** Chopra, *Dynamics of Structures*, cap. 5 (precisão e estabilidade
de Newmark); Hughes (1987), cap. 9 (alongamento de período da regra
trapezoidal); Bathe e Wilson (1973); Cebon (1999), sobre DLC e salto de roda;
Worden e Tomlinson (2001); Kerschen et al. (2006).

**Ação.** (i) Corrigir 2.2.1 (texto, 30 min). (ii) Levar a tabela de DLC para
6.4 e restringir a afirmação a A–C, ou declarar D como fora do domínio
validado. (iii) Investigar a convergência não monótona. (iv) Opcional: contato
unilateral no pneu (V9, novo; ~1 dia).

---

### C. A interface entre o sensor e o assento

**Pergunta.** "Seu modelo mede o GL 8 diretamente. Um celular solto no banco
não é o GL 8: espuma, tecido e atrito formam uma interface complacente, não
linear, com ressonância própria. Seu ruído branco aditivo (5.6.4) não é uma
função de transferência **multiplicativa** que redesenha a banda de
diagnóstico. Quantifique H_mount. E qual banco, ocupado ou vazio?"

**Onde dói.** A Limitação "Montagem do sensor não modelada" está listada, mas o
Resumo conclui "viável sem instalar sensores no veículo".

**Resposta que se sustenta.** Com número (Seções 1.3 e 1.4):
- Fixação com ressonância na banda de diagnóstico (4–6 Hz, o caso do celular no
  bolso sobre o ocupante): **43 a 90 p.p.** de erro, e a 4 Hz o Estágio 1 erra
  todas as classes. O filtro amplifica justamente a banda de 4,3 Hz, a mais
  sensível à degradação (−6,9 dB entre 100 e 50 %).
- Fixação acima da banda (celular sozinho sobre espuma, ~25 Hz): +9 p.p.
- Erro de ganho de 3 %, dentro da tolerância de fábrica de um MEMS de consumo
  (⚠ conferir na folha de dados do sensor usado): **±4 p.p.**, maior que o erro
  inteiro do Resumo.

O argumento de física, que é o que a banca quer ouvir: no domínio cepstral uma
função de transferência multiplicativa vira **soma**. log|H|² entra somado em
cada banda mel, e a DCT o leva a um vetor constante somado aos MFCC. Em fala,
isso se remove por normalização da média cepstral, porque o canal é
estacionário e a fala não. Aqui **os dois são estacionários**: com um sensor e
sem referência, H_via·H_suspensão·H_fixação só se observam como produto. Não é
limitação de engenharia; é **identificabilidade**. A configuração de dois
sensores cancela a via, não a fixação.

Banco vazio: sem ocupante, a cadeia de 13 GL desaparece. O assento (25 kg sobre
105 kN/m) passa a ressoar sozinho em ≈ 10,3 Hz, e os modos 2 e 4, que têm o GL
13 entre os dominantes, mudam de forma. Nada disso foi treinado. Celular no
bolso: ele segue a pelve ou a coxa (GL 9–13), não o GL 8.

Deslizamento: com atrito tecido–capa μ ≈ 0,3–0,5 ⚠, o celular solto escorrega
com 3–5 m/s² laterais, ou seja, em qualquer curva. Descolamento vertical exige
aceleração do assento abaixo de −1 g. Na via D a 120 km/h o RMS do assento é
3,7 m/s² e 3σ ≈ 11 m/s² > g, então **na via D rápida o celular solto pula**.

**Réplica da banca.** "Então o celular tem que estar preso. Preso onde? Se
estiver num suporte no painel, ele mede o chassi, não o assento — e aí o seu
sistema de sensor único é o sensor errado."

**Existe solução? Por que não foi usada?**
- **Almofada de assento normalizada** (disco semirrígido entre ocupante e
  espuma, ISO 10326-1): é o método padrão de medir vibração no assento. Não foi
  usada porque é hardware, e o título promete zero hardware.
- **Suporte rígido no painel ou no para-brisa**: é zero hardware *instalado*
  (um suporte), com função de transferência conhecida e repetível. O sensor fica
  próximo do chassi. A Tabela 20 mostra que chassi + assento é o melhor
  (2,25 p.p.), mas **só o chassi nunca foi testado**. Vale testar: seria um
  celular num suporte, com um sinal mais próximo da suspensão.
- **Calibração de ganho pela gravidade**: seis posições estáticas do aparelho
  dão ±1 g de referência e fecham o erro de ganho em frações de por cento. Custo
  zero, e remove os ±4 p.p. do ganho.
- **Linha de base por veículo** (detecção de novidade): diagnosticar a
  **mudança** em relação à própria assinatura do carro quando saudável cancela
  fixação, veículo e ocupante, desde que se mantenham iguais. É o tratamento
  padrão da variabilidade operacional em monitoramento estrutural (Farrar e
  Worden, 2013; Sohn, 2007). Não foi usado porque o TCC formula uma estimativa
  **absoluta** treinada em simulação.

**Onde ler.** Ewins, *Modal Testing*, sobre fixação de acelerômetros,
ressonância de montagem e carregamento de massa; Brandt (2011); Randall (2011,
2017), sobre o cepstro e a separação entre fonte e caminho de transmissão;
ISO 10326-1; ISO 5982; Mohan et al. (2008), sobre reorientação virtual do
acelerômetro do celular; Sattar et al. (2018).

**Ação.** R7 **executado em parte hoje**. Para fechar: (i) sortear H_mount
(f entre 3 e 40 Hz, ζ entre 0,05 e 0,3) no treino do genérico e medir quanto o
erro sobe — a identificabilidade prevê que sobe; (ii) testar o cenário "só
chassi"; (iii) especificar a calibração por gravidade na Seção 6.2.3.

---

### D. A cascata

**Pergunta.** "Você diz que não há perda por cascata porque o Estágio 1 acerta
100 %. Isso é consulta de amplitude: classes separadas por fator 2, sem ruído,
com carga e pneu fixos. Pressão de pneu e carga mudam o RMS da ordem de um
degrau de classe; o Estágio 1 vai confundir e passar o *one-hot* errado. E por
que um *one-hot* duro?"

**Onde dói.** A Seção 5.7 ainda afirma: *"Não há circularidade nem perda por
cascata: como o Estágio 1 acerta 100 %…"*. A Seção 5.5.1 do mesmo texto mostra
99,91 ± 0,15 % e 1 p.p. de degradação por 1 % de classe errada. **A frase tem
de sair.**

**Resposta que se sustenta.** Primeiro, corrigir a banca com número (Seção 2):
pneu e carga movem o nível em 0,5–0,9 dB, contra 6 dB por classe, e o Estágio 1
não erra. Depois, conceder o que é pior do que a banca disse:

1. **O perigo não é o Estágio 1 errar; é o Estágio 2 ler nível.** Os mesmos
   0,5–0,9 dB que não enganam o Estágio 1 entram no Estágio 2 a 15,6 p.p./dB:
   −9 e −15 p.p.
2. **As classes são discretas no treino e contínuas na rua.** Com rugosidade a
   meio degrau (Seção 1.5), o Estágio 1 escolhe a classe vizinha e o Estágio 2
   recebe um erro de nível de até ±3 dB: **+19 a +24 p.p. a um quarto de degrau,
   45–52 p.p. no meio.** Esse é o calcanhar de Aquiles da arquitetura.

Sobre a passagem suave: como o Estágio 2 é **linear no one-hot**, entregar as
probabilidades em vez do *argmax* é trivial e dispensa retreino:
ŷ = Σ_c p_c·ŷ(c), a média ponderada das predições por classe. Mas as
predições por classe distam ≈ 94 p.p. entre si, então 50/50 entre vizinhas cai
no meio — ainda ~47 p.p. longe de ambas. **A passagem suave não resolve.** O que
resolve é uma de três coisas:
- **Opção de rejeição** (Chow, 1970): se max p < limiar, não diagnosticar;
- **Estágio 2 invariante ao nível**: retirar `c0` (ou normalizar o espectro pela
  energia total) e deixar só a forma. Então a classe perde a razão de existir,
  o Estágio 1 some e o erro de ganho, pneu e carga cai junto;
- **Regredir a rugosidade** (log G_d(n₀)) em vez de classificá-la, e entregá-la
  contínua ao Estágio 2; ou treinar os dois juntos, com a via como tarefa
  auxiliar (Caruana, 1997; Ott et al., 2025, que o próprio trabalho cita).

Velocidade informada: ±5 km/h → ±5 p.p. no final (±2,8 no genérico). O
coeficiente de −65,5 em `v` torna o sistema sensível à velocidade que o
aplicativo reporta.

**Réplica da banca.** "Se tirar `c0` resolve, por que não tirou?" A resposta
honesta: o nível carrega ≈ ¼ da informação de degradação (Seção 1.3), e a
retirada ainda não foi medida. É o experimento de maior valor por minuto da
lista.

**Existe solução? Por que não foi usada?** Rejeição, *stacking* (Wolpert, 1992),
mistura de especialistas, multitarefa, calibração das probabilidades (Guo et
al., 2017). A cascata foi escolhida porque separava bem os problemas **na
simulação**, onde a via tem quatro níveis exatos. O defeito é do mesmo tipo do
da grade de velocidades (5.6.3): **reutilização de níveis** de um fator entre
treino e teste. A Seção 2.10 do próprio texto dá o nome ao problema.

**Onde ler.** Chow (1970); Caruana (1997); Hastie, Tibshirani e Friedman,
*The Elements of Statistical Learning*, cap. 3.4 (Ridge) e cap. 7 (erro de
predição); Quiñonero-Candela et al. (2009), sobre mudança de distribuição.

**Ação.** (i) **Retirar `c0` (e `c1`) do Estágio 2 e medir o custo em MAE e o
ganho em robustez** (~30 min sobre os atributos existentes) — prioridade 1.
(ii) Campanha com c_n contínuo em [1, 4] (D10, novo). (iii) Apagar a frase da
5.7.

---

### E. Massa e postura do ocupante

**Pergunta.** "Os modos 2 e 4, os seus diagnósticos, têm o GL 13 do ocupante
entre os dominantes. 91,3 kg é um sorteio de uma população de 50 a 120 kg, e
postura e contato com o encosto mudam a massa aparente em dezenas de por cento
(ISO 5982). Quanto o modo 2 se move entre 60 e 110 kg, comparado aos 15 % da
degradação?"

**Resposta que se sustenta.** Com número (Seções 1.2 e 1.4):
- Modo 2: **1,654 Hz com 60 kg (+3,2 %), 1,545 Hz com 110 kg (−3,6 %)**, contra
  −15 % de 100 → 50 % de saúde. Só pela frequência do modo 2, a faixa 60–110 kg
  equivale a ≈ 23 p.p. de saúde (0,109 Hz de 0,241 Hz por 50 p.p.).
- O viés medido é **menor**: +5,9 p.p. com 60 kg e −2,2 com 110 kg, ≈ 8 p.p. de
  amplitude. Isso acontece porque o modelo lê sobretudo nível, e a massa do
  ocupante move o nível só ±0,35 dB. A regra de 15,6 p.p./dB prevê +5,7 para
  60 kg: confere.
- A ressalva que a banca vai exigir: só as massas foram escaladas, com rigidez
  e amortecimento fixos. Um ocupante real mais leve também é mais rígido, e a
  ressonância do corpo sentado fica perto de 5 Hz numa faixa larga de massas
  (ISO 5982). O teste de hoje é um limite, não uma caracterização.

**Réplica da banca — a mais difícil deste bloco.** "O corpo humano é **não
linear**: a ressonância da massa aparente desce quando a magnitude da vibração
sobe." Mansfield e Griffin (2000) medem uma queda de ≈ 5–6 Hz para ≈ 4 Hz
entre 0,25 e 2,5 m/s² ⚠. "Suas classes de via diferem por fator 2 em amplitude.
Na rua, a ressonância do ocupante **muda com a classe da via**, e seu modelo
linear não pode representar isso. Degradação, via e ocupante ficam confundidos
por um mecanismo que você não simulou."

**Existe solução? Por que não foi usada?**
- **Perguntar o peso do usuário** no aplicativo: custo zero, remove boa parte da
  massa como fator. Postura e não linearidade continuam.
- **Sortear o ocupante** no treino, dentro das faixas da ISO 5982 (massa,
  rigidez, amortecimento, com correlação física entre eles).
- **Estimar a massa** como mais um estágio (o próprio 6.5 propõe), com o risco
  de reintroduzir a fragilidade da cascata.
- Não foi usado porque o modelo de base traz um ocupante, e trocar o modelo
  biodinâmico exige conferir 13 GL.

**Onde ler.** Griffin, *Handbook of Human Vibration*, caps. 8 e 9; Mansfield,
*Human Response to Vibration*; Fairley e Griffin (1989); Mansfield e Griffin
(2000); ISO 5982:2019; Liang e Chiang (2006), já citado.

**Ação.** F4 **executado em parte hoje**. Para fechar: ocupante sorteado com
rigidez escalada (dois extremos: só massa, e massa com rigidez mantendo a
frequência); retreino com ocupante aleatório; medir o custo.

---

### F. Validade externa: um carro, um modelo de via

**Pergunta 1.** "A impressão digital inteira — 1,8 → 1,4 Hz, salto de 9,3 → 8,5 Hz,
os zeros de entre-eixos em 4,15 e 12,44 Hz — é de **um** conjunto de parâmetros.
Mude o carro e os coeficientes da Ridge não valem mais. Mostre qualquer
transferência entre veículos, ou reescreva o título como 'este veículo
simulado'."

**Resposta que se sustenta.** Não há transferência entre veículos. As 840
simulações do simulador independente (5.8.3) usam **o mesmo modelo e os mesmos
parâmetros** — é verificação de código, não validade externa. Mais: a banda
mais sensível (4,3 Hz) está num zero de entre-eixos, f₀ = v/2(a+b). Um carro
com 2,5 m de entre-eixos, em vez de 2,68 m, move esse zero 7 %, e a região
"mais sensível" vai junto. A regra de nível (1.3) sugere a ordem de grandeza:
qualquer mudança de massa suspensa ou de rigidez que mova o nível do assento
em 1 dB custa ~16 p.p. A carga de +150 kg já custou 9.

**Pergunta 2.** "A ISO 8608 é gaussiana e estacionária. Via real tem buraco,
junta de dilatação e tampa de bueiro. Vocês agregam onze quadros pela **média**.
O que um buraco num quadro faz?"

**Resposta que se sustenta.** Com número (Seção 1.4): um buraco de 3 cm × 1 m
num registro de 30 s leva o final a 14,1 p.p. de erro médio. Na saúde de 100 %,
o erro chega a 34 p.p., e o Estágio 1 erra 1 em 3. O genérico fica em 4,1. Com
quadros de 5 s e passo de 2,5 s, um evento atinge 2 dos 11 quadros (≈ 18 %).
A **mediana** de 11 tolera até 5 quadros contaminados; a média não tolera
nenhum. Ressalva a favor do aluno: o pneu de contato pontual **exagera** eventos
curtos, porque o pneu real envolve comprimentos de onda menores que a pegada
(Schmeitz, 2004). O número de hoje é pessimista.

**Existe solução? Por que não foi usada?** Mediana ou média aparada (Huber e
Ronchetti, 2009); detecção e rejeição de eventos por curtose ou fator de crista
do quadro, como no *Pothole Patrol* (Eriksson et al., 2008); modelos de via não
gaussianos, com variância variável do tipo Laplace (Bogsjö, Podgórski e
Rychlik, 2012). Não foram usados porque, com dado estacionário e sem
*outliers*, a média é o estimador eficiente: nada no treino incentivava
robustez.

**Onde ler.** Dodds e Robson (1973); Bogsjö et al. (2012); Múčka (2018) ⚠ sobre
perfis ISO 8608 simulados; Schmeitz (2004); Huber e Ronchetti (2009); Kennedy e
O'Hagan (2001), sobre discrepância de modelo — o *gap* Sim2Real em linguagem
formal.

**Ação.** F5 (parâmetros de veículo perturbados em ±20 % e entre-eixos de 2,4 a
2,9 m, aplicando o modelo treinado) e F8 (**feito em parte hoje**). Trocar média
por mediana no extrator e medir nos dois cenários, limpo e com buraco (~20 min).

---

### G. Operação não estacionária: curva, frenagem, orientação

**Pergunta.** "Seu modo mais sensível é rolagem/arfagem, e o assento está
0,375 m fora do plano médio: ele **lê rolagem**. Curva excita rolagem
diretamente, e muito mais que a rugosidade. Sua hipótese de 'sem curva' exclui
justamente a entrada que afogaria o seu melhor canal. E o celular tem
acelerômetro triaxial e giroscópio: por que não os usou para detectar e
descartar curva e frenagem, e para resolver a orientação desconhecida?"

**Resposta que se sustenta.** Ordem de grandeza, com os parâmetros do
simulador. A rigidez de rolagem é K_φ = Σkᵢ·w² + k_a·y_a² = **1,60·10⁵ N·m/rad**
(sem barra estabilizadora no modelo). O modelo não tem altura de CG; com braço
de rolagem suposto de 0,5 m ⚠, uma curva a 0,3 g dá φ ≈ 1,2°, e o assento se
desloca ≈ 7,6 mm na vertical. A entrada da curva é um degrau de momento que
excita o modo de 1,6 Hz com sobressinal e^(−πζ/√(1−ζ²)) ≈ 0,72, ou seja,
≈ 5,5 mm a 1,6 Hz → **≈ 0,6 m/s² de pico no assento**, decaindo em ~1 s. O RMS
do assento na via B a 80 km/h é 0,79 m/s²: **a mesma ordem, na mesma banda**.
A banca tem razão. Some-se a isso o vazamento da aceleração lateral para um
aparelho inclinado: 3 m/s² × sen 5° ≈ 0,26 m/s², abaixo de 1 Hz.

Por que não está na tese: a simulação não tem curva, e nada nela poderia testar
um detector de curva. É engenharia de aplicação (6.2.3), não método.

**Réplica da banca.** "Então quantas janelas válidas de 30 s tem um trajeto
urbano?" Ninguém mediu. Em rodovia, muitas; na cidade, possivelmente poucas. A
sensibilidade à duração a 20 km/h (33,5 p.p. com 20 s) piora isso. A saída a
favor do método: o extrator agrega **quadros**, e quadros de trechos válidos não
contíguos podem ser somados, desde que na mesma faixa de velocidade.

**Existe solução? Por que não foi usada?** Seleção de janelas por giroscópio
(|taxa de guinada| abaixo de um limiar), por GPS (|dv/dt| < 0,05 g) e por vetor
gravidade; reorientação virtual do acelerômetro pela gravidade (Mohan et al.,
2008). É prática padrão na literatura de monitoramento de via por celular
(Sattar et al., 2018). Não foi usada porque o problema foi posto em regime
estacionário.

**Onde ler.** Gillespie (1992), cap. 8 (rolagem); Jazar, *Vehicle Dynamics*;
Mohan et al. (2008); Sattar et al. (2018).

**Ação.** F7: ao menos especificar o seletor de janelas em 6.2.3, com
limiares. Opcional: simular a entrada de curva como momento de rolagem em degrau
e medir o viés (~1 h).

---

### H. Verificação e verificabilidade

**Pergunta.** "Sua base numérica inteira repousa numa conversão para Python que
nunca foi executada contra o MATLAB. A Validação 2 não é reproduzível, e a linha
de sensor único nunca foi executada. Risque a Validação 2. Restam duas, no seu
simulador, sem ruído, com um ocupante e um veículo. **Em uma frase, sem a palavra
'campo', diga o que você demonstrou.**"

**Onde dói.** V3 continua pendente. E, na preparação desta sabatina, apareceram
**seis erros de texto** (Seção 4) — dois deles no Resumo/Abstract. Uma banca
que acha número desatualizado no Abstract passa a desconfiar de todos.

**Resposta que se sustenta (a frase).**

> *"Numa simulação linear, sem ruído, de um único veículo com os parâmetros de
> Fedatto, um ocupante de 91,3 kg, carga e pneus fixos, trajeto reto a
> velocidade constante e sensor rígido no grau de liberdade do assento, uma
> regressão Ridge sobre MFCC estima com erro médio de 3,2 p.p. uma perda
> proporcional e simultânea de rigidez e amortecimento numa só suspensão — lendo
> sobretudo o nível e a inclinação do espectro do assento, de modo que não
> detecta amortecedor gasto sozinho e confunde degradação com rugosidade
> intermediária, pneu, carga e ganho do sensor."*

É longa porque é honesta. A versão de uma linha, para o slide: *"Em
simulação, uma perda de rigidez de mola numa suspensão é legível pelo espectro
do assento."*

**Existe solução? Por que não foi usada?** Verificação código a código, com
tolerância declarada, e soluções manufaturadas (Oberkampf e Roy, 2010).
Resposta ao degrau e ao impulso comparada com `eig(K,M)` (V7 do catálogo). Não
foi feita porque não há MATLAB na máquina — o professor tem.

**Onde ler.** Oberkampf e Roy, *Verification and Validation in Scientific
Computing*, caps. 2 e 5–7; Roache (1998).

**Ação.** V3 (com o orientador), V5–V8 do catálogo, e a Seção 4 abaixo, que é
de hoje.

---

## 4. Erros de texto encontrados hoje — corrigir antes de qualquer outra coisa

Em `LATEX_TCC/TCC_artefato_revisado.html`, versão 10:

| # | onde | está | deveria estar |
|---|---|---|---|
| 1 | **Abstract** | MAE 4.06 p.p., 99.88 % within one band | 3.21 p.p. e 100,00 %, como no Resumo — **Resumo e Abstract divergem** |
| 2 | Resumo e Abstract | "classe identificada com 100,00 %" | 99,91 ± 0,15 % (5.5.1 e 6.4 já dizem isso) |
| 3 | 2.2.1 | "Δt = 1 ms, o que satisfaz a Equação 5" | não satisfaz (0,88 ms pelo GL 19; 0,42 ms pelo maior autovalor, 237 Hz); reescrever o critério pela banda (3.B) |
| 4 | 5.7 | "compra 1,5 p.p. — de 4,06 para 2,25" | 0,96 p.p., de 3,21 para 2,25 |
| 5 | 5.7 | "Não há circularidade nem perda por cascata: como o Estágio 1 acerta 100 %…" | apagar; 5.5.1 quantifica o custo da cascata |
| 6 | 5.8.2 | Tabela 22, linha Total: 2,83 / 3,98 | as linhas dão **2,47** (Ridge) e **3,00** (só assento); o Total é anterior à correção |
| 7 | 5.8.2 | "2,83 contra 2,25 p.p., diferença de apenas 0,25" | 2,47 contra 2,25, diferença de 0,22 |
| 8 | 5.8.4 | "4,06 e 3,00 p.p., diferença de 0,08" | 3,21 e 3,00, diferença de 0,21 |
| 9 | 5.8.4, Tabela 24 | "Externa em cascata — 3,44 p.p.*" na coluna do sistema final | retirar o número; deixar só a ressalva |

Os itens 4, 6, 7 e 8 são o mesmo defeito: números de antes de 10/09 que
sobreviveram à regeração. Vale uma busca por "4,06", "2,83", "3,98" e "2,58" no
documento inteiro.

> **Atualização, 15/09 à tarde.** Os itens 1, 2 e 4 a 9 foram corrigidos na
> passada que fixou a versão definitiva dos resultados — ver
> `2026-09-15_versao_definitiva_dos_resultados.md`. O sistema final passou a
> ser reportado pela execução de velocidades contínuas (3,19 p.p.), e não pela
> da grade (3,21). O item 3 (Seção 2.2.1) continua pendente.

---

## 5. Veredito da banca

**(i) Decisão:** revisão maior. Aprovável como TCC depois dela, porque o
trabalho é honesto sobre quase tudo. Não está pronto como afirmação de
engenharia: o Resumo afirma mais do que os dados sustentam.

**(ii) As três respostas mais fracas** (do próprio texto, já que a sabatina foi
simulada):
1. *"Conclui-se que o diagnóstico é viável sem instalar sensores no veículo."*
   (Resumo) — contra 43–90 p.p. com fixação ressonante, ±4 p.p. com 3 % de
   ganho e 45–52 p.p. com rugosidade intermediária.
2. *"Adota-se Δt = 1 ms fixo, o que satisfaz a Equação 5."* (2.2.1) — o texto
   calcula o limite e o viola na frase seguinte.
3. *"Não há circularidade nem perda por cascata: como o Estágio 1 acerta 100 %."*
   (5.7) — refutada pela Seção 5.5.1 do mesmo documento.

**(iii) As três perguntas que ele precisa saber responder na defesa:**
1. "Com só o amortecedor a 50 %, o que o seu sistema lê?" — *97 %. Ele mede a
   mola. A informação de ζ existe (~2,6 dB de pico), mas no canal de nível.*
2. "Qual a sensibilidade do seu Estágio 2 ao nível do sinal, e o que isso
   significa para um celular?" — *15,6 p.p./dB; 3 % de ganho custam 4 p.p.,
   um pneu 20 % mais macio custa 15, e meia classe de rugosidade custa 20 a 50.*
3. "Em que regime o seu modelo linear deixa de valer?" — *Na classe D a partir
   de 80 km/h: DLC de 0,44 a 0,62, pneu em tração em 1–5 % do tempo e curso 3σ
   de 70–111 mm.*

**(iv) O que o trabalho faz melhor que a maioria.** A cultura de
autoauditoria: linhas de base triviais, teste de permutação, validação cruzada
por grupos, a normalização em densidade espectral que transformou 757 p.p. em
2,83, o teste fora da grade que distingue regressão de classificação por
construção, e um diário que registra os próprios erros e corrige atribuições
erradas no mesmo dia. A maioria dos trabalhos que a banca examina não sabe
dizer por que funciona. Este sabe dizer, com número, quando **não** funciona.

---

## 6. Plano de ação priorizado

Ordenado por valor sobre custo. Os códigos novos continuam o catálogo de 14/09.

| # | ação | custo | responde a | estado |
|---|---|---|---|---|
| 1 | Corrigir os 9 itens da Seção 4 | 1 h | H | pendente |
| 2 | Reescrever Resumo, Abstract e o fim de 6.1 com o demonstrado (frase de 3.H) | 1 h | A, C, H | pendente |
| 3 | **Estágio 2 sem `c0`/`c1`** (só forma): custo em MAE e ganho em robustez a ganho, pneu, carga e via intermediária | 30 min | C, D, E | pendente — **maior valor por minuto** |
| 4 | Levar para 6.4, com número: só amortecedor → 97 %; 15,6 p.p./dB; via intermediária; DLC na via D | 1 h | A, B, D | pendente |
| 5 | F1 completo: grade 2D (d_k, d_c), saída dupla | 2 h | A | parcial (hoje) |
| 6 | D10: campanha com c_n contínuo em [1, 4]; Estágio 1 por regressão de log G_d | 1–2 h | D | parcial (hoje) |
| 7 | Genérico v2: sortear ocupante (massa e rigidez), pneu, carga, ganho e H_mount | 3 h | C, E | pendente |
| 8 | Reescrever 2.2.1 (critério pela banda, tabela de alongamento); investigar a convergência não monótona | 1 h | B | pendente |
| 9 | Testar o cenário "só chassi" (celular em suporte) | 30 min | C | pendente |
| 10 | Mediana em vez de média na agregação dos quadros | 20 min | F | pendente |
| 11 | Especificar em 6.2.3: seletor de janelas (giroscópio, GPS, gravidade) e calibração de ganho por gravidade | 1 h de texto | C, G | pendente |
| 12 | Atitude estática (DC) como atributo para falha de mola | 1 h | A | ideia |
| 13 | V3 — execução comparada com o MATLAB | depende do orientador | H | pendente, crítico |

**Primeiro o 1 e o 2** (texto, sem simulação). **Depois o 3**: se o modelo só de
forma perder pouco, ele resolve de uma vez os ataques C, D e E, e vira o
resultado mais forte da defesa.

---

## 7. Referências para a defesa

Agrupadas pelo ataque que sustentam. ⚠ = conferir volume, páginas ou o
conteúdo exato na fonte antes de citar.

### Dinâmica veicular, suspensão e amortecedor (A, B, G)
- DIXON, J. C. **The Shock Absorber Handbook**. 2. ed. Chichester: Wiley, 2007. — falhas, assimetria e curvas força–velocidade.
- WAHL, A. M. **Mechanical Springs**. 2. ed. New York: McGraw-Hill, 1963. — rigidez e relaxação de molas.
- GILLESPIE, T. D. **Fundamentals of Vehicle Dynamics**. Warrendale: SAE, 1992. — *ride* (cap. 5), rolagem (cap. 8).
- WONG, J. Y. **Theory of Ground Vehicles**. 4. ed. Hoboken: Wiley, 2008.
- JAZAR, R. N. **Vehicle Dynamics: Theory and Application**. 2. ed. New York: Springer, 2014.
- RILL, G. **Road Vehicle Dynamics: Fundamentals and Modeling**. Boca Raton: CRC Press, 2011. — rigidez vertical do pneu e pressão.
- CEBON, D. **Handbook of Vehicle–Road Interaction**. Lisse: Swets & Zeitlinger, 1999. — coeficiente de carga dinâmica, salto de roda.
- DUYM, S. W. R. Simulation tools, modelling and identification, for an automotive shock absorber in the context of vehicle dynamics. **Vehicle System Dynamics**, v. 33, n. 4, p. 261–285, 2000. ⚠
- SCHMEITZ, A. J. C. **A semi-empirical three-dimensional model of the pneumatic tyre rolling over arbitrarily uneven road surfaces**. Tese (Doutorado) — Delft University of Technology, 2004. — envolvimento de obstáculos pelo pneu.

### Integração numérica e não linearidade (B)
- CHOPRA, A. K. **Dynamics of Structures**. 4. ed. Upper Saddle River: Pearson, 2012. — cap. 5.
- HUGHES, T. J. R. **The Finite Element Method: Linear Static and Dynamic Finite Element Analysis**. Englewood Cliffs: Prentice-Hall, 1987. — cap. 9, alongamento de período.
- BATHE, K.-J.; WILSON, E. L. Stability and accuracy analysis of direct integration methods. **Earthquake Engineering & Structural Dynamics**, v. 1, n. 3, p. 283–291, 1973.
- HILBER, H. M.; HUGHES, T. J. R.; TAYLOR, R. L. Improved numerical dissipation for time integration algorithms in structural dynamics. **Earthquake Engineering & Structural Dynamics**, v. 5, n. 3, p. 283–292, 1977.
- WORDEN, K.; TOMLINSON, G. R. **Nonlinearity in Structural Dynamics: Detection, Identification and Modelling**. Bristol: IOP, 2001.
- KERSCHEN, G.; WORDEN, K.; VAKAKIS, A. F.; GOLINVAL, J.-C. Past, present and future of nonlinear system identification in structural dynamics. **Mechanical Systems and Signal Processing**, v. 20, n. 3, p. 505–592, 2006.

### Corpo humano e assento (C, E)
- GRIFFIN, M. J. **Handbook of Human Vibration**. London: Academic Press, 1990.
- MANSFIELD, N. J. **Human Response to Vibration**. Boca Raton: CRC Press, 2004.
- FAIRLEY, T. E.; GRIFFIN, M. J. The apparent mass of the seated human body: vertical vibration. **Journal of Biomechanics**, v. 22, n. 2, p. 81–94, 1989.
- MANSFIELD, N. J.; GRIFFIN, M. J. Non-linearities in apparent mass and transmissibility during exposure to whole-body vertical vibration. **Journal of Biomechanics**, v. 33, n. 8, p. 933–941, 2000. ⚠ conferir as frequências citadas em 3.E.
- ISO 5982:2019. Mechanical vibration and shock — Range of idealized values to characterize human biodynamic response under whole-body vibration.
- ISO 10326-1:2016. Mechanical vibration — Laboratory method for evaluating vehicle seat vibration — Part 1: Basic requirements. — almofada de assento.
- ISO 2631-1:1997. Mechanical vibration and shock — Evaluation of human exposure to whole-body vibration.

### Medição e processamento de sinais (C, F)
- EWINS, D. J. **Modal Testing: Theory, Practice and Application**. 2. ed. Baldock: Research Studies Press, 2000. — fixação de transdutores.
- BENDAT, J. S.; PIERSOL, A. G. **Random Data: Analysis and Measurement Procedures**. 4. ed. Hoboken: Wiley, 2010.
- BRANDT, A. **Noise and Vibration Analysis: Signal Analysis and Experimental Procedures**. Chichester: Wiley, 2011.
- RANDALL, R. B. **Vibration-based Condition Monitoring**. Chichester: Wiley, 2011. — cepstro e caminho de transmissão.
- RANDALL, R. B. A history of cepstrum analysis and its application to mechanical problems. **Mechanical Systems and Signal Processing**, v. 97, p. 3–19, 2017.
- BRINCKER, R.; VENTURA, C. E. **Introduction to Operational Modal Analysis**. Chichester: Wiley, 2015.
- PEETERS, B.; DE ROECK, G. Reference-based stochastic subspace identification for output-only modal analysis. **Mechanical Systems and Signal Processing**, v. 13, n. 6, p. 855–878, 1999.

### Via (F)
- DODDS, C. J.; ROBSON, J. D. The description of road surface roughness. **Journal of Sound and Vibration**, v. 31, n. 2, p. 175–183, 1973.
- BOGSJÖ, K.; PODGÓRSKI, K.; RYCHLIK, I. Models for road surface roughness. **Vehicle System Dynamics**, v. 50, n. 5, p. 725–747, 2012.
- MÚČKA, P. Simulated road profiles according to ISO 8608 in vibration analysis. **Journal of Testing and Evaluation**, v. 46, n. 1, 2018. ⚠

### Diagnóstico com modelo e monitoramento sob variabilidade (A, C, E, F)
- ISERMANN, R. **Fault-Diagnosis Systems**. Berlin: Springer, 2006.
- ISERMANN, R. **Fault-Diagnosis Applications**. Berlin: Springer, 2011. — inclui suspensão e amortecedores.
- WEISPFENNING, T.; ISERMANN, R. Fault detection and diagnosis of components of the vehicle vertical dynamics. **Meccanica**, v. 32, p. 459–472, 1997. ⚠
- BÖRNER, M.; STRAKY, H.; WEISPFENNING, T.; ISERMANN, R. Model based fault detection of vehicle suspension and hydraulic brake systems. **Mechatronics**, v. 12, n. 8, p. 999–1010, 2002. ⚠
- FARRAR, C. R.; WORDEN, K. **Structural Health Monitoring: A Machine Learning Perspective**. Chichester: Wiley, 2013. — normalização de dados, detecção de novidade.
- SOHN, H. Effects of environmental and operational variability on structural health monitoring. **Philosophical Transactions of the Royal Society A**, v. 365, n. 1851, p. 539–560, 2007.
- WORDEN, K.; FARRAR, C. R.; MANSON, G.; PARK, G. The fundamental axioms of structural health monitoring. **Proceedings of the Royal Society A**, v. 463, n. 2082, p. 1639–1664, 2007. — o axioma de que a sensibilidade ao dano vem junto com a sensibilidade às condições operacionais, sem extração inteligente de atributos.

### Celular como sensor (C, G)
- MOHAN, P.; PADMANABHAN, V. N.; RAMJEE, R. Nericell: rich monitoring of road and traffic conditions using mobile smartphones. In: **ACM SenSys**, 2008, p. 323–336. — reorientação virtual.
- ERIKSSON, J. et al. The Pothole Patrol: using a mobile sensor network for road surface monitoring. In: **ACM MobiSys**, 2008, p. 29–39.
- SATTAR, S.; LI, S.; CHAPMAN, M. Road surface monitoring using smartphone sensors: a review. **Sensors**, v. 18, n. 11, 3845, 2018.

### Aprendizado de máquina, Sim2Real e cascata (C, D, F)
- TOBIN, J. et al. Domain randomization for transferring deep neural networks from simulation to the real world. In: **IEEE/RSJ IROS**, 2017, p. 23–30.
- QUIÑONERO-CANDELA, J. et al. (ed.). **Dataset Shift in Machine Learning**. Cambridge: MIT Press, 2009.
- KENNEDY, M. C.; O'HAGAN, A. Bayesian calibration of computer models. **Journal of the Royal Statistical Society B**, v. 63, n. 3, p. 425–464, 2001. — discrepância de modelo.
- CHOW, C. K. On optimum recognition error and reject tradeoff. **IEEE Transactions on Information Theory**, v. 16, n. 1, p. 41–46, 1970.
- CARUANA, R. Multitask learning. **Machine Learning**, v. 28, n. 1, p. 41–75, 1997.
- WOLPERT, D. H. Stacked generalization. **Neural Networks**, v. 5, n. 2, p. 241–259, 1992.
- GUO, C.; PLEISS, G.; SUN, Y.; WEINBERGER, K. Q. On calibration of modern neural networks. In: **ICML**, 2017.
- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. **The Elements of Statistical Learning**. 2. ed. New York: Springer, 2009.
- HUBER, P. J.; RONCHETTI, E. M. **Robust Statistics**. 2. ed. Hoboken: Wiley, 2009.
- FROST, C.; THOMPSON, S. G. Correcting for regression dilution bias. **Journal of the Royal Statistical Society A**, v. 163, n. 2, p. 173–189, 2000. — candidata a explicar a compressão de escala de 9–15 % (Limitação 15): ruído nos atributos atenua a inclinação.

### Verificação (H)
- OBERKAMPF, W. L.; ROY, C. J. **Verification and Validation in Scientific Computing**. Cambridge: Cambridge University Press, 2010.
- ROACHE, P. J. **Verification and Validation in Computational Science and Engineering**. Albuquerque: Hermosa, 1998.

---

## 8. Ressalvas desta entrada

- Seis registros por célula, uma velocidade (80 km/h) e duas vias. Os números
  da Seção 1 são **ordens de grandeza**, suficientes para responder à banca, e
  não uma caracterização para o texto final sem ampliação.
- Ocupante: só as massas foram escaladas. Montagem do celular: filtro linear de
  2ª ordem, sem atrito, deslizamento ou descolamento. Buraco: contato pontual,
  que exagera o evento. Carga: somada só à massa suspensa, sem inércias.
- O ζ da Seção 1.2 associa autovalores complexos aos modos pela ordem de |λ|.
  É indicativo.
- A análise de DLC é no domínio da frequência, com a mesma coerência entre
  trilhas do simulador. Não substitui simulação com contato unilateral.
- A curva da Seção 3.G usa um braço de rolagem suposto (0,5 m), porque o modelo
  não tem altura de CG.
- Os modelos avaliados são os de `06_EXEMPLOS/diagnosticar.py`. O "final" é o
  `so_assento_mfcc_vcont`, o do Resumo.
- Reprodução: `python 01_CODIGO/analise/Sabatina_Confundidores.py` a partir de
  qualquer diretório (≈ 7 min), com o ambiente de `Python/.venv`.
