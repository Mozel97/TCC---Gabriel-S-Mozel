# Fase 5 (28/09 a 02/10): escrita do texto, de 85 para 15 páginas

Estrutura de 20 páginas, apontamentos do orientador, versão em LaTeX no template oficial, ciclo de verificação contra os dados e ajuste às 15 páginas oficiais.

As entradas abaixo são as originais, na íntegra e em ordem cronológica; só os títulos foram rebaixados um nível. Os caminhos de arquivo citados são os da estrutura antiga; a correspondência com a nova está em `../mapa_antigo_novo.md`.

## Entradas

1. 2026-09-28_estrutura_20_paginas
2. 2026-09-28_estrutura_final_20_paginas
3. 2026-10-01_apontamentos_do_orientador_e_reescrita
4. 2026-10-01_versao_latex_template_oficial
5. 2026-10-02_ciclo_de_verificacao_dos_dados
6. 2026-10-02_ajuste_15_paginas_e_revisao

---

<!-- entrada original: TCC_Final/04_DIARIO/escrita-tcc/2026-09-28_estrutura_20_paginas.md -->

## 28/09/2026 — Estrutura das 20 páginas: o que entra em cada capítulo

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

### 1. O orçamento de páginas proposto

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

#### Diferenças em relação ao plano de 15 páginas discutido antes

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

### 2. Capítulo 1 — Introdução, motivação e objetivos · 1 página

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

### 3. Capítulo 2 — Revisão bibliográfica · 2 páginas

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

### 4. Capítulo 3 — Fundamentação teórica · 5 páginas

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

### 5. Capítulo 4 — Metodologia · 2 páginas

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

### 6. Capítulo 5 — Testes numéricos e comparações entre as ML · 6 páginas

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

### 7. Capítulo 6 — Discussões · 3 páginas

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

### 8. Capítulo 7 — Conclusão · 1 página

- Síntese em um parágrafo: o que se estima, com que erro, sob quais condições de
  teste.
- **Contribuições**, três itens: escala mel reescalada para a banda de vibração
  veicular; delineamento com agrupamento por semente e velocidades contínuas;
  formulação por regressão em lugar de classificação.
- **Trabalhos futuros**: validação experimental em veículo instrumentado;
  medição por celular no bolso; múltiplos cantos de suspensão; degradação
  independente de rigidez e amortecimento.

---

### 9. Orçamento gráfico: 8 figuras e 7 tabelas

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

### 10. A "cara de IA": o que é estrutural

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

### 11. Pendências antes de escrever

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

---

<!-- entrada original: TCC_Final/04_DIARIO/escrita-tcc/2026-09-28_estrutura_final_20_paginas.md -->

## 28/09/2026 (2) — Estrutura FINAL das 20 páginas

Substitui `2026-09-28_estrutura_20_paginas.md`, que não considerava os
apontamentos da pasta `Revisor/`. Esta é a versão para escrever.

Duas fontes de exigência, combinadas:

1. **E-mail do orientador**: formato do TCC, 20 páginas, tirar a "cara de IA",
   com orçamento de páginas por capítulo.
2. **`Revisor/Relatório de revisão do TCC_2026-09-15_V2.md`**: veredito de
   revisão de texto, com quatro limitações ainda não declaradas e três erros
   técnicos pontuais.

Conferido em 28/09: nenhum apontamento do Revisor foi corrigido desde 15/09.

---

### 0. Pré-textuais, fora das 20 páginas

Confirmar com o orientador se contam. Assumindo que não:

| item | observação |
|---|---|
| Capa, folha de aprovação | pelo template do departamento |
| Resumo | 200 palavras, **precisa ser refeito**: a versão atual afirma viabilidade sem condição, que é a passagem mais fraca apontada pelo Revisor |
| Abstract | espelho do resumo |
| Sumário, listas | automáticos |
| Nomenclatura | **cortar**. Definir os 6 a 8 símbolos no texto, na primeira ocorrência |

#### Correção obrigatória no resumo

A frase de fecho passa a trazer as condições do resultado: em simulação, com a
via corretamente classificada, sem ruído de medição. E a abertura não deve
apoiar-se no smartphone sem ressalva, porque o modelo reportado é o final,
treinado a 1 kHz sem ruído, enquanto o recomendado para celular é o genérico.
Custa cerca de 10 palavras dentro do teto de 200: exige rebalanceamento.

---

### 1. Introdução, motivação e objetivos · 1 página

Sem figuras, sem tabelas. Cinco parágrafos curtos e uma lista.

| § | Conteúdo |
|---|---|
| 1 | A suspensão concilia aderência, conforto e controle. Molas e amortecedores degradam gradual e silenciosamente |
| 2 | Consequência: troca por quilometragem substitui componente sadio ou mantém em serviço conjunto comprometido |
| 3 | Oportunidade: acelerômetro de baixo custo, ubíquo em smartphone. O custo de aquisição deixou de ser barreira |
| 4 | Lacuna, em uma frase: o diagnóstico existente pressupõe sensor dedicado, bancada ou excitação conhecida, e em operação real via e velocidade variam e são desconhecidas |
| 5 | Objetivo geral: estimar o grau de degradação da suspensão dianteira esquerda a partir de um único acelerômetro no assento, sem conhecimento prévio da via |

**Objetivos específicos**, quatro itens: converter e conferir o simulador de
20 GL contra a base em MATLAB; gerar a base de simulações; comparar
representações de sinal e modelos de aprendizado; avaliar a generalização fora
das condições de treino.

**Cortes em relação ao texto atual.** Sai a subseção "Organização do trabalho",
que em 20 páginas é desperdício. Sai "segurança ativa" do segundo parágrafo,
apontado pelo Revisor. A abertura precisa ser reescrita: é uma das passagens
citadas como de ritmo uniforme e vocabulário abstrato.

Fontes: `00_DOCUMENTACAO/01_visao_geral_e_objetivos.md`, Seção 1 do artefato.

---

### 2. Revisão bibliográfica · 2 páginas

**Capítulo novo.** Hoje o conteúdo está diluído nas Seções 2.8, 2.9 e 2.10 da
fundamentação. Material em `LATEX_TCC/01 - Revisão Bibliografica/`.

Quatro blocos temáticos, cerca de quatro parágrafos cada, e um parágrafo de
lacuna. Cada trabalho entra por **uma função no argumento**, não por um resumo.

| Bloco | Função no argumento | Referências |
|---|---|---|
| Vibração para monitoramento de condição | Estabelece a tradição em que o trabalho se insere e o que nela já é consolidado | Menegazzo (2021), Klaus Jürgen (2021), Lee (2021), Scarpari (2023) |
| Diagnóstico de suspensão por aprendizado de máquina | Estado da arte direto do problema, e o pressuposto limitante de cada um | Baicoianu (2022), Ott (2025), Colpo (Enebi) |
| Representação do sinal | Por que um descritor cepstral migra da fala para vibração | Abdul (2022), Kasim (2023) |
| Séries temporais e aprendizado informado pela física | Justifica as alternativas que serão comparadas no Capítulo 5 | Silva (2019), Rodrigues (2004), Kalman e redes neurais, Ott (2025) |

**Tabela 1 — comparativo da literatura**, 8 a 10 linhas: trabalho, sinal de
entrada, representação, modelo, saída, pressuposto limitante. É ela que
transforma lista de resumos em revisão crítica e que sustenta a lacuna.

**Parágrafo de lacuna**: nenhum trabalho reúne, ao mesmo tempo, estimativa de
degradação como grandeza contínua, sensor único, via desconhecida e velocidade
não estacionária.

As duas dissertações do grupo e o artigo do Colpo precisam aparecer.

---

### 3. Fundamentação teórica · 5 páginas

Só teoria. Nenhum resultado do trabalho entra aqui. É o capítulo que a banca de
mecânica efetivamente avalia, e onde há folga para crescer.

#### 3.1 Modelo de dinâmica vertical de 20 graus de liberdade · 1,5 pág

- Equação matricial de movimento com massa, amortecimento e rigidez.
- Decomposição dos 20 graus: veículo completo (salto, rolagem, arfagem e quatro
  saltos de roda) acoplado ao modelo biodinâmico do ocupante.
- Parâmetros concentrados: origem e ordem de grandeza. A tabela completa dos
  cerca de 60 parâmetros **não** entra: fica no repositório.
- **Figura 1** — `fig15_modelo_20gl`.
- Deixar explícito que a matriz de amortecimento é montada de **amortecedores
  discretos**, e não é proporcional: os modos são complexos. O Revisor registra
  que o aluno perde o ponto se afirmar amortecimento de Rayleigh.

#### 3.2 Excitação de base pela ISO 8608 · 0,75 pág

- PSD de deslocamento, classes A a D, síntese espectral do perfil.
- Conversão de frequência espacial em temporal pela velocidade: é o que torna a
  velocidade um fator e não um incômodo.

#### 3.3 Integração numérica de Newmark · 0,5 pág

- Formulação e parâmetros adotados.
- **CORREÇÃO OBRIGATÓRIA.** O texto atual calcula o critério, obtém 0,88 ms e na
  frase seguinte escreve que 1 ms "satisfaz a Equação 5". É contradição
  aritmética em parágrafos consecutivos. Enunciar o critério pela **banda de
  análise** — modos até 50 Hz —, que 1 ms atende com folga, citando a
  convergência já medida. Não repetir a redação atual.
- A figura de convergência (`fig21`) **sai**; o resultado fica em uma frase.

#### 3.4 Assinatura espectral da degradação · 1,0 pág

**A seção mais importante do trabalho.** É ela que faz o MFCC ser decisão de
engenharia derivada da física, e não escolha de quem testou atributos.

- Problema de autovalores generalizado, com saúde de 100 % e de 50 %.
- A degradação reduz rigidez e amortecimento **pelo mesmo fator**, por
  construção do modelo. Consequência: a frequência natural do modo de corpo
  desloca com a raiz do fator, de cerca de 1,5 Hz para cerca de 1,06 Hz, e o
  amortecimento modal também.
- Corolário: a resposta em frequência desloca sem que a amplitude total mude.
  Descritores de amplitude não discriminam — correlação de apenas |r| ≈ 0,15 com
  a saúde. Descritores espectrais discriminam.
- **Escrever aqui que rigidez e amortecimento caem juntos, de forma explícita.**
  É o que torna honesta a limitação da Seção 6.3, e é onde a banca vai voltar.
- **Tabela 2** — frequências naturais e descritores por grau de saúde.

#### 3.5 Coeficientes cepstrais em escala mel · 0,75 pág

- Banco de filtros triangulares, reescala da banda de 0,5 a 50 Hz, logaritmo, DCT.
- Quadros de 5 s, 0,2 Hz de resolução: necessária para resolver o deslocamento
  de cerca de 0,44 Hz da ressonância de corpo.
- **CORREÇÃO OBRIGATÓRIA.** Sai *"o logaritmo converte produtos em somas —
  separando a excitação da via da resposta do sistema"*. Com um único sensor essa
  separação não é possível, por falta de referência. Redação correta: o logaritmo
  transforma produtos em somas; a separação entre excitação e resposta exigiria
  uma referência que um único acelerômetro não fornece.
- **Figura 2** — `fig14_pipeline_mfcc`.

#### 3.6 Modelos de aprendizado · 0,5 pág

Um parágrafo curto e formal por modelo, com a formulação essencial e nada mais:
Ridge e regularização L2 diante da colinearidade dos coeficientes cepstrais;
regressão logística multinomial; Random Forest; LSTM; NARX; redes informadas pela
física. `fig18_arquiteturas` **sai**.

---

### 4. Metodologia · 2 páginas

Apertado e telegráfico. O leitor precisa poder replicar; o porquê ficou no
Capítulo 3.

#### 4.1 Conversão do simulador e conferência da implementação · 0,4 pág

- O simulador é conversão de uma base validada em MATLAB.
- **O que foi feito:** conferência de parâmetros, matrizes e índices contra o
  código de origem, com a simetria das matrizes como teste necessário.
- **O que não foi feito:** comparação das séries temporais por execução. Declarar
  como fora do escopo, sem prometer equivalência.
- **As duas divergências deliberadas**, que o Revisor insiste em declarar: passo
  de integração de 1 ms fixo contra o passo variável da base, e massa do segmento
  13 em 32,697 kg contra 62,697 kg. Sem isso, quem rodar o MATLAB encontra
  diferenças e as atribui a erro de conversão.
- **As duas divergências corrigidas** em 10/09: a matriz de rigidez usava
  coeficientes de amortecimento onde deveria usar rigidezes, e a massa do
  segmento 13. Efeito de +15,2 % no RMS do assento; as 14 400 simulações foram
  regeradas.

#### 4.2 Delineamento e campanhas · 0,5 pág

- Fatores: classe de via A a D, velocidade, grau de saúde de 50 a 100 %.
- 14 400 simulações, 120 horas de sinal a 1 kHz.
- **Tabela 3** — campanhas, com nome da campanha em cada linha.

#### 4.3 Extração de atributos · 0,3 pág

Janelamento de 5 s com 50 % de sobreposição; descritores estatísticos de janela
contra MFCC; agregação por registro em média e desvio de cada coeficiente;
dimensão dos vetores de cada estágio, 22 e 26.

#### 4.4 Particionamento com agrupamento por semente de perfil de via · 0,3 pág

**Não cortar, não encolher.** É a defesa contra a acusação de vazamento.
Registrar as sementes de treino, validação e teste, e que velocidades do teste
não aparecem no treino.

#### 4.5 Arquitetura em cascata e configurações de sensoriamento · 0,3 pág

Estágio 1 para a classe da via; Estágio 2 para a saúde, condicionada à classe
**predita**. Só assento contra chassi mais assento. **Figura 3** — `fig16_pipeline`.

#### 4.6 Métricas e protocolo de avaliação · 0,2 pág

Erro absoluto médio em pontos percentuais, acerto exato e dentro de ±1 faixa,
coeficiente de determinação, ρ de Spearman, F1; validação cruzada por semente,
teste de permutação, linhas de base.

---

### 5. Testes numéricos e comparações entre as ML · 6 páginas

Progressão de evidência, não catálogo de experimentos. **Regra do capítulo:
relatar, não interpretar.** Toda frase do tipo "isso ocorre porque" vai para o
Capítulo 6. Essa disciplina é metade da solução para o "fiquei perdido".

| Seção | Pág. | Conteúdo | Apoio visual |
|---|---|---|---|
| 5.1 Evidência espectral no dado simulado | 0,75 | FFT do assento nos seis graus de saúde, mesma via e mesma velocidade. Confirma a previsão de 3.4 | **Figura 4** `fig13_espectro_degradacao` |
| 5.2 Estágio 1: classificação da via | 0,5 | Acurácia e F1 no teste, com a ressalva de que 100,00 % é da partição de referência e 99,91 ± 0,15 % é o valor da validação cruzada | **Tabela 4** matriz de confusão |
| 5.3 Efeito da representação | 0,75 | Mesmos modelos sobre estatísticas de janela e sobre MFCC. Justifica a decisão central | **Tabela 5** |
| 5.4 Comparação sistemática entre os métodos | 2,0 | Ridge, Random Forest em classificação e regressão, logística, PINN, LSTM, NARX. Colunas: F1, erro, ±1 faixa, R², ρ, e diferença treino−teste para sobreajuste. Depois, erro desagregado por velocidade | **Tabela 6** principal · **Figura 5** erro por velocidade |
| 5.5 Modelo final com um único acelerômetro | 1,0 | Predito contra real e histograma de resíduos; 3,19 p.p., R² 0,949, ρ 0,979, 82,52 % exato, 100 % em ±1 faixa; comparação com a referência de dois sensores, 2,26 p.p. | **Figura 6** `fig20_modelo_final_assento` |
| 5.6 Contexto de referência | 0,5 | Linhas de base (sorteio 18,66; média 15,00), rótulos embaralhados 15,08 ± 0,10, IC 95 % da validação cruzada | **Tabela 7** |
| 5.7 Generalização fora da grade | 0,5 | Graus nunca vistos: a regressão produz resposta contínua, a classificação satura nos rótulos. 432 valores distintos contra 6 | **Figura 7** `fig11_resposta_fora_da_grade` |

**Correções de rastreabilidade:** toda tabela nomeia a campanha de origem, e a
legenda da Figura 7 não antecipa a conclusão.

---

### 6. Discussões · 3 páginas

**Capítulo novo, o de maior retorno, e onde entram as limitações que hoje não
estão declaradas em lugar nenhum do texto.**

#### 6.1 Por que a Ridge supera modelos mais expressivos · 0,6 pág

Relação entre dimensão do vetor e número de amostras. O MFCC entrega um problema
quase linear, e a capacidade extra não tem o que explorar. LSTM e NARX falham
porque estatísticas de janela não carregam a informação espectral. O Random
Forest sobreajusta: queda de F1 de 0,382 entre treino e teste, contra 0,003 da
Ridge. Esse contraste é o argumento mais forte do capítulo.

#### 6.2 Regressão contra classificação · 0,4 pág

Por que formular como grandeza contínua muda o comportamento fora da grade, e
por que isso importa em uso real: o sistema mede uma grandeza, não reconhece
rótulos.

#### 6.3 O que o descritor mede, e o que não mede · 0,8 pág

**Seção nova, a mais importante do capítulo.** Conteúdo que hoje só existe no
diário da sabatina de 15/09:

- **O sistema não enxerga amortecedor gasto.** Com só o amortecedor a 50 %, o
  modelo lê 97,2 % de saúde; a 75 %, lê 95,4 %. Quando só o amortecimento cai, o
  RMS do assento **sobe** 16 % e o modelo lê "saudável". O que ele mede é a mola.
  Decorre diretamente de 3.4: o modelo de degradação acopla rigidez e
  amortecimento, e o deslocamento em frequência vem da rigidez.
- **O Estágio 2 lê nível de energia**, a cerca de 16 p.p. por dB no assento.
  Ganho do sensor, pressão do pneu, carga e massa do ocupante deslocam a
  estimativa por um mecanismo que o modelo não distingue de desgaste. A regra
  prevê o viés do pneu, do ocupante leve e da carga dentro de 2 p.p.
- Consequência para a proposta do celular: ganho e fixação do sensor afetam a
  leitura. É o ponto mais exposto do trabalho, e declarar é mais forte do que
  esperar a pergunta.

> **Decisão a tomar.** O Revisor recomendou manter esses números no diário, para
> a arguição oral, porque vêm de verificação exploratória e não de campanha, e o
> escopo estava congelado. Com um capítulo de Discussões, a recomendação aqui é
> **incluí-los no texto rotulados como verificação exploratória**, não como
> resultado de campanha. Uma banca que pergunte e ouça "97 %" vai querer saber
> por que não estava escrito.

#### 6.4 Sensibilidade e limites operacionais · 0,5 pág

Consolida em texto corrido os quatro estudos hoje espalhados: comprimento de
quadro, resolução da grade de degradação, grade de velocidades, e robustez a taxa
de amostragem e a ruído. Incluir o **colapso entre os pontos da grade de
velocidades**, achado desconfortável que é o que dá credibilidade ao resto: 47,16
para 3,81 p.p. ao passar de grade para velocidades contínuas.
**Figura 8** — `fig23_varredura_velocidade`.

#### 6.5 Validação externa · 0,3 pág

Cadeia completa a partir do sinal bruto: 6,53 p.p., contra 2,70 excluindo duas
vias trocadas a 20 km/h. Esse número não deve ser omitido — é a dependência da
cascata em relação ao Estágio 1, e é a resposta pronta para a pergunta sobre por
que a validação externa erra o dobro do teste interno.

#### 6.6 Limitações · 0,4 pág

Lista enxuta. As quatro primeiras **não constam do texto atual**:

| limitação | situação hoje |
|---|---|
| Degradação só do amortecedor não estudada; o efeito medido vem da perda de rigidez | **ausente** |
| Sensibilidade ao nível do sinal: ganho, fixação, pneu e carga viram degradação | **ausente** |
| Modelo linear, sem perda de contato do pneu nem batentes; a classe D vale dentro dessa hipótese | **ausente** |
| Rugosidade intermediária entre as classes ISO não avaliada | **ausente** |
| Todos os dados são de simulação; não há ensaio em veículo | já declarada |
| Um veículo, ocupante único de 91,3 kg, sem curva, frenagem ou aceleração | já declarada |
| Via gaussiana estacionária | já declarada |
| Medição no assento com sensor rígido; celular no bolso não avaliado | parcial |
| Correspondência com a base em MATLAB conferida no código, não por execução | já declarada |

---

### 7. Conclusão · 1 página

- **Síntese**, um parágrafo: o que se estima, com que erro, sob quais condições
  de teste. Com as condições, não sem elas.
- **Contribuições**, três itens: escala mel reescalada para a banda de vibração
  veicular; delineamento com agrupamento por semente e velocidades contínuas;
  formulação por regressão em lugar de classificação.
- **Trabalhos futuros**: ensaio experimental em veículo instrumentado;
  degradação independente de rigidez e amortecimento, que é a falha dominante em
  serviço; medição por celular, com o problema de ganho e fixação; múltiplos
  cantos de suspensão; rugosidade intermediária.
- **Sai** o parágrafo do custo marginal: *"o custo marginal de hardware não é
  apenas baixo, é nulo"* é exatamente a afirmação sem condição que o Revisor
  aponta.

---

### 8. Orçamento gráfico: 8 figuras, 7 tabelas

Consome cerca de 4,5 das 20 páginas. Teto rígido.

| # | Figura | Capítulo |
|---|---|---|
| 1 | Modelo de 20 graus de liberdade | 3.1 |
| 2 | Pipeline do MFCC | 3.5 |
| 3 | Cascata de dois estágios | 4.5 |
| 4 | Espectro por grau de degradação | 5.1 |
| 5 | Erro por velocidade entre métodos | 5.4 |
| 6 | Modelo final, predito contra real | 5.5 |
| 7 | Resposta fora da grade | 5.7 |
| 8 | Varredura de velocidade | 6.4 |

| # | Tabela | Capítulo |
|---|---|---|
| 1 | Comparativo da literatura | 2 |
| 2 | Frequências naturais por grau de saúde | 3.4 |
| 3 | Campanhas de simulação | 4.2 |
| 4 | Estágio 1, matriz de confusão | 5.2 |
| 5 | Efeito da representação | 5.3 |
| 6 | Comparação de métodos | 5.4 |
| 7 | Linhas de base e intervalo de confiança | 5.6 |

**Figuras removidas**, dezesseis: `fig1` a `fig4`, `fig5`, `fig6`, `fig7`,
`fig8`, `fig9`, `fig10`, `fig12`, `fig17`, `fig18`, `fig19`, `fig21`, `fig24`.
A diferença treino−teste que a `fig4` mostrava passa a ser coluna da Tabela 6, e
as matrizes de confusão que a `fig5`, `fig6` e `fig10` mostravam viram tabela ou
saem.

**Sai do corpo:** Apêndice A inteiro, com as dez subseções de tutorial, reduzido
a uma frase apontando o repositório e o pacote `codigo_final/`; nomenclatura
extensa; dicionário de variáveis; seção de modelos excluídos, que vira duas
linhas na Tabela 6; fluxograma de operação embarcada. O Apêndice B condensado em
uma página vale manter: documenta as correções do simulador, e isso joga a favor.

---

### 9. A "cara de IA": sete regras estruturais

O orientador e o Revisor chegaram ao mesmo diagnóstico por caminhos
independentes. Não é implicância de um leitor: é padrão detectável. Tratar como
requisito, não como polimento.

1. **Títulos de seção não argumentam.** Saem "Estabilidade incondicional não
   implica exatidão", "Os modos que a degradação efetivamente desloca", "O que se
   ganha ao acrescentar o acelerômetro do chassi", "Modelos excluídos e a razão da
   exclusão". Título é substantivo.
2. **Dois níveis de profundidade**, no máximo. Nada de 5.8.3 ou 6.2.3. A
   estrutura acima respeita.
3. **Sete tabelas**, não vinte e sete. Uma tabela por micro-resultado é o sinal
   mais forte de geração automática.
4. **Travessão com parcimônia.** Vírgula e ponto no lugar de aposto encadeado.
5. **Sem meta-comentário sobre o próprio texto.** Saem "esta é a tabela mais
   informativa do conjunto", "merece registro" (2.1.1), "Registre-se" (seis
   ocorrências), "merece destaque", "três observações a respeito".
6. **Sem adjetivo categórico não medido.** Saem "determinante" (2.2.1, 2.3,
   6.3.3), "decisiva" (4.4, 5.8.2).
7. **Precisão numérica proporcional.** No texto corrido, arredondar: "cerca de
   3 p.p.". Precisão cheia só nas tabelas. Hoje 3,19 e 99,91 ± 0,15 e 82,52 %
   aparecem em todo lugar com a mesma casa decimal.

Vocabulário a substituir, apontado pelo Revisor: "compra" (quatro ocorrências em
5.7 e 6.1), "integridade" onde deveria ser "saúde", "segurança ativa",
"transposição desta tecnologia", "foco central", "a cadeia completa consome
5 ms".

---

### 10. Bugs de código a resolver antes da entrega

| # | Bug | Onde | Ação |
|---|---|---|---|
| 1 | `Teste_Final.py` carrega `so_assento_mfcc`, a campanha em grade, não `so_assento_mfcc_vcont` | `Python/Teste_Final.py:226` e a cópia em `01_CODIGO/interop/` | apontar para o definitivo. Pesa mais agora que existe pacote para a banca |
| 2 | `main.tex` intitulado "Processo de Dados e BI" | `LATEX_TCC/main.tex:117` | template de outro documento. Vai ser refeito no formato do TCC, mas não pode ir para a banca assim |
| 3 | `Teste_Final.py` interrompe diante de graus fora da grade, por rótulos fixos na matriz de confusão | `Teste_Final.py:349` | discretizar antes, ou pular a matriz |
| 4 | Cópia em `01_CODIGO/interop/` não roda no lugar | caminhos das linhas 59 a 67 | corrigir ou declarar como arquivo |
| 5 | Exemplos de `05_INTERCAMBIO/exemplos/` são de 03/09, anteriores à correção do simulador: dão 24,79 p.p. | referenciados pelo Apêndice A e pelo `TUTORIAL.md` | regerar ou retirar a referência. Com o Apêndice A cortado, a referência sai junto |

---

### 11. Pendências a confirmar com o orientador

1. **Qual template.** O que está no repositório é `TCC_CIC_UFRGS__Template`, da
   Ciência da Computação. Margens e espaçamento mudam a contagem em várias
   páginas, e sem isso "20 páginas" é alvo móvel.
2. **Se os pré-textuais contam** dentro das 20.
3. **As considerações pontuais dele**, que ele afirma ter marcado no material e
   que não estão no repositório. Onde divergirem desta estrutura, prevalece a dele.

**Prazo:** retorno em 8 de outubro. Capítulos a escrever do zero: o 2 e a Seção
6.3. O Capítulo 6 é recomposição de material existente. O resto é corte,
remontagem e as três correções técnicas de 3.3, 3.5 e do resumo.

---

<!-- entrada original: TCC_Final/04_DIARIO/escrita-tcc/2026-10-01_apontamentos_do_orientador_e_reescrita.md -->

## 01/10/2026 — Apontamentos do orientador sobre o artefato e plano de reescrita

Registro dos comentários recebidos do orientador sobre o artefato de 85 páginas,
convertidos em ações. Complementa `2026-09-28_estrutura_final_20_paginas.md`,
que já trazia o orçamento de páginas e os achados da pasta `Revisor/`.

---

### 1. Achado que muda o alvo: o limite oficial é 15 páginas, não 20

O modelo do departamento, `TCC-Mecanica-RELATORIO-2026-1(1).docx`, estabelece:

> "O limite máximo de 15 páginas deve ser respeitado para o texto (vermelho),
> compreendido da INTRODUÇÃO à CONCLUSÃO, seguidos de no máximo mais 5 páginas
> para o pós-texto (verde)."

O orçamento por capítulo enviado pelo orientador soma **20 páginas de corpo**
(1 + 2 + 5 + 2 + 6 + 3 + 1), o que excede o limite oficial em cinco páginas. As
duas leituras possíveis:

1. "20 páginas" significa o documento pelo padrão da norma, 15 de corpo mais 5 de
   pós-texto, e o orçamento por capítulo foi escrito sem conferir a soma;
2. o orientador autoriza 20 páginas de corpo, acima da norma.

**Pendente de confirmação.** A primeira versão foi escrita na proporção do
orçamento dele. Se valer o limite de 15, a redução é proporcional, por fator
0,75: introdução 0,75 · revisão 1,5 · fundamentação 3,75 · metodologia 1,5 ·
resultados 4,5 · discussões 2,25 · conclusão 0,75.

#### Formato oficial, extraído do modelo

Times New Roman 12 · espaçamento 1,0 linha · tabulação de 1 cm · texto
justificado · A4 · margens superior e esquerda de 3 cm, demais de 2 cm · títulos
de capítulo separados do texto por um espaço simples · redação sempre impessoal.

---

### 2. Linguagem e alcance das afirmações

| # | Apontamento | Ação |
|---|---|---|
| 1 | Linguagem causal ou operacional mais forte do que o estudo demonstra. O trabalho trata de degradação simulada, não de antecipação de falhas reais | Adotar a formulação sugerida: "contribuindo para estratégias de manutenção preditiva e para a identificação de degradações antes de níveis críticos" |
| 2 | "Sem instalar sensores no veículo" é incorreto: o telefone contém o acelerômetro usado na medição | Adotar: "dispensa a instalação de sensores dedicados no chassi ou na suspensão, utilizando apenas o acelerômetro de um telefone posicionado no assento e a informação de velocidade" |
| 3 | A conclusão deve responder à questão de pesquisa e qualificar o alcance | Usar "nos cenários numéricos avaliados". Não afirmar viabilidade em campo sem validação experimental com veículo real, ocupantes diversos, sensores reais e perfis medidos |
| 4 | Acurácia de 100 % descrita como "perfeita" | Adotar: "não foram observados erros no conjunto de teste (acurácia de 100,00 %)". A formulação não extrapola para casos não testados |
| 5 | "Todas as predições dentro de uma faixa" confunde regressão com classificação | Adotar: "nenhuma estimativa, após discretização, ficou a mais de uma faixa da classe correspondente" |

---

### 3. Estrutura

| # | Apontamento | Ação |
|---|---|---|
| 6 | Seis objetivos específicos são muitos para 20 páginas | Consolidar em quatro: implementar e verificar o modelo; gerar o banco de dados e extrair atributos; treinar e comparar os modelos; avaliar a capacidade de estimar a degradação |
| 7 | "Organização do trabalho" ocupa espaço | Suprimir |
| 8 | Falta seção claramente identificada como revisão bibliográfica, separada da fundamentação teórica | Capítulo 2 próprio, com no máximo três páginas |
| 9 | Seção 2.10, delineamento experimental, é conteúdo metodológico | Mover para a Metodologia, condensado nos princípios aplicados: agrupamento por semente, separação treino e teste, linha de base, permutação e validação cruzada |
| 10 | "Caso de Estudo" se sobrepõe à Metodologia | Fundir. Fluxo único: modelo, geração das vias, degradações e velocidades, atributos, treino e teste, métricas |
| 11 | Resultados ocupam cerca de 28 páginas | Selecionar seis blocos: justificativa do domínio espectral, Estágio 1, Estágio 2, sensor único contra dois sensores, um ou dois estudos de robustez, validação final. Depuração, versões anteriores e modelos excluídos vão ao apêndice |
| 12 | Notas sobre versões anteriores no corpo | Retirar. O texto final apresenta apenas a versão validada |
| 13 | Seção 5.9, modelos excluídos | Reduzir a uma tabela curta de modelos avaliados com a justificativa da escolha |
| 14 | Conclusão ocupa cerca de 9 páginas | Reduzir a uma ou duas: objetivo, quatro a seis resultados quantitativos, resposta sobre viabilidade no âmbito simulado, limitações principais, três a cinco trabalhos futuros |
| 15 | Seção 6.2, sistema do treinamento à operação, está na conclusão | Mover para Metodologia ou apêndice. Na conclusão, resumir a arquitetura em três ou quatro frases |
| 16 | Numeração duplicada: duas subseções 6.2.3 | Resolvido pela reorganização |
| 17 | Implementação em campo apresentada como validada | Apresentar como trabalho futuro ou protocolo proposto |
| 18 | Subsubseções por contribuição | Condensar em um parágrafo único |
| 19 | Limitações extensas | Selecionar de quatro a seis: dados exclusivamente simulados, hipótese de degradação conjunta de rigidez e amortecimento, ocupante único, ausência de validação experimental, faixa de degradação e velocidade, sensibilidade a ruído e taxa de amostragem |

---

### 4. Fundamentação teórica

| # | Apontamento | Ação |
|---|---|---|
| 20 | Figura 2, dos graus de liberdade, precisa ser refeita, e a explicação deve estar nos parágrafos | Refazer a figura. Descrever os vinte graus no texto corrido, não só na legenda |
| 21 | Seção 2.2, Newmark, detalhada demais | Manter a equação de movimento, os parâmetros de Newmark, o passo de integração e justificativa breve. A convergência em um parágrafo e uma figura, ou no apêndice |
| 22 | Modelo de degradação: reduzir rigidez e amortecimento na mesma proporção é hipótese de modelagem, não representação geral. Defeitos reais, como vazamento, perda de gás, mola danificada, folga e bucha, afetam parâmetros distintos | Declarar o defeito idealizado explicitamente e tratar a generalização como limitação. **É o apontamento mais importante desta leitura**, e converge com o achado da sabatina: com só o amortecedor a 50 %, o sistema lê 97,2 % de saúde |
| 23 | A compensação entre rigidez e amortecimento apresentada como resultado geral | Qualificar como previsão para a hipótese adotada |
| 24 | Seção 2.5, MFCC, extensa | Conservar motivação, fluxo de cálculo e a adaptação de 0,5 a 50 Hz. Normalização do periodograma, dependência de hardware e derivação vão ao apêndice |
| 25 | Seção 2.8, aprendizado informado pela física, com espaço equivalente ao método final | Resumir em poucas linhas, já que foi testado e não escolhido |

---

### 5. Redação, item por item

| # | Apontamento | Ação |
|---|---|---|
| 26 | **Travessões em todo o texto, indicativo de uso de IA** | Eliminar todos. Vírgula, ponto, dois pontos ou parênteses no lugar |
| 27 | "através de" em sentido instrumental | "por meio de" ou "com". Caso citado: "é modelado por meio de uma abordagem de massas concentradas" |
| 28 | Maiúscula depois de equação | Minúscula: "onde [M], [C] e [K] são". Verificar em todas as equações |
| 29 | "onde N é a frequência espacial" | Minúscula, pois dá continuidade sintática à equação |
| 30 | Pronome "ela" ambíguo | "Essa verificação não foi apenas uma formalidade: durante esse processo identificou-se..." |
| 31 | Frase nominal isolada | Integrar ao parágrafo: "Cabe ressalvar o alcance desta verificação: ..." |
| 32 | "14 400 simulações independentes" | Incorreto em sentido estatístico: os seis níveis de degradação de um mesmo par de classe e velocidade compartilham a realização de via, constituindo experimento pareado. Retirar "independentes" e descrever o pareamento |
| 33 | "acima de 50 Hz não há dinâmica relevante" | Afirmação absoluta. Usar "acima de 50 Hz a dinâmica de interesse deste estudo é considerada desprezível" |
| 34 | Matriz de confusão em problema de regressão | Deixar explícito que erro absoluto médio, R² e ρ são as métricas principais, e que matriz de confusão e F1 após discretização são complementares, para interpretação por faixas |
| 35 | Figura 16, matriz de confusão | Boa figura. Explicar em duas ou três frases como ler linhas, colunas, diagonal e erros adjacentes, sem repetir a tabela de métricas no corpo |

---

### 6. O que fica preservado conforme pedido

O **resumo** e a **abertura da introdução** foram escritos manualmente pelo autor
e entram no documento sem alteração. Duas observações a levar ao orientador:

1. O resumo atual encerra em "a cascata supera Random Forest, LSTM, NARX e redes
   informadas pela física", sem a **conclusão qualitativa** que a norma do resumo
   exige. Falta uma frase final, e ela precisa trazer a condição: nos cenários
   numéricos avaliados.
2. A abertura da introdução tem erros de digitação a conferir: "contates
   evoluções", "automatização dos meios automotivos buscam por mais sistemas de
   transporte mais inteligentes", e "(full car)integrado" sem espaço.

---

### 7. Estado da primeira versão

Gerada em `TCC_Final/LATEX_TCC/TCC_Gabriel_Mozel_20paginas.docx`, no formato oficial
do departamento, na proporção do orçamento do orientador.

#### Conformidade de formato

Página A4, margens superior e esquerda de 3 cm e demais de 2 cm, Times New Roman
12, espaçamento simples, recuo de primeira linha de 1 cm, texto justificado,
redação impessoal.

#### Estrutura entregue

| Capítulo | Palavras | Figuras | Tabelas | Alvo do orientador |
|---|---|---|---|---|
| 1 Introdução | 658 | 0 | 0 | 1 pág. |
| 2 Revisão bibliográfica | 751 | 0 | 1 | 2 pág. |
| 3 Fundamentação teórica | 2 118 | 2 | 2 | 5 pág. |
| 4 Metodologia | 1 062 | 1 | 1 | 2 pág. |
| 5 Testes numéricos e comparação | 2 069 | 4 | 5 | 6 pág. |
| 6 Discussões | 1 793 | 0 | 0 | 3 pág. |
| 7 Conclusão | 630 | 0 | 0 | 1 pág. |
| **Corpo** | **9 081** | **8** | **9** | **20 pág.** |

Estimativa de 19 a 20 páginas de corpo. A paginação exata precisa ser conferida
no Word, pois o ambiente de geração não dispõe de renderizador.

#### Verificações automatizadas aprovadas

- **Zero travessões** em todo o documento, incluindo células de tabela.
- Ausentes: "através de", "merece registro", "Registre-se", "determinante",
  "decisiva", "perfeita", "simulações independentes", "custo marginal",
  "segurança ativa".
- Presentes as treze formulações exigidas pelo orientador, entre elas "dispensa a
  instalação de sensores dedicados", "nos cenários numéricos avaliados", "não
  foram observados erros", "a mais de uma faixa da classe correspondente", "antes
  de níveis críticos", "por meio de", "onde [M], [C] e [K] são", "é uma hipótese
  de modelagem", "pareado dentro de cada grupo".
- Numeração sequencial e sem órfãs: 8 figuras, 9 tabelas, 8 equações; todas as
  chamadas no texto têm destino.
- **25 valores numéricos conferidos** contra os artefatos de treinamento, entre
  eles 3,19 · 0,949 · 0,979 · 82,52 · 2,26 · 0,973 · 0,985 · 92,94 · 99,91 ·
  3,29 · 18,66 · 15,08 · 6,53 · 2,70 · 3,00 · 47,16 · 3,81 · 97,2 · 2,57.

#### Decisões de conteúdo tomadas na redação

- Os estudos de robustez foram alocados no **Capítulo 5**, como Seção 5.8, por
  serem testes numéricos; o Capítulo 6 discute a implicação do delineamento sem
  repetir os números.
- O **Caso de Estudo** foi fundido à Metodologia, e o delineamento experimental
  saiu da Fundamentação para a Seção 4.4.
- A Seção 6.3 traz a verificação exploratória de mola e amortecedor separados,
  rotulada como verificação de mecanismo e não como campanha, com os valores de
  97,2 % e 95,4 % de saúde lida para amortecedor a 50 % e a 75 %.
- A Seção 6.6 compara com a literatura e declara explicitamente que o resultado
  **não estabelece superioridade** sobre os métodos existentes, por ser obtido em
  simulação e sob hipótese de degradação mais favorável.
- O limite de 15 páginas do modelo oficial, discutido na Seção 1 desta entrada,
  **não foi aplicado**: o documento segue o orçamento de 20 páginas do orientador.

#### Trechos preservados conforme pedido

O resumo entra com 193 palavras, igual ao texto escrito manualmente, com acréscimo
apenas do ponto final. A abertura da introdução é preservada, com dois ajustes
mínimos: o espaço ausente em "(full car)integrado" e a conclusão da frase que
terminava em "Este", interrompida no texto enviado.

#### Pendências que dependem de terceiros

- confirmar se o limite é de 15 ou de 20 páginas de corpo;
- refazer a figura dos graus de liberdade (apontamento 20); no documento atual os
  vinte graus são descritos nos parágrafos da Seção 3.1, e a figura esquemática do
  conjunto entra como Figura 1;
- preencher coordenador, orientador, comissão de avaliação e área de concentração
  na capa e na folha de dados;
- atualizar o sumário no Word, que entra como campo automático;
- conferir os erros de digitação da abertura da introdução: "contates evoluções" e
  "automatização dos meios automotivos buscam por mais sistemas de transporte mais
  inteligentes";
- acrescentar ao resumo a conclusão qualitativa que a norma exige, com a condição
  "nos cenários numéricos avaliados";
- decidir o destino de `main.tex`, que segue intitulado "Processo de Dados e BI".

---

<!-- entrada original: TCC_Final/04_DIARIO/escrita-tcc/2026-10-01_versao_latex_template_oficial.md -->

## 01/10/2026 (2) — Versão em LaTeX sobre o template oficial da disciplina

Complementa `2026-10-01_apontamentos_do_orientador_e_reescrita.md`. A versão em
DOCX foi substituída por uma em LaTeX, sobre o template mais recente recebido,
`Template_Monografia_TCC____Eng__MEC_UFRGS`.

---

### 1. O template e o que ele exige

Classe `config/configuracoes.cls`, versão 2026/05/21, da disciplina ENG03131.
Baseada em `article`, 12 pt, A4, `oneside`, `fleqn`.

| Item | Valor imposto pela classe |
|---|---|
| Fonte | Times New Roman via `fontspec`, logo **exige XeLaTeX** |
| Margens | superior e esquerda 3 cm, inferior e direita 2 cm |
| Espaçamento | simples, `\parskip` zero, `\parindent` 1 cm |
| Capítulo | `\section`, negrito, caixa alta, numerado |
| Subseção | `\subsection`, sem negrito, caixa alta |
| Legendas | `labelsep=endash`, tabela acima, figura abaixo, `\source{}` para a fonte |
| Citações | `abntex2cite` com opção `alf`, estilo `abntex2-alf` |
| Floats | `\fps@figure` e `\fps@table` fixados em `!h` |
| Compilação | `_latexmkrc` com `$pdf_mode = 5`, saída em `build/`, BibTeX, `makeglossaries` |

**Dependência que impede compilar fora de ambiente atualizado:** a classe passa a
opção `nolocale` ao `datatool-base`, disponível apenas a partir do datatool 3.x,
de 2024.

---

### 2. Estrutura entregue

`main.tex` passou de cinco para sete capítulos, conforme o orçamento do
orientador. Os arquivos de `config/` **não foram alterados**.

| Arquivo | Capítulo | Páginas medidas | Alvo |
|---|---|---|---|
| `2-capitulos/01-introducao.tex` | Introdução | 1 | 1 |
| `2-capitulos/02-revisao-bibliografica.tex` | Revisão bibliográfica | 2 | 2 |
| `2-capitulos/03-fundamentacao.tex` | Fundamentação teórica | 5 | 5 |
| `2-capitulos/04-metodologia.tex` | Metodologia | 2 | 2 |
| `2-capitulos/05-resultados.tex` | Testes numéricos e comparação | 6 | 6 |
| `2-capitulos/06-discussoes.tex` | Discussões | 3 | 3 |
| `2-capitulos/07-conclusao.tex` | Conclusão | 1 mais 7 linhas | 1 |

Corpo em **20 páginas cheias mais sete linhas**. Sete figuras, nove tabelas, oito
equações numeradas, 28 referências citadas.

---

### 3. Como a paginação foi medida

Não há TeX Live neste ambiente, e a instalação exige privilégio administrativo.
A medição foi feita por um caminho indireto, documentado aqui porque afeta a
confiança no número:

1. Binário estático do **Tectonic 0.17.0**, motor baseado em XeTeX, sem root.
2. O bundle do Tectonic traz `datatool-base` de 2019, que recusa a opção
   `nolocale`, e por isso **a classe do template não compila nele**.
3. Montou-se então um *harness* no diretório de trabalho temporário, que reproduz
   a geometria, a fonte, o espaçamento, o recuo, a configuração de legendas e a
   política de floats da classe, carregando apenas pacotes presentes no bundle, e
   que inclui os sete capítulos reais.
4. Times New Roman não está instalada. Usou-se Liberation Serif com o nome interno
   reescrito para Times New Roman, por serem metricamente compatíveis, de modo que
   as quebras de linha e de página ficam praticamente iguais.

**Ressalva que importa:** no harness, `\cite` e `\citeonline` são substituídos por
marcadores curtos. As citações reais no padrão ABNT são mais longas, por exemplo
"(BĂICOIANU; STĂNOIU; VELEA, 2022)", de modo que o documento compilado no Overleaf
deve ficar **ligeiramente maior**, provavelmente 21 páginas. Um corte final de
cerca de dez linhas resolve, se o limite de 20 for rígido.

---

### 4. Conflito de limites, ainda sem resposta

| Fonte | Limite do corpo |
|---|---|
| Orçamento por capítulo no e-mail do orientador | 20 páginas (1+2+5+2+6+3+1) |
| Modelo em DOCX do departamento | 15 páginas, mais 5 de pós-texto |

A versão em LaTeX segue o orçamento do orientador. Se valer o limite de 15, a
redução é proporcional por fator 0,75.

---

### 5. Verificações aprovadas

- Referências cruzadas: 34 rótulos, nenhuma chamada sem destino, nenhum rótulo sem
  chamada.
- Citações: 28 chaves citadas, todas com entrada no `.bib`, nenhuma entrada órfã.
- Figuras: todas as sete presentes em `0-figuras/`.
- Redação: **zero travessões**; ausentes "através de", "determinante", "decisiva",
  "perfeita", "Registre-se", "merece registro", "custo marginal".
- 28 valores numéricos conferidos contra os artefatos de treinamento.
- Compilação do harness sem erros; restam avisos de `hbox` na tabela da literatura,
  que tem colunas estreitas.

---

### 6. Decisões de corte tomadas para caber no orçamento

A primeira compilação deu 22 páginas. Os cortes, em ordem de aplicação:

1. **Figura de comparação de modelos removida.** Duplicava a tabela de comparação,
   que traz seis colunas de métricas que a figura não mostra. O próprio orientador
   pediu para não repetir a tabela de métricas quando a figura já sintetiza.
2. **Parágrafo da inspeção cepstral retirado da Seção 5.1**, por ser
   interpretativo; o mecanismo é discutido na Seção 6.1.
3. **Conclusão condensada** de dois parágrafos de resultados para um, sem repetir
   linha por linha a tabela do sistema final.
4. **Seção 6.6 reduzida a um parágrafo**, e retirado o trecho sobre posicionamento
   do sensor, já coberto na Seção 6.1.
5. **Figuras reduzidas** em 12 %, e mais duas reduzidas adicionalmente, para que os
   floats empacotem com o texto em lugar de deixar meia página vazia.
6. **Limitações reescritas** com a mesma substância e redação mais enxuta.

---

### 7. Pendências

- confirmar se o limite do corpo é 15 ou 20 páginas;
- compilar no Overleaf com XeLaTeX e conferir a paginação real;
- preencher orientador, comissão de avaliação e data de aprovação em `dados.tex`;
- escrever os agradecimentos, hoje em arquivo vazio;
- refazer a figura dos graus de liberdade;
- decidir se a nomenclatura deve ser impressa; a chamada
  `\simboloseabreviacoes` está comentada na classe, e a classe não foi alterada.

O template íntegro foi preservado em
`Template_Monografia_TCC____Eng__MEC_UFRGS_ORIGINAL.tar.gz`, na raiz do
repositório, porque a pasta não estava sob controle de versão.

---

<!-- entrada original: TCC_Final/04_DIARIO/escrita-tcc/2026-10-02_ciclo_de_verificacao_dos_dados.md -->

## 02/10/2026 — Ciclo de verificação: o texto de 20 páginas contra os dados

Pedido: melhorar o texto a partir do relatório anterior do revisor, rodar o revisor
com o prompt atualizado, verificar se cada mudança é necessária e repetir o ciclo,
respeitando o limite de 20 páginas e o prazo de dois meses, sem afirmação que os
dados não sustentem.

O relatório completo está em
`Revisor/Relatório de revisão do TCC_2026-10-02_ciclo_de_correcao.md`.

---

### 1. Resultado em números

- **29 passagens** do texto estavam em desacordo com os dados, o código ou os PDFs
  citados. Todas corrigidas. A maioria havia sido introduzida na redação assistida
  das versões anteriores.
- **7 capítulos com 1, 2, 5, 2, 6, 3 e 1 páginas**, exatamente o orçamento do
  orientador, total 20, com 5,2 linhas de folga.
- **2 simulações leves**, ambas salvas no repositório.

### 2. Os erros de maior consequência

1. **Tabela 2 fabricada por escala.** Os valores 1,50 → 1,06 Hz vinham da raiz de
   um oscilador isolado, apresentados como solução do problema de autovalores. A
   análise modal real, que a própria versão longa já continha, dá 1,60 → 1,36 Hz
   no modo 2 e 9,30 → 8,54 Hz no salto da roda.
2. **Tabela de comparação de modelos com números de antes da correção do
   simulador.** A Ridge tem F1 0,949 e erro 0,51 p.p., não 0,904 e 0,96.
3. **Paráfrases bibliográficas sem base.** Băicoianu (2022) não diagnostica estado:
   constrói modelo substituto. Ott (2025) classifica por velocidade de roda e
   valida em veículo real. Folz e Menegazzo usam MFCC, o que o texto omitia.
4. **Passo de integração justificado por critério que ele não atende.** O modo mais
   alto, a 237 Hz, recebe 4,2 pontos por período. Substituído por medição direta.
5. **Referência de dois sensores apresentada como usando a classe predita.** Usa a
   classe verdadeira; a comparação continua válida porque o Estágio 1 não erra no
   teste.

### 3. Arquivos novos de dados e código

| Arquivo | Conteúdo | Sustenta |
|---|---|---|
| `01_CODIGO/analise/Analise_Modal.py` | autovalores, rastreio por MAC, ζ por modo complexo, efeito da massa do ocupante | Tabela 2, Seções 3.3 e 3.4 |
| `03_RESULTADOS/metricas/analise_modal.csv` | saída do anterior | idem |
| `01_CODIGO/analise/Sensibilidade_Passo.py` | saúde estimada com passo de 1 e de 0,1 ms, dez casos | Seção 3.3 |
| `03_RESULTADOS/metricas/sensibilidade_passo.csv` | saída do anterior: máximo 0,54 p.p., média 0,25 | idem |

A razão de amortecimento do modo 4 sai como não definida (`NaN`) em
`analise_modal.csv`: o modo é fortemente complexo (MAC 0,69 a 0,75) e a
associação por frequência mais próxima dava valores enganosos.

### 4. Ferramentas de verificação criadas

- **Harness com citações reais.** O harness de paginação passou a renderizar cada
  `\cite` e `\citeonline` no comprimento ABNT lido do `.bib`. Antes usava
  marcadores curtos e subestimava o corpo em cerca de 8 linhas.
- **Medida de folga real.** A folga é medida pela posição da última linha de texto
  na página, excluindo o número de página, e não pela contagem de linhas.

### 5. Decisões de não fazer

Amortecedor não linear, outro veículo, curvas, agregação por mediana e refazer o
estudo de comprimento de quadro foram avaliados e descartados: cada um exige novo
modelo ou novo treinamento, incompatível com o prazo, e o texto foi ajustado para
declarar a limitação em vez de depender do resultado.

### 6. Pendências do autor

O resumo, escrito à mão, diverge do corpo em quatro pontos listados no relatório do
revisor, Seção 5: amplitude "sem alterar", smartphone sem acoplamento rígido,
99,9 % aplicado ao conjunto de teste, e a forma "todas as predições dentro de uma
faixa". Falta também a conclusão qualitativa exigida pela norma. O abstract
acompanha o resumo.

---

<!-- entrada original: TCC_Final/04_DIARIO/escrita-tcc/2026-10-02_ajuste_15_paginas_e_revisao.md -->

## 02/10/2026 — Ajuste às 15 páginas e revisão do texto contra os dados

Pedido: ajustar o texto ao limite oficial (15 páginas da Introdução à Conclusão,
até 5 de pós-texto) com a distribuição 1, 1, 4, 1, 5, 2 e 1 páginas, e revisar o
que foi escrito, sem afirmação que os dados não sustentem.

---

### 1. Resultado em números

Medido no PDF real, compilado com XeLaTeX (TeX Live 2026) e Times New Roman, a
mesma cadeia do Overleaf:

| capítulo | páginas | alvo |
|---|---|---|
| Introdução | 0,87 | 1 |
| Revisão bibliográfica | 0,96 | 1 |
| Fundamentação teórica | 4,11 | 4 |
| Metodologia | 1,10 | 1 |
| Testes numéricos | 4,96 | 5 |
| Discussões | 2,06 | 2 |
| Conclusão | 0,74 | 1 |
| **corpo** | **14,82** | **15** |

- Folga: 8,6 linhas ao pé da página 15.
- Pós-texto: 3 páginas (referências e apêndices A e B).
- Nenhuma linha estourando a margem (overfull) e nenhuma referência indefinida.
- Toda figura e tabela fica no capítulo que a cita, na ordem de citação.

### 2. Correções de conteúdo

Cada uma foi conferida no arquivo indicado.

1. **Varredura de velocidade (5.8).** O texto dizia "3,69 com níveis de saúde
   também inéditos". Na verdade, 3,69 é a média nas nove velocidades fora da grade,
   e a saúde da varredura é 70 e 90 %, níveis de treino. A varredura tem quatro
   registros por ponto, nas vias B e C. O texto agora dá 3,24 p.p. sobre a grade e
   76,44 entre os pontos para o modelo de grade, e 3,69 e 3,81 para o contínuo.
   Fontes: `varredura_velocidade.csv` e `Python/herbert/figuras_fundamentacao.py`.
2. **Robustez à aquisição (5.8).** O texto dizia que a verificação "sustenta a
   variante genérica", mas omitia o principal: com ruído branco de 100 e 300 µg/√Hz,
   o erro do sistema final sobe de 1,64 para 8,7 e 14,6 p.p. A variante genérica
   fica em 2,4 e 2,9. Agora isso está no texto, nas limitações e na conclusão.
   Fonte: `robustez_aquisicao.csv`.
3. **Buraco na via (6.6).** O "−7 p.p." era uma média que escondia o caso
   relevante: em 2 de 18 registros (via B, saúde 100 %), o Estágio 1 trocou a
   classe e o erro foi de 89 e 101 p.p. Nos demais, o deslocamento foi de +1 a
   +6 p.p. Fonte: `sabatina_confundidores.csv`.
4. **Figura do sistema final (Figura 5).** A legenda e o texto falavam em "saúde
   estimada contra verdadeira e histograma dos resíduos, sem saturação nas
   extremidades", mas a imagem são duas matrizes de confusão. A figura passou a
   ter só a matriz do Estágio 2, porque a do Estágio 1 já é a Tabela 3. O texto
   agora descreve o que a matriz mostra: 47 dos 144 registros de 100 % caem na
   faixa de 90 %, e a estimativa média nesse nível é 96,8 %. Fonte nova:
   `vies_por_nivel_vcont.csv`, gerado por `01_CODIGO/analise/Vies_por_Nivel.py`,
   que confere o erro médio contra o JSON do modelo.
5. **Figura da cascata (Figura 4).** A imagem antiga mostrava a referência com LSTM
   no Estágio 1, erros de 2,58 e 4,06 p.p. (anteriores à correção do simulador) e
   o título "a classe da via é predita, nunca informada", sendo que a referência da
   Tabela 7 usa a classe informada. A figura foi redesenhada com a cascata vigente.
6. **Figura fora da grade (Figura 6).** Os eixos diziam "Degradação" para valores de
   saúde. A legenda agora diz que são modelos de dois acelerômetros e de grade
   fixa, e o texto diz que a comparação usa a versão original do teste.
7. **Campanhas (4.2).** As 14 400 simulações já incluem as 432 fora da grade; o
   texto dizia "acrescenta". A campanha C do banco é a de seis velocidades fixas.
   A C e o teste fora da grade foram refeitos com velocidades contínuas, versões
   que sustentam o sistema final. Fonte: `08_catalogo_de_dados.md`.
8. **Tabela 5.** O sobreajuste da Ridge é −0,018, e não −0,017
   (`comparacao_modelos.csv`). Em 5.4, a frase "a mesma ordenação" foi trocada por
   "a ordenação por acerto exato": no erro discretizado, os dois Random Forest
   trocam de posição na configuração de sensor único.
9. **Modelo (3.1).** "Cabeça, tronco e membros" passou a "doze massas da pelve à
   cabeça", como em `02_fundamentacao_modelo_fisico.md`.
10. **MFCC (3.5).** "50 Hz corresponde ao limite superior da banda de áudio" passou
    a "eixo multiplicado por 160, 50 Hz ↔ 8 kHz", como está em `mfcc.py`. "Deriva"
    passou a "deriva e desvio de zero do sensor".
11. **Introdução.**
    - "Qualquer telefone mede a algumas centenas de hertz" passou a "da ordem de
      100 Hz ou mais".
    - A velocidade não é desconhecida, porque é entrada do modelo; só a classe de
      via é.
12. **Afirmações sem teste.**
    - "A restrição decorre da hipótese e não do método" (6.2) virou a constatação
      de que um modelo treinado só com amortecimento degradado não foi avaliado.
    - "Por três fatores" passou a "três fatores contribuem".
    - "Nada acrescenta" passou a "pouco acrescenta".
    - "Mais de uma ordem de grandeza" passou a "mais de vinte vezes"
      (76,44 / 3,24).
13. **Conclusão.**
    - "Pressão dos pneus" passou a "rigidez dos pneus", que é o que foi testado.
    - O telefone aparece como exemplo de acelerômetro rigidamente acoplado.
    - A contribuição da escala mel foi escrita sem relação causal forte.
    - O ruído do sensor foi incluído entre as dependências.

### 3. Figuras

`Python/Figuras_LaTeX.py` regera as sete figuras do LaTeX a partir dos dados
gravados, sem simular de novo, e grava direto em `0-figuras/` do template:

- sem título dentro da imagem, porque o título é a legenda;
- vírgula decimal e sinal de menos tipográfico;
- sem travessões;
- "saúde" onde o valor é saúde;
- notação `s/100` no esquema do modelo.

A cascata, a matriz e a varredura foram desenhadas com fonte de cerca de 6 a 7 pt
na largura impressa. O script confere que as médias da Figura 6 batem com
`teste_fora_da_grade.csv`: a diferença foi de 3·10⁻¹⁴.

### 4. O que fica para o autor

1. **Resumo**, escrito à mão (abstract igual):
   - "desloca a resposta em frequência **sem alterar sua amplitude**": o valor
     eficaz cai 7,5 % (Figura 3).
   - "a via é identificada com **99,9 %**" nas 864 simulações: no teste foram
     100 %; 99,9 % é da validação cruzada.
   - "**todas** as predições dentro de uma faixa de 10 p.p.": o maior erro é
     10,22 p.p., e 99,88 % ficam até 10. A afirmação correta é "nenhuma a mais de
     uma faixa após discretização".
   - Falta a conclusão qualitativa: âmbito simulado e sensor rigidamente acoplado.
   - "**qualquer** smartphone" contrasta com a sensibilidade ao ruído MEMS.
2. Corrigir "contates evoluções" na abertura da Introdução.
3. Preencher `dados.tex` (orientador, banca, data) e os agradecimentos.
4. Redesenhar a figura dos graus de liberdade: a notação foi corrigida, o desenho
   não.
5. Nas referências, os títulos oficiais das ISO 2631-1 e 8608 têm travessões.
   Mantidos por serem o título oficial.
6. As figuras do relatório (espectro, MFCC, modelo, fora da grade) ficam com fonte
   de 4 a 5 pt na largura usada. Para ampliar, seria preciso redesenhá-las mais
   estreitas.
