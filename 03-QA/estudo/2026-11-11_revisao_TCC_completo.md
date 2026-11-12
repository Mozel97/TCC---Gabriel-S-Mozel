# Revisão completa do TCC (11/11/2026)

Revisei o Resumo, o Abstract, os capítulos 1 a 7 e o Apêndice A na versão atual. Para isso:
- compilei o TCC e procurei avisos no log;
- li todos os `.tex`;
- conferi os números com `03-QA/metricas/` e recalculei o teste com o modelo de
  `pipeline_final/modelo/`.

Nenhum arquivo do TCC foi alterado.

## Resumo

- **Bloqueadores:** 13 erros visíveis no PDF. Os piores são dois trechos colados por
  engano (o Resumo inteiro no meio da Revisão e "No, see my thing" na 6.6), uma frase
  quebrada na 5.3 e a tabela do Apêndice sem pontuação.
- **Importantes:** 16 problemas de coerência, que somam afirmações sem apoio no texto
  (Resumo), figuras ainda com "saúde" e informações erradas (suspensão de "um lado",
  acelerômetro de referência "como de um telefone").
- **Menores:** 15 problemas de digitação e forma.
- **Números:** todos os números de resultado que conferi batem com as fontes (lista no fim).
- **Páginas:** o corpo tem 15 páginas, com a última cheia. Corrigir o item 1 libera cerca de
  15 linhas.

---

## Bloqueadores

**1. Resumo colado no meio da Revisão.**
- **Local:** `02-revisao-bibliografica.tex:36-50`, Seção 2.3.
- **Problema:** depois de "escala perceptual de \citeonline{stevens1937}," aparece o Resumo
  inteiro, copiado do PDF com as hifenizações ("de-/tectar", "degrada-/ção", "simula-/ção").
  A colagem entrou em 09/11. Ela também causa o único `Overfull \hbox` do log.
- **Correção:** apagar das linhas 36 (depois de `stevens1937`) a 50 e a linha em branco
  seguinte, voltando ao texto de 04/11:
  ```latex
  para reconhecimento de fala, sobre a escala perceptual de \citeonline{stevens1937}.
  \citeonline{abdul2022} revisam aplicações fora do áudio, ...
  ```

**2. Texto estranho na 6.6.**
- **Local:** `06-discussoes.tex:157`.
- **Problema:** "a força de contato calculada **No, see my thing** fique negativa".
- **Correção:** apagar "No, see my thing".

**3. Frase quebrada na abertura da 5.3.**
- **Local:** `05-resultados.tex:97-98`.
- **Problema:** "O melhor modelos o que se destaca é a regressão de Ridge (Tabela 4)" vem sem
  ponto e emendado em "A regressão de Ridge erra…".
- **Correção:**
  ```latex
  O modelo que se destaca é a regressão de \textit{Ridge} (Tabela~\ref{tab:comparacao}).
  Ela erra de 2,5 a 3,1 vezes menos que qualquer alternativa e tem a menor queda de F1
  entre treino e teste (0,005). O \textit{Random Forest} classificador vai de F1 1,000
  no treino a 0,605 no teste.
  ```

**4. Tabela do Apêndice A sem pontuação.**
- **Local:** `02-apendices.tex:48-68`.
- **Problema:** os separadores são `\,`, um espaço fino, e não vírgulas. No PDF sai:
  - "sem gravação do sinal bruto 30 sementes grade de integridade…";
  - na nota, "reúne as campanhas A, B, C, D e G E e F não acrescentam".
- **Correção:**
  - trocar cada `\,` das linhas 48 a 62 por `,`;
  - na nota, escrever "…reúne as campanhas A, B, C, D e G. E e F não acrescentam
    simulações…".

**5. Referência quebrada para "Apêndice ??".**
- **Local:** `03-fundamentacao.tex:59`, Seção 3.2.
- **Problema:** aponta para `ap:iso8608`, um apêndice que está comentado.
- **Correção:** tirar a remissão:
  ```latex
  ... cada sorteio é uma realização distinta da mesma classe. A velocidade converte ...
  ```

**6. Remissão errada ao Apêndice A.**
- **Local:** `03-fundamentacao.tex:172-173`, Seção 3.6.
- **Problema:** a frase "Anormalização do espectro… está no Apêndice A" tem dois erros:
  - falta um espaço em "Anormalização";
  - o Apêndice A é o das campanhas, e o apêndice da normalização está comentado.
- **Correção:**
  ```latex
  A normalização do espectro em densidade espectral de potência torna os coeficientes
  comparáveis entre taxas de amostragem distintas.
  ```

**7. Frase sem artigo e com minúscula.**
- **Local:** `03-fundamentacao.tex:89`, Seção 3.4.
- **Problema:** "…menos a degradação. suspensão dianteira esquerda foi escolhida…".
- **Correção:** "A suspensão dianteira esquerda foi escolhida…".

**8. Metodologia 4.1 com três erros.**
- **Local:** `04-metodologia.tex:3-10`.
- **Problemas:**
  - o título está "Geração dos **dado**";
  - "Foi convertido para Python uma **simualção numerica**";
  - "São deliberadas **duas** diferenças… entre elas o passo fixo" cita só uma. A segunda foi
    cortada em 09/11: "a massa de um segmento do ocupante, de 32,697 kg em lugar de
    62,697 kg, pois só o primeiro valor fecha a massa declarada".
- **Correção:**
  ```latex
  \subsection{Geração dos dados}
  Foi convertida para Python uma simulação numérica criada anteriormente em MATLAB
  \cite{fedatto2019}, conferida parâmetro a parâmetro e matriz a matriz contra o código
  de origem, sem comparação das séries temporais das duas implementações. São
  deliberadas duas diferenças em relação à origem, o passo fixo de 1~ms e a massa de um
  segmento do ocupante, de 32,697~kg em lugar de 62,697~kg, pois só o primeiro valor
  fecha a massa declarada.
  ```
  Se preferir não voltar com a massa, escreva "Uma diferença deliberada em relação à
  origem é o passo fixo de 1~ms".

**9. Introdução com frases quebradas.**
- **Local:** `01-introducao.tex`.
- **Problemas:**
  - **l. 6-9:** "vem apresentando **contates** evoluções frente à crescente digitalização da
    indústria e a crescente automatização dos meios automotivos buscam por mais sistemas…"
    tem erro de digitação e não fecha a sintaxe.
  - **l. 33-36:** "A questão de pesquisa é, fica colocada como a possibilidade de estimar …
    da via?".
  - **l. 44-46:** "**Covnerter** um modelo prévio de **uma** veículo", "Criar **uma**
    procedimento" e "atributos(features)".
- **Correção:**
  ```latex
  O estudo da dinâmica vertical veicular é um campo consolidado, mas vem passando por
  constantes evoluções com a digitalização da indústria e a automatização dos veículos,
  que buscam sistemas de transporte mais inteligentes sem perder competitividade.
  ...
  A questão de pesquisa é, portanto, se é possível estimar o grau de degradação da
  suspensão de um veículo em movimento a partir da vibração medida em um único ponto,
  no assento do ocupante, sem conhecer a classe de irregularidade da via.
  ...
  \item Converter um modelo prévio de um veículo de MATLAB para Python e conferir a
  conversão com o código de origem;
  \item criar um procedimento para gerar o banco de simulações sobre perfis de via
  normatizados e extrair do sinal de aceleração os atributos (\textit{features})
  candidatos;
  ```
  Deixe os quatro itens da lista começando com minúscula, ou todos com maiúscula. Hoje estão
  misturados.

**10. Resumo com erros de digitação.**
- **Local:** `02-resumo.tex:5-7`.
- **Problemas:**
  - "\textit{Smartphone} **,** por outro lado, **tem**" tem espaço antes da vírgula e erro de
    concordância;
  - "**infomrrações**".
- **Correção:** "Os \textit{smartphones}, por outro lado, têm acelerômetros…" e
  "informações".

**11. Sentido invertido no trabalho futuro da Conclusão.**
- **Local:** `07-conclusao.tex:88`.
- **Problema:** "acelerômetro de referência **(Como de um telefone celular)** em paralelo".
  O acelerômetro de referência é o de laboratório, e o telefone é o que se quer validar.
- **Correção:** "a validação experimental, com acelerômetro de referência e telefone celular
  em paralelo".

**12. Unidade com espaço e ponto duplo na 6.4.**
- **Local:** `06-discussoes.tex:126`.
- **Problema:** "2,703 ~p.p..".
- **Correção:** `2,703~p.p.`

**13. Frase de abertura truncada na 3.7.**
- **Local:** `03-fundamentacao.tex:208-213`.
- **Problemas:**
  - a frase começa por "Foram ainda avaliados **as Machine Learning (ML)** (a)…";
  - a LSTM ficou sem letra na enumeração;
  - as siglas LSTM, NARX e PINN, usadas nas Tabelas 3 e 4, não são apresentadas no texto.
- **Correção:**
  ```latex
  Foram avaliados ainda outros modelos de aprendizado de máquina (ML): o
  \textit{Random Forest} \cite{hastie2009}, nas formulações de classificação e de
  regressão, a rede de memória de longo e curto prazo (LSTM) \cite{hochreiter1997}, o
  modelo autorregressivo não linear com entrada exógena (NARX) \cite{leontaritis1985}
  e uma rede informada pela física (PINN) \cite{raissi2019,karniadakis2021} que,
  inspirada em \citeonline{ott2025}, penaliza estimativas incompatíveis com a relação
  esperada entre integridade e frequência.
  ```
  Esta é a única frase em que deixei dois-pontos. Se quiser evitar, use "Foram avaliados
  ainda o \textit{Random Forest}…".

---

## Importantes

**1. O Resumo e o Abstract falam em "gera 14.400 simulações".**
- O sistema final e o teste de 864 simulações vêm da campanha C contínua, de 4.320
  simulações, que **não** faz parte das 14.400 (Apêndice A, nota). Com as contínuas, o total
  é de 19.152.
- **Sugestão:** "…gera simulações sobre perfis de via da ISO 8608, e o sistema final é
  treinado com 4.320 delas, em velocidades sorteadas entre 20 e 120 km/h". Também dá para
  tirar o número.

**2. O Resumo e o Abstract dizem "superando… LSTM, NARX e redes informadas pela física".**
- No Capítulo 5 atual, a comparação da integridade (Tabela 4) tem Random Forest, PINN e
  regressão logística. LSTM e NARX só aparecem na Tabela 3, identificando a **classe de via**
  na fase exploratória.
- **Sugestão:** "superando o \textit{Random Forest} e uma rede informada pela física".
  No Resumo, tire também o `\textit{ML}`, que é uma sigla sem definição e em itálico.

**3. As figuras ainda dizem "saúde".**
- Os scripts geram:
  - Figura 2 (`fig14`): "diferença em relação à saúde de 100 %";
  - Figura 4 (`fig16`, `fig_cascata`): "Estágio 2: saúde da suspensão", "saúde 50 a 100 %";
  - Figura 5 (`fig20`): "saúde da suspensão [%]", "saúde real [%]";
  - Figura 6 (`fig11`): "Saúde real/estimada [%]".
- O texto todo usa "integridade". É preciso trocar os rótulos em
  `5_figuras/Figuras_LaTeX.py` (linhas 68-71, 166, 175, 207) e em
  `Figura_ModeloFinal_SoAssento.py` (linha 77) e regerar as figuras.

**4. A Tabela 3 mistura avaliações diferentes sem avisar.**
- LSTM (0,990) e NARX (0,898) vêm da fase exploratória, com outra campanha e outra partição.
  A nota só fala da regressão logística.
- **Sugestão para a nota:** "LSTM e NARX: fase exploratória, com outra campanha e partição,
  valores não diretamente comparáveis. Regressão logística: sistema final, nas 864
  simulações do conjunto de teste."

**5. A degradação é de um canto, não de "um lado".**
- Conferido em `pipeline_final/simulador.py`: só a suspensão dianteira esquerda degrada.
- **Introdução, l. 40:** "de um único lado da suspensão" → "de uma única suspensão, a
  dianteira esquerda".
- **Conclusão, l. 92:** "extensão a múltiplos **lados** de suspensão" → "extensão às quatro
  suspensões".

**6. Títulos 6.2 e 6.6 parecidos.**
- A 6.2 se chama "Limitações e alcance dos **preditores**" e a 6.6 "Limitações".
- **Sugestão:** voltar a 6.2 para "Alcance do descritor".

**7. Problemas na 6.2** (`06-discussoes.tex`):
- **l. 61-63:** "a frequência natural depende da rigidez, resta saber…" não justifica a
  pergunta. Sugestão: "Como a Equação (3) reduz rigidez e amortecimento juntos, o
  treinamento não separa as duas perdas, e resta saber a qual delas o sistema responde."
- **l. 63:** "12 a 18 registros por condição": na verdade são 6 por nível de integridade.
- **l. 73:** "**Assim** um modelo treinado com degradação isolada… não foi avaliado". O
  "Assim" não tem relação de consequência com a frase anterior. Tire-o.
- **l. 82-83:** "dentro **da** frequências" → "das"; "pode deslocar… e **comprometendo**" →
  "e comprometer".

**8. Problemas na 6.1:**
- **l. 53-55:** "A decisão da saída ser em **faixas contínuas**, não blocos discretos…".
  "Faixas" são discretas por definição. Sugestão: "A saída contínua, e não em classes,
  também permite estimar níveis ausentes do treino (Seção 5.4)."
- **l. 29:** "linear(Ridge)" está sem espaço e sem itálico.
- **l. 3:** o título longo está sem itálico em *Ridge*.

**9. A limitação da via na Conclusão perdeu o sentido.**
- **Local:** `07-conclusao.tex:75`.
- **Problema:** "sobre via seguindo a norma ISO 8608" não é limitação. A limitação é a via
  ser gaussiana e estacionária, sem buracos.
- **Correção:** "sobre via gaussiana e estacionária, gerada segundo a ISO 8608".

**10. A equação da regressão logística (3.7, Eq. 8) tem variáveis sem definição.**
- $y_i$, $w_{k0}$ e $\mathbf{w}_k$ não são definidos, e o texto tem "lembrando que no nosso
  caso", que é informal.
- **Sugestão:** "sendo $y_i$ a classe do registro $i$ e $w_{k0}$ e $\mathbf{w}_k$ os pesos da
  classe $k$, ajustados pela minimização da entropia cruzada com penalização quadrática. A
  classe predita é a de maior probabilidade, entre $K = 4$ classes, de A a D."

**11. Erro de fato na 4.2.**
- **Local:** `04-metodologia.tex:51-52`.
- **Problema:** "a velocidade e, **após treinado**, seu quadrado". O quadrado da velocidade é
  entrada, não vem do treino.
- **Correção:** "O primeiro estágio recebe, de cada registro, os vinte atributos cepstrais,
  a velocidade e o seu quadrado, e identifica a classe de via por regressão logística."

**12. Repetição entre 3.5 e 4.2.**
- A partição 18/6/6 (3.5, l. 131-134, e 4.2, l. 35-38) e as métricas (3.5 e 4.2,
  l. 58-61) aparecem duas vezes.
- Cortar as da 4.2 economiza cerca de 6 linhas, o que é útil porque o corpo está sem folga.

**13. Números escritos de formas diferentes.**
- "0,500 Hz" (Revisão, Tabela 1 e 3.6) e "0,5 Hz" (Resumo, 5.5 e Conclusão).
- "F1 1,000" (5.3) e "F1 = 1,0" (6.1).
- "pontos percentuais" por extenso nos capítulos 4-5 e "p.p." nos capítulos 6-7. Padronizar
  em "p.p." também economiza espaço.

**14. Siglas e termos na Introdução.**
- "(GLD)" aparece uma vez e não volta. O usual é GDL, e as outras seções escrevem "graus de
  liberdade" por extenso. Sugestão: tirar a sigla.
- "modelo **biomecânico**" na Introdução e "**biodinâmico**" na Fundamentação. Use um só.

**15. Ainda há frases emendadas por vírgula.**
- Sobraram onde antes havia ";": 3.5 l. 109, 3.6 l. 155, 3.7 l. 195 e 205, 4.2 l. 38,
  5.2 l. 65, 6.2 l. 66 e Conclusão l. 64.
- A pior é a 3.6, l. 154-156: "O logaritmo torna o descritor aditivo em relação a ganhos
  multiplicativos, separar a contribuição da via…". Sugestão: "O logaritmo transforma ganhos
  multiplicativos em parcelas aditivas. Separar a contribuição da via da resposta do sistema
  exigiria, porém, uma referência que um único acelerômetro não fornece."

**16. A verificar: equação dos coeficientes cepstrais** (3.6, Eq. 6).
- O código usa a DCT ortonormal (`norm='ortho'`), que multiplica $c_0$ por $1/\sqrt{M}$ e os
  demais por $\sqrt{2/M}$. A equação do texto não tem esse fator.
- Isso não muda nenhum resultado, mas a equação não descreve exatamente o que foi
  calculado.

---

## Menores

- **3.1, l. 17:** "A Figura 1 mostra **Modelo** de veículo completo…" repete a legenda com
  maiúscula. Sugestão: "A Figura 1 mostra o modelo."
- **3.6, legenda da Figura 2:** "condição de degradação nenhuma" → "suspensão íntegra". Tire
  o ponto final, porque as outras legendas não têm.
- **3.6, l. 159:** "20Hz" → `20~Hz`.
- **3.7, l. 186:** "é uma regressão usual a qual minimiza" → "é uma regressão linear que
  minimiza".
- **3.7, l. 194:** "(features)" → `(\textit{features})`.
- **2.1, l. 7:** "No grupo de pesquisa da UFRGS, deste trabalho," → "No grupo de pesquisa
  deste trabalho, na UFRGS,".
- **2.2, l. 29-31:** "Nos trabalhos relacionados a diagnóstico, eles têm em comum…" → "Os
  trabalhos de diagnóstico têm em comum…".
- **2.3, l. 35:** "inicialmentepor" → "inicialmente por".
- **2.3, l. 100:** "em  simulação" tem espaço duplo.
- **4.2, título:** "Atributos e **A**rquitetura" → "arquitetura".
- **5.2, l. 64:** "A **acuracia** é explicada" → "A acurácia se explica".
- **5.2, l. 73:** "teste(Tabela" → "teste (Tabela".
- **5.4, l. 230:** "com sensor único" é sobra da configuração de referência e pode sair.
- **5.5, l. 257:** "Os dados demonstrados anteriormente são focados na velocidade
  **continua**" → "Por isso, os resultados anteriores usam velocidades contínuas."
- **6.1, l. 54:** "continuas" → "contínuas".

---

## Conferido e correto

- **Tabela 2 e Estágio 1:** 864/864 corretos; validação cruzada de 99,907 % (99,9 %).
- **Tabela 4:** as cinco linhas batem com `comparacao_so_assento_10pp_mfcc_vcont.csv`, e "2,5
  a 3,1 vezes" confere (4,444/1,748 e 5,417/1,748).
- **Tabela 5 e sistema final:** recalculei o teste com o modelo final e deu erro de
  3,186 p.p. O resto confere:
  - R² de 0,949, Spearman de 0,979, 82,52 % de acerto exato e 100 % dentro de ±1 faixa;
  - 47 dos 144 registros com 100 % caem na faixa de 90 %;
  - estimativas médias de 96,796 % (nível de 100 %) e 49,020 % (nível de 50 %).
- **Linhas de base:** 15,000; permutação de 15,082; validação cruzada de 3,206 ± 0,041 e
  3,293 ± 0,112, com diferença de 0,087.
- **5.2:** a afirmação de que a velocidade muda o nível mais do que a classe confere. Entre
  20 e 120 km/h, o c0 médio varia cerca de 33, contra 20 entre as classes A e D.
- **5.4:** 432 simulações; 3,002 contra 5,620.
- **5.5:**
  - varredura: 3,237 e 76,444 com a grade fixa; 3,692 e 3,811 com velocidades contínuas;
  - aquisição: 1,643; com ruído, 8,736 e 14,619; com a variante treinada com ruído, 2,433 e
    2,903.
- **6.2:**
  - degradação isolada: 56,106; 97,230; 76,985; 95,444; valor eficaz +16 % e −14 %;
  - nível do sinal: 16 p.p./dB;
  - pneu, carga e ocupantes: −15, −9, +6 e −2;
  - montagem do telefone: +45 a +75.
- **6.3:** mais de 20 vezes (23,6); erros de 170 a 205 p.p.; classe errada entre 25 e
  35 km/h.
- **6.4:** 6,530; 2,703; duas falhas a 20 km/h (vias C e D).
- **6.6:**
  - rugosidade intermediária, 19 a 52 p.p.;
  - buraco, 1 a 6 p.p. e 2 de 18 registros com classe errada;
  - força de contato negativa em 5,26 % do tempo;
  - só a suspensão dianteira esquerda degrada.
- **3.5 e 4.1:** 4.320 = 30 × 36 × 4; partição 2.592/864/864; 432 fora da grade; as
  campanhas somam 14.400 (120 h).
- **Citações:** nenhuma sem entrada na bibliografia.
- **Referências cruzadas:** a única quebrada é a do item 5 dos bloqueadores.
- **Figuras e tabelas:** todas ficam na mesma seção em que são citadas.
- **Páginas:** 15 no corpo (Introdução na página 9, Referências na 24).
