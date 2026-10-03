# Relatório de revisão do TCC — 15/09/2026

| | |
|---|---|
| **Trabalho** | *Detecção de Degradação de Suspensão Veicular por Vibração com um Único Acelerômetro* — Gabriel S. Mozel |
| **Versão revisada** | `LATEX_TCC/TCC_artefato_revisado.html` (artefato publicado, versão 13) e `TCC_Gabriel_Mozel.pdf` (85 páginas), ambos de 15/09/2026 |
| **Relatório anterior** | `Relatório de revisão do TCC_Manus_AI.md`, sobre o PDF de 14/09 |
| **Critério** | Banca definida em `Revisor/prompt.txt`: exige número e física, separa o demonstrado do afirmado, e concede o ponto quando a resposta é quantitativa |
| **Evidência nova usada** | Correções de 15/09 (versão definitiva dos resultados; Validação 2 reexecutada) e experimentos da sabatina simulada de 15/09 (`01_CODIGO/analise/Sabatina_Confundidores.py`) |

---

## Parecer em um parágrafo

As duas correções de maior prioridade do relatório anterior foram feitas, e bem
feitas. O Resumo, o Abstract, as tabelas e a conclusão agora vêm de uma única
execução, e a Validação 2 foi reexecutada em vez de ser apenas rebaixada. A banca
concede os dois pontos. A reexecução, porém, produziu o dado mais incômodo do
trabalho até aqui: **6,53 p.p. na cadeia completa**, contra 3,19 no teste interno,
por duas classes de via trocadas a 20 km/h. Some-se a isso o que a sabatina mediu:
o sistema não enxerga amortecedor gasto, lê nível de energia a ~16 p.p./dB e erra
45–52 p.p. numa via entre duas classes ISO. O problema do trabalho deixou de ser
de coerência entre números e passou a ser de **alcance da afirmação**. O Resumo
ainda conclui que "o diagnóstico é viável sem instalar sensores no veículo", e é
essa frase que a banca vai atacar.

**Veredito: revisão maior.** O problema restante é de enquadramento, não de método.

---

## 1. Situação dos apontamentos do relatório anterior

| # | Apontamento (prioridade) | Situação | Evidência na versão de 15/09 | O que falta |
|---|---|---|---|---|
| 1 | Resumo e Abstract com métricas diferentes (muito alta) | **Corrigido** | Os dois dizem 3,19 p.p. (3,29 ± 0,11 em validação cruzada) e 100,00 % (99,91 ± 0,15 %). Tabelas 13, 20, 24 e 25, Figura 16 e Seção 6.1 vêm de `so_assento_mfcc_vcont.json` (10/09, 13:05). Os arquivos de métricas de 03/09 foram substituídos | Ver §2.1: o Resumo reporta um sistema que o próprio texto não recomenda para celular |
| 2 | Validação externa do sensor único não reproduzível (muito alta) | **Corrigido — reexecutado** | Mesmas 48 condições da execução de 03/09, regeradas pelo simulador corrigido e conferidas ponto a ponto. Final 6,53 p.p., referência 4,75, genérico 3,42. O 3,44 aparece só como registro histórico marcado "não verificado" (Tabela 21, parte inferior) e fora de toda conclusão | Ver §2.2 |
| 3 | Campos incompletos no PDF (muito alta) | **Corrigido (15/09, tarde)** | Os valores apareciam na tela, mas sumiam na extração de texto: as fórmulas em linha eram SVG do MathJax ("é de %" em 5.2, 5.5.1, 6.4 e B.7; "( )" no particionamento da 4.2). As 181 fórmulas em linha (111 distintas) viraram texto HTML comum, com a mesma aparência. Na extração do novo PDF (86 p.), zero campos vazios; "99,91 ± 0,15 %" nas 8 menções; p. 27 com "(2592 simulações)… (864)… (864)". O DOCX traz os mesmos valores | As 26 equações numeradas continuam como fórmula (visíveis no PDF, nativas no DOCX), como é usual |
| 4 | Equivalência MATLAB–Python afirmada além da evidência (muito alta) | **Parcial** | 3.1 e 6.4 trazem a ressalva de que não houve execução comparada | O objetivo específico da 1.2 ainda diz "verificando a equivalência numérica", e a B.5 diz que a conferência "confirmou a equivalência". O teste V3 continua não feito |
| 5 | Conclusão sugere viabilidade prática imediata (alta) | **Pendente** | Resumo: *"Conclui-se que o diagnóstico é viável sem instalar sensores no veículo."* 6.1: *"o custo marginal de hardware não é apenas baixo, é nulo."* | Agora pesa mais: ver §3 |
| 6 | Campanhas antigas e novas misturadas (alta) | **Parcial** | As legendas das Tabelas 13, 16, 20, 22 e 24 passaram a nomear a campanha; as Figuras 9 e 10 foram regeradas (14/09); o Apêndice A.9 rastreia cada resultado | Não há tabela de rastreabilidade no corpo do texto. As Tabelas 8–11 e 17 continuam na campanha em grade sem dizê-lo na legenda |
| 7 | Frases metadiscursivas e categóricas (média) | **Pendente** | "merece registro" (2.1.1); "determinante" (2.2.1, 2.3, 6.3.3); "decisiva" (4.4, 5.8.2); "Registre-se" (6 vezes); "Cabe registrar/destacar" | Reescrever com o conteúdo, não com o anúncio dele |
| 8 | Ritmo uniforme e vocabulário abstrato (média) | **Pendente** | A introdução ainda abre com "campo consolidado, porém em constante evolução"; "foco central deste estudo"; "a transposição desta tecnologia"; "a cadeia completa consome 5 ms" (6.2.2) | O verbo **"compra"** ("o chassi compra 0,93 p.p.") foi mantido nas correções de hoje, em 5.7 e 6.1 — quatro ocorrências |
| 1.2 | Contradição aritmética na 6.1 (3,98 × 3,21 = 0,08) | **Corrigido** | 6.1: "3,19 contra 3,00"; 5.8.4: "3,19 e 3,00"; Tabela 22: total corrigido para 2,47 / 5,86 / 3,00 | — |
| 1.4 | Resultados anteriores à correção do simulador | **Corrigido no que sustenta conclusões** | Tabela 21 histórica separada e marcada; Figura 16 regerada; totais da Tabela 22 atualizados | Tabela 8 (Estágio 1 da referência) ainda vem da campanha A com LSTM, anterior à correção; está ressalvada, não atualizada |
| 3.1 | Terminologia | **Parcial** | "full car" já vem após "modelo de veículo completo" | "integridade" (Resumo, 4.3, 5.9) alterna com "saúde". Via, pista e estrada não foram padronizadas |
| 3.3 | Legendas que antecipam a conclusão | **Pendente** | Figura 22: "Resposta a valores nunca vistos: a regressão produz uma nuvem contínua…" | — |
| 4 | Introdução: "segurança ativa" | **Pendente** | "antes que comprometam a segurança ativa" | As referências citadas medem estabilidade e dirigibilidade |
| 4 | Fundamentação: o logaritmo "separa a excitação da resposta" | **Pendente — e agora contradito** | 2.5: "O logaritmo converte produtos em somas — separando a excitação da via da resposta do sistema" | Ver §3, ataque C: com um único sensor, essa separação **não é identificável** |

**Balanço:** das 8 prioridades do relatório anterior, 3 corrigidas (a terceira na
tarde de 15/09), 2 parciais e 3 pendentes. As pendentes são todas de texto, não
de dados.

---

## 2. As correções de hoje, avaliadas pela banca

### 2.1 Versão definitiva dos resultados — ponto concedido

Foi feito o que se pedia, e mais. Foi identificada a causa: os arquivos de
métricas indicados no Apêndice A.9 eram de 03/09, anteriores à correção do
simulador. Foi escolhida a execução pelo critério certo: a Tabela 26 descreve o
treinamento com velocidades contínuas, e é esse o modelo que o `diagnosticar.py`
usa. A escolha foi declarada, e a comparação com a referência passou a ser feita
na mesma campanha, o que baixou o "ganho do chassi" de 1,5 para 0,93 p.p. A
banca concede.

**A crítica que nasce da correção.** O Resumo agora reporta, com precisão, o
**sistema final**. Mas o próprio trabalho mostra que esse sistema não é o que se
deve usar num celular:

| | sistema final (o do Resumo) | modelo genérico (o recomendado na 6.2.3) |
|---|---|---|
| teste interno | 3,19 p.p. | — |
| ruído de 300 µg/√Hz (5.6.4) | **14,6 p.p.** | 2,9 p.p. |
| cadeia completa, 48 simulações (5.8.1) | **6,53 p.p.** (2 vias erradas) | 3,42 p.p. (via certa nas 48) |
| simulador independente, 840 simulações (5.8.3) | 42,8 p.p. — **versão anterior** do sistema (09/09), reamostrada; nunca refeito com o modelo definitivo | 2,83 p.p. |

O Resumo e o Abstract descrevem o sistema que falha nas condições do título
(celular, hardware desconhecido) e omitem o que funciona nelas. É preciso uma de
duas coisas: reportar o genérico como sistema de campo, ou condicionar a frase
final ("em simulação sem ruído de medição, com a via corretamente classificada").
Falta também aplicar o modelo definitivo às 840 simulações do simulador
independente: a Tabela 23 ainda compara o genérico com uma versão anterior do
sistema final.

### 2.2 Validação 2 reexecutada — ponto concedido

É o tipo de correção que distingue um trabalho honesto. As 48 condições foram
reconstruídas pelo padrão de amostragem do exportador; a campanha foi identificada
por comparação numérica; a entrada foi conferida contra uma nova simulação (a
diferença deu zero); e foi verificado que as sementes de via não aparecem em
nenhum treino. O resultado, **pior** que o histórico, foi publicado no lugar do
valor que o favorecia. A banca concede o ponto sem ressalva.

**As críticas que nascem do resultado:**

1. **"Externa" não é externa.** As 48 simulações são do mesmo simulador, com os
   mesmos parâmetros. A seção foi renomeada para "cadeia completa a partir do
   sinal bruto", mas a 1.2 ainda promete validar "em três condições
   independentes" e a 5.8 ainda chama as três de "validações independentes". A
   única validação por código independente é a da 5.8.3, e nela o sistema final
   só funciona depois de reajustado.
2. **A faixa operacional declarada não se sustenta na borda.** O trabalho declara
   20 a 120 km/h. A 20 km/h o erro do sistema final é de **27,4 p.p.**, e os dois
   erros de via ocorrem com confiança de 0,56 e 0,65. Ou se restringe a
   afirmação a ≥ 40 km/h, ou se implementa uma **opção de rejeição**: não
   diagnosticar quando a confiança do Estágio 1 fica abaixo de um limiar. Nesta
   amostra, um limiar de 0,70 rejeitaria 4 das 48 simulações — as duas erradas e
   duas certas, todas a 20 km/h — e o erro nas 44 aceitas cairia para 2,60 p.p.
   O limiar tem de ser ajustado e verificado em mais dados, não adotado a partir
   de quatro pontos.
3. **Amostra pequena.** São 48 simulações, duas por combinação de classe e
   velocidade, uma realização de via por par. O 6,53 depende de dois casos.
   Falta intervalo de confiança (reamostragem por par de via e velocidade) e,
   idealmente, a mesma validação sobre as outras onze campanhas de semente que
   existem em disco (`resultados_10` a `resultados_60`).
4. **A frase "a cascata não introduz erro" morreu fora do teste.** O texto de
   hoje já registra isso (5.5, 5.7, 5.8.4, 6.4), e a banca concede. Mas o Resumo
   continua apresentando a cascata sem essa condição.

---

## 3. Novas críticas — com número

Todos os números abaixo foram medidos em 15/09 no próprio simulador do trabalho:
vias B e C, 80 km/h, seis registros por célula, salvo indicação. São ordens de
grandeza, não caracterização. Detalhes em
`04_DIARIO/2026-09-15_sabatina_banca_perguntas_respostas_referencias.md`.

| Ataque | Crítica | Número | Onde o texto tem de mudar | Prioridade |
|---|---|---|---|---|
| **A** mecanismo | A Equação 10 degrada k e c juntos. Amortecedor gasto perde c, e a mola não perde rigidez. Com só o amortecedor a 50 %, o modo 2 não se move (1,603 Hz) e o sistema lê **97 % de saúde**. Com só a mola a 50 %, lê 56 %. O método mede perda de rigidez de mola | 97 % lido para amortecedor a 50 % | 2.4 (justificativa da Eq. 10), 6.4, Resumo; não está entre as limitações com número | **muito alta** |
| **B** linearidade | O modelo linear é defensável nas vias A–C (DLC ≤ 0,31). Na via D a partir de 80 km/h, o pneu fica em tração 1,2–5,3 % do tempo e o curso 3σ chega a 70–111 mm. Cerca de 10 % do conjunto de treino está nesse regime | DLC 0,44–0,62 | 6.4; restringir a afirmação a A–C ou modelar o contato | alta |
| **B** Newmark | A 2.2.1 calcula Δt ≤ 0,88 ms e na frase seguinte adota 1 ms "que satisfaz a Equação 5". Pela própria Eq. 5, o maior autovalor é 237 Hz, o que exige Δt ≤ 0,42 ms. A defesa correta existe (modos da banda de 0,5–50 Hz com alongamento < 1,2 %), mas não é a que está escrita. A convergência não é monótona a 60 km/h | 16 % de alongamento a 237 Hz; < 0,03 % nos modos de diagnóstico | 2.2.1 | **muito alta** (erro de texto que a banca acha em 1 minuto) |
| **C** fixação e nível | O Estágio 2 pondera sobretudo o **c₀** (nível de energia): +187 p.p. por desvio padrão. Resultado: **15,6 p.p. por dB**. 3 % de erro de ganho → ±4 p.p.; celular sobre suporte de 4–6 Hz → 43–90 p.p.; sobre espuma a ~25 Hz → +9 p.p. Com um sensor e sinal estacionário, via, suspensão e fixação só se observam como produto: a "separação" da 2.5 não é identificável | 15,6 p.p./dB | 2.5 (a frase do logaritmo), 6.4 (a limitação de montagem sem número) | **muito alta** |
| **D** cascata | As classes ISO são discretas no treino e contínuas na rua. Com rugosidade a um quarto de degrau, o erro é de +19 a +24 p.p. (a classe certa é atribuída, mas o nível difere 1,5 dB); no meio do degrau, 45–52 p.p. A reexecução da 5.8.1 mostrou o mesmo mecanismo a 20 km/h | 45–52 p.p. entre B e C | 6.4; trabalho futuro "acoplamento probabilístico" (a passagem suave **não** resolve, porque as predições por classe distam ~94 p.p.) | **muito alta** |
| **E** ocupante | O modo 2 se desloca +3,2 % com 60 kg e −3,6 % com 110 kg, contra −15 % da degradação. O viés medido vai de +5,9 a −2,2 p.p. Só as massas foram escaladas; a não linearidade do corpo (a ressonância cai com a amplitude) não é representável | ~8 p.p. de amplitude | 6.4 (limitação "ocupante único" sem número) | alta |
| **F** via real | Um único buraco de 3 cm × 1 m num registro de 30 s leva o sistema final a 34 p.p. na saúde de 100 % e erra a via em 1 de 3. O genérico fica em 4,1. A agregação por média não rejeita eventos; a mediana de 11 quadros toleraria até 5 contaminados | 14,1 p.p. de média | 2.9 e 6.4 | média |
| **F** outro veículo | Não há nenhuma transferência entre veículos. As 840 simulações da 5.8.3 usam o mesmo modelo e os mesmos parâmetros. A banda mais sensível (4,3 Hz) é um zero do filtro de entre-eixos e muda com a distância entre eixos | +150 kg de carga → −9 p.p. | Título/Resumo: "de um veículo simulado" | alta |
| **G** curva | A entrada numa curva a 0,3 g excita o modo de rolagem com ~0,6 m/s² de pico no assento, contra 0,79 m/s² RMS da via B a 80 km/h: mesma ordem, mesma banda. A 6.2.3 não especifica como descartar janelas com curva ou frenagem (giroscópio, GPS, vetor gravidade) | 0,6 contra 0,79 m/s² | 6.2.3 | média |
| **H** verificação | V3 (execução comparada com o MATLAB) continua pendente, e o objetivo específico ainda promete "equivalência numérica" | — | 1.2 | alta |

**Achados de texto novos**, todos simples de corrigir:

- **A.7.2** diz que a reta de calibração "foi ajustada sobre as simulações
  externas da Seção 5.8.1". Depois de hoje, a 5.8.1 descreve a reexecução sobre a
  campanha B, que não foi usada para calibrar nada. É preciso conferir de onde
  veio a calibração (provavelmente das 840 simulações da 5.8.3) e corrigir a
  remissão.
- **"Sinal bruto"** passou a aparecer sete vezes. Na 5.8.1 é correto (aceleração
  sem pré-processamento antes do MFCC), mas a primeira ocorrência precisa dizer
  exatamente o que "bruto" significa, como pediu o relatório anterior.
- **O contexto do revisor** (`prompt.txt`) ficou desatualizado; ver §5.

---

## 4. A frase que a banca vai exigir

A pergunta H do revisor: em uma frase, sem a palavra "campo", o que foi
demonstrado. Com os dados de hoje, a resposta honesta é:

> *"Numa simulação linear, sem ruído de medição, de um único veículo, com um
> ocupante de 91,3 kg, carga e pneus fixos, trajeto reto a velocidade constante e
> sensor rígido no assento, uma regressão Ridge sobre MFCC estima com cerca de
> 3 p.p. de erro uma perda simultânea de rigidez e amortecimento numa suspensão,
> desde que a classe de rugosidade da via seja identificada corretamente — o que
> falhou em 2 de 48 casos a 20 km/h e falha sempre que a rugosidade fica entre
> duas classes ISO."*

Se o texto não conseguir sustentar essa frase no Resumo, a banca vai obrigá-lo a
dizê-la na defesa.

---

## 5. O contexto do revisor que ficou desatualizado

O `prompt.txt` foi escrito sobre a versão de 14/09. Os fatos abaixo mudaram e
devem ser atualizados antes de uma nova rodada:

| No `prompt.txt` | Na versão de 15/09 |
|---|---|
| "dt fixed at 0.5 ms" | O texto e o código usam **1 ms**, e o texto se contradiz (ataque B) |
| "Rayleigh damping" | `C` é montada de amortecedores discretos, não proporcional |
| "headline 3.21 p.p. MAE" | **3,19 p.p.** (execução definitiva, velocidades contínuas) |
| "regression interpolates (2.83 vs 2.25 p.p.)" | **2,47 contra 2,25 p.p.** (totais da Tabela 22 corrigidos); com os modelos definitivos, fora da grade em saúde e velocidade: 3,00 (final) e 2,38 (referência) |
| "Validation 2 unreproducible… never run" | **Reexecutada**: 6,53 / 4,75 / 3,42 p.p. |
| "§5.6.3 … Stage 2 explodes to 180 p.p." | Delineamento antigo; com velocidade contínua e 30 s, 3,15 p.p. a 20 km/h no teste interno — mas 27,4 p.p. na reexecução da 5.8.1 |
| "phone on foam 4–8 Hz" | Celular sozinho sobre espuma: ~16–35 Hz; 4–6 Hz é o celular no bolso, sobre o ocupante |

---

## 6. Veredito

**(i) Decisão.** Revisão maior. Os números agora são coerentes e rastreáveis. O
que falta é o texto afirmar apenas o que eles sustentam.

**(ii) As três passagens mais fracas, citadas do texto:**

1. *"Conclui-se que o diagnóstico é viável sem instalar sensores no veículo."*
   (Resumo) — contra 97 % lidos para amortecedor gasto, 15,6 p.p./dB de
   sensibilidade ao nível, 6,53 p.p. na cadeia completa e 14,6 p.p. com ruído de
   celular no sistema que o Resumo descreve.
2. *"Adota-se, neste trabalho, Δt = 1 ms fixo, o que satisfaz a Equação 5."*
   (2.2.1) — o parágrafo anterior calcula 0,88 ms.
3. *"O logaritmo converte produtos em somas — separando a excitação da via da
   resposta do sistema."* (2.5) — com um único sensor e sinal estacionário, essa
   separação não é identificável. É exatamente por isso que o c₀ carrega via,
   ganho, pneu e fixação junto com a degradação.

**(iii) As três perguntas que o aluno precisa saber responder antes da defesa:**

1. "Com só o amortecedor a 50 %, o que o seu sistema lê?" — *97 %. Ele mede a
   mola; a assinatura de amortecimento (~2,6 dB de pico no modo 2) está no mesmo
   canal de nível que a via e o sensor.*
2. "Por que a sua validação em cadeia completa erra o dobro do teste interno?" —
   *Duas vias trocadas a 20 km/h, com confiança de 0,56 e 0,65, custam ~94 p.p.
   cada; sem elas, 2,70 p.p. A correção é uma opção de rejeição ou um Estágio 2
   que não dependa do nível.*
3. "O que acontece numa via que não é exatamente A, B, C ou D?" — *45–52 p.p. no
   meio do degrau, porque o Estágio 2 compensa cada classe com ~94 p.p.
   Rugosidade real é contínua.*

**(iv) O que o trabalho faz melhor que a maioria.** A disciplina de
autoauditoria. Hoje ela foi posta à prova duas vezes, e nas duas o aluno
escolheu o número verdadeiro contra o conveniente: trocou 3,21 por 3,19 porque
era o sistema descrito, e publicou 6,53 no lugar de 3,44 porque era o valor
verificável. Linhas de base, permutação, validação cruzada por grupos,
normalização em densidade espectral e um diário que corrige as próprias
atribuições no mesmo dia. Poucos trabalhos sabem dizer, com número, onde não
funcionam; este sabe.

---

## 7. Plano de ação, em ordem de valor sobre custo

| # | Ação | Tipo | Custo | Fecha |
|---|---|---|---|---|
| 1 | Reescrever a frase final do Resumo e do Abstract e o fim da 6.1 com o que foi demonstrado (§4); retirar "custo … é nulo" | texto | 30 min | §1 item 5, §2.1, §6 (ii-1) |
| 2 | Corrigir a 2.2.1: critério pela banda de análise, tabela de alongamento de período | texto | 30 min | ataque B, §6 (ii-2) |
| 3 | Reescrever a frase do logaritmo na 2.5 (sugestão do relatório anterior, que já estava certa) | texto | 10 min | ataque C, §6 (ii-3) |
| 4 | Objetivo da 1.2 e B.5: "conferência estrutural", não "equivalência numérica" | texto | 10 min | §1 item 4 |
| 5 | ~~Valores numéricos das fórmulas em linha como texto simples~~ — **feito** (15/09, tarde) | texto | — | §1 item 3 |
| 6 | Remissão da A.7.2; legenda da Figura 22; "compra"; "integridade" → "saúde"; "segurança ativa" | texto | 30 min | §1 itens 7, 8, 3.1, 3.3 |
| 7 | Levar para a 6.4, com número: amortecedor sozinho (97 %), 15,6 p.p./dB, via entre classes, DLC na via D, 20 km/h | texto | 1 h | ataques A–E |
| 8 | Estágio 2 sem c₀/c₁ (só forma): custo em erro e ganho em robustez | experimento | 30 min | ataques C, D e E de uma vez |
| 9 | Opção de rejeição pelo Estágio 1, com limiar ajustado em validação e testado nas onze campanhas de semente | experimento | 1 h | §2.2 itens 2 e 3 |
| 10 | Grade 2D (d_k, d_c) e campanha com c_n contínuo | experimento | 2–3 h | ataques A e D |
| 11 | V3 com o orientador | experimento | depende do MATLAB | ataque H |

Os itens 1 a 7 são só texto (cerca de 3 h no total) e respondem a todas as
pendências de redação dos dois relatórios. O item 8 é o experimento que pode
virar o resultado mais forte da defesa.

---

## 8. Checklist atualizado

### Coerência dos resultados
- [x] O resumo e o abstract apresentam os mesmos números.
- [x] A conclusão usa apenas resultados reproduzidos.
- [x] Todas as diferenças aritméticas foram recalculadas (6.1, 5.8.2, 5.8.4, Tabela 22).
- [x] As Tabelas 13, 20, 24 e 25 usam a mesma execução; a 21 separa reexecução e histórico.
- [ ] Cada figura informa a campanha e a versão do simulador (feito nas principais; faltam 8–11 e 17).
- [x] Resultados anteriores à correção do simulador foram atualizados ou marcados como históricos.
- [x] O intervalo de confiança do Estágio 1 está preenchido (visível no PDF).
- [x] Não existem símbolos ausentes na extração de texto do PDF (181 fórmulas em linha convertidas em texto, 15/09 à tarde).

### Método e validade
- [ ] Está indicado quais variáveis foram usadas no treinamento e quais apenas geraram os dados.
- [ ] Está claro se o teste é por simulação, quadro, janela, semente ou campanha.
- [x] A separação entre perfis de via de treino e teste está demonstrada (incluindo a reexecução: sementes 701–724 × 1001–3924).
- [x] A separação entre velocidades vistas e não vistas está descrita.
- [x] A validação do sensor único na cadeia completa foi reexecutada.
- [ ] A equivalência MATLAB–Python é descrita como conferência estrutural **em todo o texto** (falta 1.2 e B.5).
- [ ] O texto não afirma validação em campo — nem viabilidade sem condição (Resumo).
- [ ] A degradação só do amortecedor está entre as limitações, com número.
- [ ] A faixa operacional de velocidade reflete o resultado a 20 km/h.

### Estilo
- [ ] Foram removidas aberturas genéricas e frases de efeito (introdução, 6.1).
- [ ] "Determinante", "decisiva", "merece registro", "compra" foram substituídos.
- [ ] As legendas descrevem as figuras sem antecipar a interpretação (Figura 22).
- [ ] A conclusão não promete implantação prática além do que foi testado.

---

## Referências desta revisão

- Relatório anterior: `Revisor/Relatório de revisão do TCC_Manus_AI.md`.
- Critério da banca: `Revisor/prompt.txt`.
- Correções de 15/09: `TCC_Final/04_DIARIO/2026-09-15_versao_definitiva_dos_resultados.md` e `2026-09-15_validacao2_reexecutada.md`.
- Números novos: `TCC_Final/04_DIARIO/2026-09-15_sabatina_banca_perguntas_respostas_referencias.md`; `TCC_Final/03_RESULTADOS/metricas/sabatina_*.csv`, `validacao2_reexecucao_metricas.json`, `teste_fora_da_grade_vcont.csv`.
- Página do PDF conferida visualmente: 42 (Tabela 15 e o intervalo de confiança do Estágio 1).

> Este relatório não substitui a conferência das normas da UFRGS e da ABNT. Os
> números da §3 vêm de seis registros por condição e servem como ordem de
> grandeza para a defesa, não como resultados para o texto final sem ampliação.
