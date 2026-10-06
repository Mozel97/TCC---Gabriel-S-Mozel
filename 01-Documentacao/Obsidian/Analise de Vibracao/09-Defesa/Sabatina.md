---
tipo: defesa
fonte: 01-Documentacao/Markdown/diario/04_14-15-09_revisao_validacoes_e_resultados_definitivos.md
metricas:
  - 03-QA/metricas/sabatina_confundidores_resumo.csv
  - 03-QA/metricas/sabatina_extra_resumo.csv
  - 03-QA/metricas/sabatina_via_intermediaria_resumo.csv
  - 03-QA/metricas/sabatina_dlc.csv
  - 03-QA/metricas/sabatina_modal.csv
aliases:
  - Sabatina simulada
  - Perguntas da banca
tags:
  - defesa
---

> [!info] Fora do LaTeX
> Resumo da sabatina simulada de 15/09/2026, registrada no diário (fase 4, entrada "Sabatina simulada"). Os números novos daquele dia saíram de `4_avaliacao/Sabatina_Confundidores.py`. As seções citadas no diário (2.2.1, 5.7, 6.4 etc.) são as do relatório longo de 85 páginas; abaixo, cada linha aponta para a seção correspondente do TCC atual.

## O dia em três frases

1. **O sistema não enxerga amortecedor gasto.** Com só o amortecedor a 50 %, lê 97 % de saúde. O que ele mede é a mola.
2. **O Estágio 2 lê nível de energia,** a cerca de 16 p.p. por dB no assento. Tudo o que muda o nível sem mudar a suspensão vira degradação: ganho do sensor, pneu, carga, massa do ocupante, fixação do celular.
3. **A cascata quebra entre as classes de via.** Uma rugosidade a meio degrau entre B e C custa 45 a 52 p.p.

## As três perguntas que é preciso saber responder

| Pergunta | Resposta curta |
|---|---|
| Com só o amortecedor a 50 %, o que o sistema lê? | 97 %. Ele mede a mola. A informação de $\zeta$ existe no sinal (cerca de 2,6 dB de pico no modo 2), mas no mesmo canal de nível que a via e o sensor ocupam. |
| Qual a sensibilidade do Estágio 2 ao nível do sinal? | 15,6 p.p./dB: 3 % de ganho custam 4 p.p., um pneu 20 % mais macio custa 15 e meia classe de rugosidade custa de 20 a 50. |
| Em que regime o modelo linear deixa de valer? | Na classe D a partir de 80 km/h: coeficiente de carga dinâmica de 0,44 a 0,62, pneu em tração de 1 a 5 % do tempo e curso 3σ de 70 a 111 mm. |

## As oito linhas de ataque

### A. O mecanismo: rigidez e amortecimento degradados juntos

- **Pergunta.** Com a degradação só no amortecedor, o modo 2 se move? Quanto do erro vem da frequência e quanto do amortecimento?
- **Resposta com número.** Só amortecedor a 50 %: o modo 2 fica em 1,603 Hz, o $\zeta$ cai cerca de 25 % e o sistema lê 97 %. Só mola a 50 %: lê 56 %. O amortecedor gasto aumenta o valor eficaz do assento em 16 %, e a regra de nível empurra a leitura para "saudável".
- **Réplica esperada.** Molas reais raramente perdem 50 % de rigidez; falham por assentamento ou fratura. O caso "rigidez × 0,5" corresponde a mola quebrada ou suspensão pneumática com vazamento.
- **No TCC.** [[3.4 Degradacao e assinatura espectral]] (hipótese), [[6.2 Alcance do descritor]], [[6.6 Limitacoes]] (item 2).
- **Ação pendente.** Campanha com degradação de rigidez e de amortecimento independentes e saída dupla.

### B. Linearidade e Newmark

- **Pergunta.** Justifique a linearidade no caso degradado, com salto de roda e perda de contato.
- **Resposta com número.** Defensável nas classes A a C (coeficiente de carga dinâmica até 0,31, tração no pneu em até 0,06 % do tempo). Não na classe D a partir de 80 km/h. Sobre o passo: alongamento de período de 16 % no modo de 237 Hz e abaixo de 0,03 % nos modos de diagnóstico; dez casos com passo de 1 e 0,1 ms variaram a saúde em no máximo 0,54 p.p.
- **No TCC.** [[3.3 Integracao de Newmark]], [[6.6 Limitacoes]] (item 4).
- **Ação pendente.** Restringir a afirmação às classes A a C ou modelar contato unilateral no pneu.

### C. A interface entre o sensor e o assento

- **Pergunta.** Um celular solto no banco não é o grau de liberdade do assento. Quanto custa a fixação? Banco ocupado ou vazio?
- **Resposta com número.** Fixação com ressonância de 4 a 6 Hz, dentro da banda: dezenas de pontos de erro, e a 4 Hz o Estágio 1 erra todas as classes. Espuma a 25 Hz: +9 p.p. Ganho de 3 %: cerca de 4 p.p.
- **O argumento de física.** No domínio cepstral, uma função de transferência multiplicativa vira soma. Com um único sensor e sem referência, via, suspensão e fixação só se observam como produto: é um problema de identificabilidade, e não só de engenharia.
- **No TCC.** [[6.2 Alcance do descritor]], [[6.6 Limitacoes]] (item 3).
- **Saídas sem hardware.** Calibração do ganho pela gravidade (seis posições estáticas do aparelho); linha de base por veículo, diagnosticando a mudança em relação à assinatura do próprio carro saudável.

### D. A cascata

- **Pergunta.** O Estágio 1 acerta 100 % porque as classes diferem por fator 2. Pneu e carga não confundem a via?
- **Resposta com número.** Pneu e carga movem o nível em 0,5 a 0,9 dB, contra 6 dB por classe, e o Estágio 1 não erra. O problema é o Estágio 2, que lê esse nível a 15,6 p.p./dB (−9 e −15 p.p.). Com rugosidade a meio degrau entre B e C, o erro vai a 45 a 52 p.p. Entregar as probabilidades em vez da classe não resolve, porque as predições por classe distam cerca de 94 p.p. entre si.
- **No TCC.** [[5.6 Linhas de base e validacao cruzada]], [[6.4 Cadeia completa]], [[6.6 Limitacoes]] (item 6). Conta detalhada do efeito da classe em [[Regressao de Ridge]].
- **Ação pendente.** Estágio 2 sem $c_0$ e $c_1$, só com a forma do espectro: medir o custo em erro e o ganho em robustez. Era a de maior valor por minuto.

### E. Massa e postura do ocupante

- **Pergunta.** Quanto o modo 2 se move entre 60 e 110 kg, comparado com os 15 % da degradação?
- **Resposta com número.** Modo 2 em 1,654 Hz com 60 kg (+3,2 %) e 1,545 Hz com 110 kg (−3,6 %), contra −15 % entre 100 e 50 % de saúde. Viés medido de +5,9 e −2,2 p.p.
- **Réplica esperada.** O corpo humano é não linear: a ressonância desce quando a vibração aumenta, e as classes de via mudam a amplitude. O teste escalou só as massas.
- **No TCC.** [[6.2 Alcance do descritor]], [[6.6 Limitacoes]] (item 7).
- **Saídas.** Perguntar o peso do usuário no aplicativo; sortear o ocupante no treino.

### F. Validade externa: um carro, um modelo de via

- **Pergunta.** A assinatura é de um único conjunto de parâmetros. E a via real tem buracos.
- **Resposta.** Não há transferência entre veículos demonstrada. A banda mais sensível fica perto de um zero de entre-eixos, $f_0 = v/2(a+b)$, que muda com o carro. Um buraco de 3 cm por 1 m desloca a estimativa e, em 2 de 18 registros, troca a classe de via. A média dos 11 quadros não tolera nenhum quadro contaminado; a mediana toleraria até cinco.
- **No TCC.** [[6.5 Comparacao com a literatura]], [[6.6 Limitacoes]] (itens 1, 5 e 7).
- **Ação pendente.** Trocar média por mediana na agregação dos quadros e medir nos dois cenários.

### G. Operação não estacionária: curva, frenagem, orientação

- **Pergunta.** O modo mais sensível é de rolagem, e curva excita rolagem diretamente. Por que não usar o giroscópio?
- **Resposta com número.** Uma curva a 0,3 g dá cerca de 0,6 m/s² de pico no assento, na mesma banda e da mesma ordem do sinal (valor eficaz de 0,79 m/s² na via B a 80 km/h). A simulação não tem curva, então nada nela testaria um detector de curva.
- **No TCC.** [[6.6 Limitacoes]] (item 7) e o uso do giroscópio em [[Trabalhos futuros]].

### H. Verificação e verificabilidade

- **Pergunta.** A conversão para Python nunca foi executada contra o MATLAB. Em uma frase, o que foi demonstrado?
- **Resposta.** A conferência foi de código, parâmetro a parâmetro e matriz a matriz; a comparação das séries temporais continua pendente, com o orientador ([[4.1 Verificacao do simulador]]).

> [!quote] A frase do diário
> "Numa simulação linear, sem ruído, de um único veículo com os parâmetros de Fedatto, um ocupante de 91,3 kg, carga e pneus fixos, trajeto reto a velocidade constante e sensor rígido no grau de liberdade do assento, uma regressão Ridge sobre MFCC estima com erro médio de 3,2 p.p. uma perda proporcional e simultânea de rigidez e amortecimento numa só suspensão, lendo sobretudo o nível e a inclinação do espectro do assento, de modo que não detecta amortecedor gasto sozinho e confunde degradação com rugosidade intermediária, pneu, carga e ganho do sensor."
>
> Versão de uma linha, para o slide: "Em simulação, uma perda de rigidez de mola numa suspensão é legível pelo espectro do assento."

## Plano de ação de 15/09

Estado registrado no diário em 15/09; conferir o que já foi feito.

| # | Ação | Custo estimado | Linha |
|---|---|---|---|
| 1 | Corrigir os erros de texto achados na sabatina | 1 h | H |
| 2 | Reescrever resumo, abstract e discussão com o que foi demonstrado | 1 h | A, C, H |
| 3 | Estágio 2 sem $c_0$ e $c_1$: custo em erro e ganho em robustez | 30 min | C, D, E |
| 4 | Levar ao texto: amortecedor sozinho, 15,6 p.p./dB, via intermediária, contato na via D | 1 h | A, B, D |
| 5 | Grade 2D de degradação de rigidez e amortecimento, saída dupla | 2 h | A |
| 6 | Campanha com rugosidade contínua; Estágio 1 por regressão de $\log G_d(n_0)$ | 1 a 2 h | D |
| 7 | Variante genérica com ocupante, pneu, carga, ganho e fixação sorteados | 3 h | C, E |
| 8 | Critério do passo pela banda de análise | 1 h | B |
| 9 | Cenário "só chassi", celular em suporte | 30 min | C |
| 10 | Mediana em vez de média nos quadros | 20 min | F |
| 11 | Seletor de janelas e calibração de ganho pela gravidade | 1 h de texto | C, G |
| 12 | Atitude estática como atributo para falha de mola | 1 h | A |
| 13 | Comparação das séries temporais com o MATLAB | depende do orientador | H |

Os itens 1, 2 e 4 foram em grande parte absorvidos pela versão de 15 páginas: o alcance do descritor, o nível do sinal, o contato na via D e o buraco estão em [[6.2 Alcance do descritor]] e [[6.6 Limitacoes]].

## Ligações

- Apontamentos formais da revisão de 04/10: [[Apontamentos da banca]]
- Slides da defesa: `03-QA/apresentacao/2026-10-04_apresentacao_TCC_Gabriel_Mozel.pptx`
