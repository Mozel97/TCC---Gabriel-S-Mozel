# 28/09/2026 (2) — Estrutura FINAL das 20 páginas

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

## 0. Pré-textuais, fora das 20 páginas

Confirmar com o orientador se contam. Assumindo que não:

| item | observação |
|---|---|
| Capa, folha de aprovação | pelo template do departamento |
| Resumo | 200 palavras, **precisa ser refeito**: a versão atual afirma viabilidade sem condição, que é a passagem mais fraca apontada pelo Revisor |
| Abstract | espelho do resumo |
| Sumário, listas | automáticos |
| Nomenclatura | **cortar**. Definir os 6 a 8 símbolos no texto, na primeira ocorrência |

### Correção obrigatória no resumo

A frase de fecho passa a trazer as condições do resultado: em simulação, com a
via corretamente classificada, sem ruído de medição. E a abertura não deve
apoiar-se no smartphone sem ressalva, porque o modelo reportado é o final,
treinado a 1 kHz sem ruído, enquanto o recomendado para celular é o genérico.
Custa cerca de 10 palavras dentro do teto de 200: exige rebalanceamento.

---

## 1. Introdução, motivação e objetivos · 1 página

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

## 2. Revisão bibliográfica · 2 páginas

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

## 3. Fundamentação teórica · 5 páginas

Só teoria. Nenhum resultado do trabalho entra aqui. É o capítulo que a banca de
mecânica efetivamente avalia, e onde há folga para crescer.

### 3.1 Modelo de dinâmica vertical de 20 graus de liberdade · 1,5 pág

- Equação matricial de movimento com massa, amortecimento e rigidez.
- Decomposição dos 20 graus: veículo completo (salto, rolagem, arfagem e quatro
  saltos de roda) acoplado ao modelo biodinâmico do ocupante.
- Parâmetros concentrados: origem e ordem de grandeza. A tabela completa dos
  cerca de 60 parâmetros **não** entra: fica no repositório.
- **Figura 1** — `fig15_modelo_20gl`.
- Deixar explícito que a matriz de amortecimento é montada de **amortecedores
  discretos**, e não é proporcional: os modos são complexos. O Revisor registra
  que o aluno perde o ponto se afirmar amortecimento de Rayleigh.

### 3.2 Excitação de base pela ISO 8608 · 0,75 pág

- PSD de deslocamento, classes A a D, síntese espectral do perfil.
- Conversão de frequência espacial em temporal pela velocidade: é o que torna a
  velocidade um fator e não um incômodo.

### 3.3 Integração numérica de Newmark · 0,5 pág

- Formulação e parâmetros adotados.
- **CORREÇÃO OBRIGATÓRIA.** O texto atual calcula o critério, obtém 0,88 ms e na
  frase seguinte escreve que 1 ms "satisfaz a Equação 5". É contradição
  aritmética em parágrafos consecutivos. Enunciar o critério pela **banda de
  análise** — modos até 50 Hz —, que 1 ms atende com folga, citando a
  convergência já medida. Não repetir a redação atual.
- A figura de convergência (`fig21`) **sai**; o resultado fica em uma frase.

### 3.4 Assinatura espectral da degradação · 1,0 pág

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

### 3.5 Coeficientes cepstrais em escala mel · 0,75 pág

- Banco de filtros triangulares, reescala da banda de 0,5 a 50 Hz, logaritmo, DCT.
- Quadros de 5 s, 0,2 Hz de resolução: necessária para resolver o deslocamento
  de cerca de 0,44 Hz da ressonância de corpo.
- **CORREÇÃO OBRIGATÓRIA.** Sai *"o logaritmo converte produtos em somas —
  separando a excitação da via da resposta do sistema"*. Com um único sensor essa
  separação não é possível, por falta de referência. Redação correta: o logaritmo
  transforma produtos em somas; a separação entre excitação e resposta exigiria
  uma referência que um único acelerômetro não fornece.
- **Figura 2** — `fig14_pipeline_mfcc`.

### 3.6 Modelos de aprendizado · 0,5 pág

Um parágrafo curto e formal por modelo, com a formulação essencial e nada mais:
Ridge e regularização L2 diante da colinearidade dos coeficientes cepstrais;
regressão logística multinomial; Random Forest; LSTM; NARX; redes informadas pela
física. `fig18_arquiteturas` **sai**.

---

## 4. Metodologia · 2 páginas

Apertado e telegráfico. O leitor precisa poder replicar; o porquê ficou no
Capítulo 3.

### 4.1 Conversão do simulador e conferência da implementação · 0,4 pág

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

### 4.2 Delineamento e campanhas · 0,5 pág

- Fatores: classe de via A a D, velocidade, grau de saúde de 50 a 100 %.
- 14 400 simulações, 120 horas de sinal a 1 kHz.
- **Tabela 3** — campanhas, com nome da campanha em cada linha.

### 4.3 Extração de atributos · 0,3 pág

Janelamento de 5 s com 50 % de sobreposição; descritores estatísticos de janela
contra MFCC; agregação por registro em média e desvio de cada coeficiente;
dimensão dos vetores de cada estágio, 22 e 26.

### 4.4 Particionamento com agrupamento por semente de perfil de via · 0,3 pág

**Não cortar, não encolher.** É a defesa contra a acusação de vazamento.
Registrar as sementes de treino, validação e teste, e que velocidades do teste
não aparecem no treino.

### 4.5 Arquitetura em cascata e configurações de sensoriamento · 0,3 pág

Estágio 1 para a classe da via; Estágio 2 para a saúde, condicionada à classe
**predita**. Só assento contra chassi mais assento. **Figura 3** — `fig16_pipeline`.

### 4.6 Métricas e protocolo de avaliação · 0,2 pág

Erro absoluto médio em pontos percentuais, acerto exato e dentro de ±1 faixa,
coeficiente de determinação, ρ de Spearman, F1; validação cruzada por semente,
teste de permutação, linhas de base.

---

## 5. Testes numéricos e comparações entre as ML · 6 páginas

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

## 6. Discussões · 3 páginas

**Capítulo novo, o de maior retorno, e onde entram as limitações que hoje não
estão declaradas em lugar nenhum do texto.**

### 6.1 Por que a Ridge supera modelos mais expressivos · 0,6 pág

Relação entre dimensão do vetor e número de amostras. O MFCC entrega um problema
quase linear, e a capacidade extra não tem o que explorar. LSTM e NARX falham
porque estatísticas de janela não carregam a informação espectral. O Random
Forest sobreajusta: queda de F1 de 0,382 entre treino e teste, contra 0,003 da
Ridge. Esse contraste é o argumento mais forte do capítulo.

### 6.2 Regressão contra classificação · 0,4 pág

Por que formular como grandeza contínua muda o comportamento fora da grade, e
por que isso importa em uso real: o sistema mede uma grandeza, não reconhece
rótulos.

### 6.3 O que o descritor mede, e o que não mede · 0,8 pág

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

### 6.4 Sensibilidade e limites operacionais · 0,5 pág

Consolida em texto corrido os quatro estudos hoje espalhados: comprimento de
quadro, resolução da grade de degradação, grade de velocidades, e robustez a taxa
de amostragem e a ruído. Incluir o **colapso entre os pontos da grade de
velocidades**, achado desconfortável que é o que dá credibilidade ao resto: 47,16
para 3,81 p.p. ao passar de grade para velocidades contínuas.
**Figura 8** — `fig23_varredura_velocidade`.

### 6.5 Validação externa · 0,3 pág

Cadeia completa a partir do sinal bruto: 6,53 p.p., contra 2,70 excluindo duas
vias trocadas a 20 km/h. Esse número não deve ser omitido — é a dependência da
cascata em relação ao Estágio 1, e é a resposta pronta para a pergunta sobre por
que a validação externa erra o dobro do teste interno.

### 6.6 Limitações · 0,4 pág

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

## 7. Conclusão · 1 página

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

## 8. Orçamento gráfico: 8 figuras, 7 tabelas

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

## 9. A "cara de IA": sete regras estruturais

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

## 10. Bugs de código a resolver antes da entrega

| # | Bug | Onde | Ação |
|---|---|---|---|
| 1 | `Teste_Final.py` carrega `so_assento_mfcc`, a campanha em grade, não `so_assento_mfcc_vcont` | `Python/Teste_Final.py:226` e a cópia em `01_CODIGO/interop/` | apontar para o definitivo. Pesa mais agora que existe pacote para a banca |
| 2 | `main.tex` intitulado "Processo de Dados e BI" | `LATEX_TCC/main.tex:117` | template de outro documento. Vai ser refeito no formato do TCC, mas não pode ir para a banca assim |
| 3 | `Teste_Final.py` interrompe diante de graus fora da grade, por rótulos fixos na matriz de confusão | `Teste_Final.py:349` | discretizar antes, ou pular a matriz |
| 4 | Cópia em `01_CODIGO/interop/` não roda no lugar | caminhos das linhas 59 a 67 | corrigir ou declarar como arquivo |
| 5 | Exemplos de `05_INTERCAMBIO/exemplos/` são de 03/09, anteriores à correção do simulador: dão 24,79 p.p. | referenciados pelo Apêndice A e pelo `TUTORIAL.md` | regerar ou retirar a referência. Com o Apêndice A cortado, a referência sai junto |

---

## 11. Pendências a confirmar com o orientador

1. **Qual template.** O que está no repositório é `TCC_CIC_UFRGS__Template`, da
   Ciência da Computação. Margens e espaçamento mudam a contagem em várias
   páginas, e sem isso "20 páginas" é alvo móvel.
2. **Se os pré-textuais contam** dentro das 20.
3. **As considerações pontuais dele**, que ele afirma ter marcado no material e
   que não estão no repositório. Onde divergirem desta estrutura, prevalece a dele.

**Prazo:** retorno em 8 de outubro. Capítulos a escrever do zero: o 2 e a Seção
6.3. O Capítulo 6 é recomposição de material existente. O resto é corte,
remontagem e as três correções técnicas de 3.3, 3.5 e do resumo.
