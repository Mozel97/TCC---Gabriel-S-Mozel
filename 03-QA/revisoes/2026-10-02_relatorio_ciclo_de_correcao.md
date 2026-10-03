# Ciclo de correção e revisão — versão de 20 páginas

| | |
|---|---|
| **Versão examinada** | `Template_Monografia_TCC____Eng__MEC_UFRGS/`, 02/10/2026, depois deste ciclo |
| **Critério** | `Revisor/prompt.txt` atualizado para a versão de 20 páginas (a anterior está em `prompt_versao_85paginas.txt`), com a instrução de marcar como afirmação falsa todo número sem rastreio nos dados |
| **Restrições** | corpo limitado a 20 páginas; dois meses de prazo; resumo e abertura da introdução preservados por serem do autor |

---

## 1. Afirmações falsas encontradas e corrigidas

A verificação foi feita contra os arquivos de resultado, o código, os PDFs do
acervo e simulações novas leves. **Vinte e nove passagens** estavam em desacordo
com os dados. A maior parte foi introduzida na redação assistida das versões
anteriores; o ciclo existe justamente para isso.

### Fundamentação teórica

| # | Como estava | O que os dados dizem | Fonte |
|---|---|---|---|
| 1 | Tabela 2 com 1,50 → 1,06 Hz, apresentada como "solução da Equação 5" | valores eram a escala de raiz de um oscilador isolado; a solução real dá modo 2 de 1,60 para 1,36 Hz (−15 %) e salto da roda de 9,30 para 8,54 Hz | `analise_modal.csv` |
| 2 | "deslocamento de 0,44 Hz" resolvido pelos quadros de 5 s | 0,24 Hz entre 100 e 50 %; por degrau de 10 p.p., 0,03 a 0,07 Hz, abaixo da resolução de 0,2 Hz | idem |
| 3 | modo de corpo a 1,5 Hz e saltos de roda entre 10 e 12 Hz | modos deslocados entre 1,36 e 9,30 Hz | idem |
| 4 | "erro estabiliza em dez pontos por período do modo mais alto, atendido com folga" | modo mais alto a 237 Hz recebe 4,2 pontos; substituído pela medição: trocar 1 ms por 0,1 ms muda a saúde estimada em no máximo 0,54 p.p. | `sensibilidade_passo.csv` |
| 5 | sentido da compensação entre rigidez e amortecimento afirmado sem dado | rigidez isolada reduz o RMS do assento em 14 %, amortecimento isolado o eleva em 16 % | `sabatina_confundidores_resumo.csv` |
| 6 | ζ do modo 4 dado como 0,093 e 0,098 | modo fortemente complexo (MAC 0,69 a 0,75); ζ não é unívoco | `analise_modal.csv` |

### Revisão bibliográfica, conferida contra os PDFs do acervo

| # | Como estava | O que o trabalho citado faz |
|---|---|---|
| 7 | Băicoianu (2022) classifica estado com sensor dedicado | treina rede para **prever curso, velocidade e aceleração** a partir de simulação no Amesim: modelo substituto, sem diagnóstico |
| 8 | Ott (2024) simula efeitos "sobre manobras usuais" | simula efeitos sobre **sinais de sensores** do veículo |
| 9 | Ott (2025) usa "aceleração veicular" e "reporta erro de estimativa" | usa **velocidade de roda**, **classifica** o estado e **valida em veículo real** |
| 10 | Zehelein (2020) com aceleração, espectrograma e sensor dedicado | usa sensores do **controle de estabilidade**; detalhes não verificáveis retirados |
| 11 | Jardine (2006): "o descritor pesa mais que o classificador" | não verificável; retirado |
| 12 | Surucu (2023): "limitação recorrente de estacionariedade" | não verificável; retirado |
| 13 | Folz e Menegazzo sem menção ao descritor | **ambos usam MFCC** (58 e 33 ocorrências), Folz em vibração: é o precedente direto da escolha, no grupo do orientador |
| 14 | "vazamento e perda de gás, falhas frequentes \cite{ott2024}" | não verificável; reescrito sem a atribuição |
| 15 | amortecedor gasto "aumenta a distância de frenagem" | os títulos citados tratam de dirigibilidade e estabilidade; retirado |
| 16 | excitação "controlada ou conhecida" nos trabalhos de diagnóstico | falso para Ott (2025); retirado |

### Metodologia e resultados

| # | Como estava | O que os dados dizem | Fonte |
|---|---|---|---|
| 17 | Tabela 6 com Ridge F1 0,904 e erro 0,96 p.p. | eram valores **anteriores à correção do simulador**; corretos: 0,949 e 0,51; "três a cinco vezes" vira "seis a oito" | `comparacao_modelos.csv` |
| 18 | Figura 4: seis níveis, média de cinco realizações, ressonância "alarga" | uma realização, três níveis no painel (b); o pico a 50 % é mais alto | `Figuras_Espectro_MFCC.py` |
| 19 | fora da grade, referência 2,47 | 2,47 era do modelo de grade; o definitivo dá 2,38 | `teste_fora_da_grade_vcont.csv` |
| 20 | Tabela 8: "classe predita em ambas" | a referência recebe a classe **verdadeira**; como o Estágio 1 não erra no teste, o 3,19 do sensor único é igual com as duas | `Regressao_Degradacao_Pipeline.py` |
| 21 | "todos os resultados de 5.2 a 5.7 são do delineamento contínuo" | Tabelas 5 e 6 e Figura 6 são da grade fixa | idem |
| 22 | comprimento de quadro com "efeito moderado" | estudo mistura modelos de antes e depois da correção (02/09 e 10/09); retirado | `regressao_mfcc_5pp*` |
| 23 | Tabela 5 sem data | todas as linhas são anteriores à correção; declarado em nota | — |
| 24 | classes "separadas por log 4" no coeficiente zero | deslocamento **proporcional** a log 4, pela normalização da DCT | — |
| 25 | "poucas dezenas de amostras por combinação" | 108 por classe e nível de saúde | `resultados.json` |
| 26 | massa do ocupante como erro de conversão corrigido e, adiante, como escolha deliberada | é deliberada; o MATLAB de origem tem 62,697 kg ativo | Revisor V2 |
| 27 | todas as implementações do scikit-learn | LSTM, NARX e PINN em PyTorch; citação acrescentada | `01_CODIGO/modelos/` |
| 28 | regra de 16 p.p./dB prevê o viés "dos três fatores" em 2 p.p. | falha para o ocupante de 110 kg (2,7 p.p.); substituída pelos viéses medidos | `sabatina_confundidores.csv` |
| 29 | fixação do sensor listada entre os fatores de nível | é mudança de forma; montagem a 4 ou 6 Hz desloca +45 a +75 p.p. | idem |

---

## 2. Linhas de ataque do prompt, depois do ciclo

| | Ataque | Situação | O que o texto oferece agora |
|---|---|---|---|
| A | k e c degradados juntos | **ponto concedido** | declarado na Introdução, na Seção 3.4 e quantificado na 6.3: amortecedor isolado a 50 % lido como 97,2 % |
| B | linearidade e Newmark | **concedido em parte** | passo justificado por medição; premissa de Rayleigh refutada; perda de contato quantificada (até 5 % do tempo na via D). Harmônicos do amortecedor não linear seguem fora do modelo, declarados |
| C | interface sensor e assento | **concedido** | ressonância de montagem medida (+45 a +75 p.p.); acoplamento rígido exigido; banco vazio e bolso declarados não avaliados |
| D | cascata | **concedido** | validação 2 dissecada; colapso do Estágio 1 entre pontos da grade mostrado; pneu e carga deslocam a saúde sem alterar a classe de via |
| E | massa do ocupante | **concedido no efeito, aberto no mecanismo** | viés medido (+6 e −2 p.p.); o deslocamento modal ficou para a arguição (item 4) |
| F | um veículo, uma via | **declarado** | via gaussiana reinserida, buraco quantificado (−7 p.p.), média não robusta declarada; transferência entre veículos fora do escopo |
| G | curva e rolagem | **declarado** | curvas excitam a rolagem do modo mais sensível; giroscópio como trabalho futuro |
| H | verificação | **concedido** | conferência de código declarada como tal; validação 2 executada; conclusão restrita ao âmbito simulado |

---

## 3. O que se decidiu não fazer, e por quê

| Pedido possível | Decisão | Razão |
|---|---|---|
| simular amortecedor não linear | não fazer | o modelo é linear por construção; exigiria novo modelo. Declarado |
| testar outro veículo | não fazer | exige novo conjunto de parâmetros e campanha completa; incompatível com dois meses |
| simular curvas | não fazer | o modelo vertical não representa dinâmica lateral |
| agregação por mediana | não fazer | exige retreinar o sistema final; o efeito do buraco já está quantificado |
| refazer o estudo de quadro | não fazer | exige reextrair e retreinar três modelos; o texto foi ajustado para não depender dele |
| deslocamento modal por ocupante no texto | manter fora | custaria duas linhas; o viés na estimativa já responde à pergunta operacional |

Simulações feitas neste ciclo, ambas leves e salvas no repositório: análise modal
(`01_CODIGO/analise/Analise_Modal.py`, segundos) e sensibilidade ao passo
(`Sensibilidade_Passo.py`, dez casos, cerca de três minutos).

---

## 4. Respostas prontas para a arguição

1. **"Quanto a massa do ocupante desloca o modo diagnóstico?"** De 60 para 110 kg,
   o modo 2 desce 0,110 Hz, 3,3 vezes o efeito de um degrau de 10 p.p. de saúde, e
   46 % do efeito de toda a faixa de 100 a 50 %. O modo 4 desce 0,448 Hz, oito vezes
   o que a degradação inteira produz nele. Na estimativa final, porém, o viés medido
   é de +6 e −2 p.p., pequeno diante do deslocamento do modo 4, o que indica que o
   modelo depende pouco desse modo.
2. **"Por que o amortecedor gasto não aparece?"** Porque a frequência do modo
   depende da rigidez (Equação 6); a perda isolada de amortecimento eleva o RMS em
   16 % e o modelo lê saudável. Está na Seção 6.3, com os números.
3. **"E o celular no suporte do painel?"** Ressonância de montagem a 4 ou 6 Hz cai
   na banda diagnóstica e desloca a estimativa em +45 a +75 p.p., perdendo a via
   em até 100 % dos casos. O sistema exige o sensor rigidamente acoplado.

---

## 5. Pendências do autor, no texto preservado

O resumo e a abertura da introdução não foram alterados, por instrução. Depois
deste ciclo, quatro afirmações do resumo **divergem do corpo**:

| Resumo diz | Corpo agora diz |
|---|---|
| a degradação "desloca a resposta em frequência **sem alterar** sua amplitude" | o valor eficaz cai 7,5 % (Figura 4); sugerir "altera pouco sua amplitude" |
| "como qualquer smartphone contém um acelerômetro" | o telefone precisa estar rigidamente acoplado; montagem flexível desloca até +75 p.p. |
| via identificada "com 99,9 % de acurácia" nas 864 simulações | nessas 864 não houve erro; 99,9 % é a validação cruzada |
| "todas as predições dentro de uma faixa de 10 p.p." | o orientador pediu "nenhuma estimativa, após discretização, ficou a mais de uma faixa" |

Continuam valendo: falta a conclusão qualitativa que a norma do resumo exige, e
os erros de digitação da abertura da introdução. O abstract espelha o resumo e
precisa acompanhar qualquer mudança.

---

## 6. Veredito

**Revisão menor.** O corpo passou a afirmar apenas o que os dados sustentam, cada
número tem arquivo de origem, e as linhas de ataque A, C, D e H estão respondidas
com quantidade. O que resta de substantivo está no resumo, que é do autor, e em
três perguntas cujas respostas estão prontas na Seção 4.

**Tamanho:** sete capítulos com 1, 2, 5, 2, 6, 3 e 1 páginas, exatamente o
orçamento do orientador, total de 20, com 5,2 linhas de folga na última página.
Medido com fonte de métrica idêntica à Times New Roman e com as citações no
comprimento ABNT real. A confirmação final é a compilação no Overleaf.

**O que este trabalho faz melhor que a maioria:** publica os números que o
enfraquecem. O 97,2 % do amortecedor isolado, o 6,53 p.p. da cadeia completa, o
+75 p.p. da montagem flexível e o colapso entre os pontos da grade estão no texto,
com causa identificada.
