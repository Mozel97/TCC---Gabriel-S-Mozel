# 28/09/2026 — Estrutura das 20 páginas: o que entra em cada capítulo

Entrada de planejamento de escrita, não de resultado. Registra a decisão de
conteúdo capítulo por capítulo para a reescrita do relatório no formato do TCC,
a partir do orçamento de páginas proposto pelo orientador.

**Origem.** E-mail do orientador após a leitura do material completo, antes de
sua viagem, com retorno em **8 de outubro**. Três pedidos explícitos:

1. Colocar o trabalho **no formato do TCC**, para que o excesso de tamanho fique
   mensurável.
2. Caber em **20 páginas**, contra as 85 atuais.
3. **Retirar do documento a "cara de IA"**, que segundo ele "certamente seria
   criticado fortemente".

Ele também registrou que, no formato atual, ficou perdido na leitura, e que sua
avaliação e correção seriam melhores com o trabalho já no formato.

---

## 1. O orçamento de páginas proposto

| # | Capítulo | Páginas |
|---|---|---|
| 1 | Introdução, motivação e objetivos | 1 |
| 2 | Revisão bibliográfica | 2 |
| 3 | Fundamentação teórica | 5 |
| 4 | Metodologia | 2 |
| 5 | Testes numéricos e comparações entre as ML | 6 |
| 6 | Discussões | 3 |
| 7 | Conclusão | 1 |
| | **Total** | **20** |

### Diferenças em relação ao plano de 15 páginas discutido antes

O orçamento dele não é uma versão reduzida do plano anterior. Muda o desenho:

- **Revisão bibliográfica passa a ser capítulo próprio.** Hoje não existe: o
  conteúdo está diluído nas Seções 2.8, 2.9 e 2.10 da fundamentação. Precisa ser
  escrito do zero.
- **Fundamentação teórica cresce para 5 páginas.** O plano anterior a reduzia a
  2,5. Aqui o movimento é expandir, não cortar. É o capítulo que uma banca de
  engenharia mecânica efetivamente avalia.
- **Discussões passa a ser capítulo próprio, com 3 páginas.** Hoje a
  interpretação está entremeada nos resultados. Essa mistura é a causa provável
  do "fiquei perdido na leitura".
- **Resultados ganham 6 páginas com a comparação entre métodos no centro**, e
  não como uma subseção entre outras.

---

## 2. Capítulo 1 — Introdução, motivação e objetivos · 1 página

Sem figuras e sem tabelas. Quatro parágrafos e uma lista de objetivos.

- **Contexto.** A suspensão concilia aderência, conforto e controle; molas e
  amortecedores degradam de forma gradual e silenciosa.
- **Consequência prática.** A troca por quilometragem substitui componente
  sadio ou mantém em serviço conjunto comprometido. É o gancho da manutenção
  preditiva.
- **Oportunidade.** Acelerômetro ubíquo, em smartphone ou já embarcado. O custo
  de aquisição deixou de ser a barreira.
- **Lacuna**, em uma frase, porque o desenvolvimento vai no Capítulo 2: o
  diagnóstico existente pressupõe sensor dedicado, bancada ou excitação
  conhecida, enquanto em operação real via e velocidade variam e são
  desconhecidas.
- **Objetivo geral.** Estimar o grau de degradação da suspensão dianteira
  esquerda a partir de um único acelerômetro, sem conhecimento prévio da via.
- **Objetivos específicos**, quatro itens: converter e conferir o simulador de
  20 GL; gerar a base de simulações; comparar representações de sinal e modelos
  de aprendizado; avaliar a generalização fora das condições de treino.

Fontes no acervo: `00_DOCUMENTACAO/01_visao_geral_e_objetivos.md` e Seção 1 do
artefato atual.

---

## 3. Capítulo 2 — Revisão bibliográfica · 2 páginas

**Capítulo novo.** A matéria-prima já está em
`LATEX_TCC/01 - Revisão Bibliografica/`. Organizar por blocos temáticos, não em
ordem cronológica, e fechar com a lacuna.

| Bloco | O que entra | Referências do acervo |
|---|---|---|
| Vibração para monitoramento de condição | A tradição em máquinas rotativas e engrenagens, e o que nela já é consolidado | Menegazzo (2021), Klaus Jürgen (2021), Lee (2021), Scarpari (2023) |
| Diagnóstico de suspensão por aprendizado de máquina | O estado da arte direto do problema e o pressuposto de cada trabalho | Baicoianu (2022), Ott (2025), Colpo (Enebi) |
| Representação do sinal | MFCC fora do domínio da fala, e por que um descritor cepstral migra para vibração | Abdul (2022), Kasim (2023) |
| Modelos para séries temporais e aprendizado informado pela física | NARX, LSTM, PINN, filtro de Kalman com redes | Silva (2019), Rodrigues (2004), Kalman e redes neurais, Ott (2025) |

Decisões de conteúdo:

- **Uma tabela comparativa**, de 8 a 10 linhas: trabalho, sinal de entrada,
  representação, modelo, saída, pressuposto limitante. É ela que transforma uma
  lista de resumos em revisão crítica, e é ela que sustenta o parágrafo da
  lacuna.
- **Parágrafo de fechamento.** Nenhum dos trabalhos reúne, ao mesmo tempo,
  estimativa de degradação como grandeza contínua, sensor único, via desconhecida
  e velocidade não estacionária. É o encaixe do trabalho.
- **Não resumir artigo por artigo.** Em duas páginas, cada bloco tem cerca de
  quatro parágrafos, e cada trabalho aparece por uma função no argumento.
- As dissertações do grupo e o artigo do Colpo precisam aparecer.

---

## 4. Capítulo 3 — Fundamentação teórica · 5 páginas

Só teoria. Nenhum resultado do trabalho entra aqui.

| Seção | Pág. | Conteúdo | Apoio visual |
|---|---|---|---|
| 3.1 Modelo de dinâmica vertical de 20 GL | 1,5 | Equação matricial de movimento, os vinte graus de liberdade, acoplamento entre veículo completo e biodinâmica do ocupante, parâmetros concentrados | `fig15_modelo_20gl` |
| 3.2 Excitação de base pela ISO 8608 | 0,75 | PSD de deslocamento, classes A a D, síntese espectral do perfil, conversão de frequência espacial em temporal pela velocidade | — |
| 3.3 Integração de Newmark | 0,5 | Formulação, escolha do passo, critério de convergência | `fig21` sai; o resultado da convergência fica em uma frase |
| 3.4 Assinatura espectral da degradação | 1,0 | Problema de autovalores generalizado; a redução proporcional de rigidez e amortecimento desloca as frequências naturais e altera a FRF sem mudar a amplitude RMS total; corolário: descritor de amplitude não discrimina, descritor espectral discrimina | Tabela de frequências naturais por grau de saúde |
| 3.5 Coeficientes cepstrais em escala mel | 0,75 | Banco de filtros mel reescalado para 0,5 a 50 Hz, logaritmo, DCT; por que o cepstro separa envelope de estrutura fina; colinearidade dos coeficientes | `fig14_pipeline_mfcc` |
| 3.6 Modelos de aprendizado | 0,5 | Ridge e regularização L2, logística multinomial, Random Forest, LSTM, NARX, PINN, em um parágrafo curto cada | `fig18_arquiteturas` sai |

**A Seção 3.4 é a mais importante do trabalho.** É ela que faz o uso de MFCC ser
uma decisão de engenharia derivada da física, e não a escolha de quem testou
atributos até um funcionar. Se alguma seção merece uma página inteira, é esta.

---

## 5. Capítulo 4 — Metodologia · 2 páginas

Apertado. O leitor precisa poder replicar; o porquê ficou no Capítulo 3.

- **4.1 Delineamento.** Fatores (classe de via A a D, velocidade, grau de saúde
  de 50 a 100 %), campanhas, 14 400 simulações, 120 horas de sinal a 1 kHz.
  Tabela das campanhas.
- **4.2 Extração de atributos.** Janelamento de 10 s, descritores estatísticos
  contra MFCC, agregação por registro, dimensão dos vetores de cada estágio.
- **4.3 Particionamento com agrupamento por semente de perfil de via.** Não
  cortar e não encolher. É a defesa contra a acusação de vazamento.
- **4.4 Arquitetura em cascata e configurações de sensoriamento.** Estágio 1
  para a classe da via, Estágio 2 para a degradação condicionada à classe
  predita; só assento contra chassi mais assento. `fig16_pipeline`.
- **4.5 Métricas e protocolo.** Erro absoluto médio em pontos percentuais,
  acerto exato e dentro de uma faixa, R², ρ de Spearman, F1; validação cruzada
  por semente, teste de permutação, linhas de base.

---

## 6. Capítulo 5 — Testes numéricos e comparações entre as ML · 6 páginas

Ordenar como progressão de evidência, não como catálogo de experimentos.

| Seção | Pág. | Conteúdo | Apoio visual |
|---|---|---|---|
| 5.1 Evidência espectral no dado simulado | 0,75 | FFT do assento nos seis graus, mesma via e mesma velocidade, confirmando a previsão de 3.4 | `fig13_espectro_degradacao` |
| 5.2 Estágio 1, classificação da via | 0,5 | F1 e acurácia, matriz de confusão | Tabela pequena, não figura |
| 5.3 Efeito da representação | 0,75 | Mesmos modelos sobre estatísticas de janela e sobre MFCC. Justifica a decisão central do trabalho | Tabela |
| 5.4 Comparação sistemática entre os métodos | 2,0 | Ridge, Random Forest em classificação e regressão, logística, PINN, LSTM, NARX: F1, erro, faixa, R², ρ, mais coluna de diferença entre treino e teste para sobreajuste. Depois, erro desagregado por velocidade | Tabela principal e figura de erro por velocidade |
| 5.5 Modelo final com um único acelerômetro | 1,0 | Predito contra real e histograma de resíduos; comparação com a referência de dois sensores | `fig20_modelo_final_assento` |
| 5.6 Contexto de referência | 0,5 | Linhas de base, teste de permutação, IC 95 % da validação cruzada | Tabela |
| 5.7 Generalização fora da grade | 0,5 | Graus nunca vistos: a regressão produz resposta contínua, a classificação satura nos rótulos | `fig11_resposta_fora_da_grade` |

**Regra do capítulo: relatar, não interpretar.** Toda frase do tipo "isso ocorre
porque" migra para o Capítulo 6. Essa disciplina é metade da solução para o
"fiquei perdido".

---

## 7. Capítulo 6 — Discussões · 3 páginas

**Capítulo novo, e o de maior retorno.** Recebe tudo o que hoje está entremeado
nos resultados e nos estudos de sensibilidade.

- **6.1 Por que a Ridge supera modelos mais expressivos** (0,75 pág.). Relação
  entre a dimensão do vetor e o número de amostras; o MFCC entrega um problema
  quase linear; LSTM e NARX falham porque estatísticas de janela não carregam a
  informação espectral; o Random Forest sobreajusta, com queda de F1 de 0,382
  contra 0,003 da Ridge. Esse contraste é o argumento mais forte do capítulo.
- **6.2 Regressão contra classificação** (0,5 pág.). Por que formular como
  grandeza contínua muda o comportamento fora da grade, e por que isso importa
  em uso real.
- **6.3 Sensibilidade e limites operacionais** (0,75 pág.). Consolidar em texto
  os quatro estudos hoje espalhados: comprimento de quadro, resolução da grade
  de degradação, grade de velocidades e robustez a taxa de amostragem e a ruído.
  Incluir o colapso entre pontos da grade de velocidades, que é um achado
  desconfortável e é o que dá credibilidade ao resto. `fig23_varredura_velocidade`.
- **6.4 Validação externa** (0,5 pág.). Cadeia completa a partir do sinal bruto,
  6,53 p.p., e a causa identificada da perda de desempenho. Esse número não deve
  ser omitido.
- **6.5 Limitações** (0,5 pág.). Todo o trabalho é simulação, sem ensaio em
  veículo; um único canto de suspensão; degradação modelada como redução
  proporcional de rigidez e amortecimento; medição no assento, e não no bolso do
  ocupante.

---

## 8. Capítulo 7 — Conclusão · 1 página

- Síntese em um parágrafo: o que se estima, com que erro, sob quais condições de
  teste.
- **Contribuições**, três itens: escala mel reescalada para a banda de vibração
  veicular; delineamento com agrupamento por semente e velocidades contínuas;
  formulação por regressão em lugar de classificação.
- **Trabalhos futuros**: validação experimental em veículo instrumentado;
  medição por celular no bolso; múltiplos cantos de suspensão; degradação
  independente de rigidez e amortecimento.

---

## 9. Orçamento gráfico: 8 figuras e 7 tabelas

Consome cerca de 4,5 das 20 páginas. É teto rígido: cada figura a mais custa
meia página de texto.

**Figuras mantidas.** Modelo de 20 GL; pipeline MFCC; cascata de dois estágios;
espectro por grau de degradação; erro por velocidade entre métodos; modelo final
com predito contra real; resposta fora da grade; varredura de velocidade.

**Figuras removidas**, dezesseis: `fig1`, `fig2`, `fig3`, `fig4` (vira coluna de
diferença na tabela), `fig5`, `fig6`, `fig10` (matrizes de confusão viram
tabelas), `fig7`, `fig8`, `fig9`, `fig12`, `fig17`, `fig18`, `fig19`, `fig21`,
`fig24`.

**Tabelas mantidas.** Comparativo da literatura; frequências naturais por grau;
campanhas de simulação; Estágio 1; efeito da representação; comparação de
métodos; linhas de base e intervalo de confiança.

**Sai do corpo.** Apêndice A inteiro, com suas dez subseções de tutorial,
reduzido a uma frase que aponta o repositório; nomenclatura extensa; dicionário
de variáveis; seção de modelos excluídos, que vira duas linhas na tabela
comparativa; fluxograma de operação embarcada. O Apêndice B vale manter
condensado em uma página: documenta as correções do simulador, e isso joga a
favor.

---

## 10. A "cara de IA": o que é estrutural

O orientador foi enfático neste ponto. Parte dos sinais são decisões de
estrutura, não de redação.

1. **Títulos de seção que argumentam.** "Estabilidade incondicional não implica
   exatidão", "Os modos que a degradação efetivamente desloca", "O que se ganha
   ao acrescentar o acelerômetro do chassi", "Modelos excluídos e a razão da
   exclusão". Título de seção é substantivo, não tese: "Convergência da
   integração numérica", "Sensibilidade modal à degradação".
2. **Profundidade de três níveis**, como 5.8.3 e 6.2.3. Limitar a dois. A
   estrutura acima já respeita.
3. **Vinte e sete tabelas em 85 páginas.** É o sinal mais forte de geração
   automática. Passar a sete.
4. **Travessão em excesso** e frases longas em aposto. Vírgula e ponto.
5. **Meta-comentário sobre o próprio texto**: "esta é a tabela mais informativa
   do conjunto", "merece destaque", "três observações a respeito". Remover todos.
6. **Precisão numérica uniforme e excessiva** no texto corrido, como 3,19 e
   99,91 ± 0,15 e 82,52 %. No corpo, arredondar; precisão cheia só nas tabelas.
7. **Listas de três itens paralelos** repetidas ao longo do documento.

---

## 11. Pendências antes de escrever

**O template.** O que está no repositório é `TCC_CIC_UFRGS__Template`, da
Ciência da Computação. Para Engenharia Mecânica o formato é outro, e a contagem
de páginas depende inteiramente dele, porque margens e espaçamento mudam o
resultado em várias páginas. Confirmar com o orientador qual arquivo usar, ou
pedir o modelo do departamento. Sem isso, "20 páginas" é alvo móvel.

**As considerações pontuais do orientador.** Ele afirma ter marcado no material
o que poderia ser mantido ou excluído, além de correções no texto. O arquivo
comentado não está no repositório. Onde a marcação dele divergir desta
estrutura, prevalece a dele.

**Prazo.** Retorno em 8 de outubro. O único capítulo que precisa ser escrito do
zero é o 2; o 6 é recomposição de material existente hoje espalhado. O restante
é corte e remontagem sobre o template correto.
