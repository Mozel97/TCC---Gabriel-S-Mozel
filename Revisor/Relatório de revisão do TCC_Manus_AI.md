# Relatório de revisão do TCC

## Escopo da revisão

Este relatório analisa a redação, a organização argumentativa e a coerência interna do trabalho **“Detecção de Degradação de Suspensão Veicular por Vibração com um Único Acelerômetro”**. A revisão foi feita a partir do PDF fornecido e prioriza três objetivos: melhorar a qualidade acadêmica do texto, tornar a escrita mais autoral e natural e evitar afirmações que possam ser questionadas pela banca.

A recomendação central é **não tentar inserir erros ou alterar artificialmente o estilo para “enganar” detectores de texto gerado por IA**. O caminho mais seguro é tornar o texto realmente autoral: explicar as decisões com base no desenvolvimento realizado, registrar limitações, substituir frases genéricas por observações específicas e conferir cada número diretamente nos arquivos de resultados.

## Avaliação geral

O TCC apresenta uma estrutura técnica consistente, uma pergunta de pesquisa clara, boa preocupação com rastreabilidade e uma seção de limitações acima da média. O texto também demonstra domínio do problema, especialmente quando relaciona a degradação ao deslocamento da resposta em frequência e quando distingue validação dentro da grade, fora da grade e em simulador independente.

Entretanto, o documento ainda não está pronto para uma versão final. Os problemas mais graves não são gramaticais. Eles envolvem **resultados divergentes entre seções, afirmações apoiadas em dados não reproduzíveis, mistura entre versões do simulador e conclusões mais amplas do que a evidência permite**. Esses pontos devem ser corrigidos antes de uma revisão puramente estilística.

| Prioridade | Problema | Ação recomendada |
|---|---|---|
| Muito alta | Resumo e abstract apresentam métricas diferentes | Conferir a execução definitiva e fazer o resumo, o abstract, as tabelas e a conclusão usarem exatamente a mesma versão dos resultados |
| Muito alta | A validação externa do sistema de sensor único é declarada como não reproduzível | Reexecutar o teste ou retirar essa linha das conclusões e apresentá-la apenas como resultado histórico não verificado |
| Muito alta | O texto ainda contém campos incompletos, como intervalos de confiança ou símbolos que não aparecem na extração | Conferir a versão visual final do PDF e substituir todos os campos vazios antes da entrega |
| Muito alta | A conversão MATLAB–Python foi verificada por matrizes e parâmetros, mas não por séries temporais | Reformular as conclusões para não afirmar equivalência numérica completa |
| Alta | A conclusão usa resultados de simulação para sugerir viabilidade prática imediata | Diferenciar claramente “viável no ambiente simulado” de “validado para uso em campo” |
| Alta | Há resultados de campanhas antigas e novas no mesmo capítulo | Identificar a campanha, o simulador e a versão do código em todas as tabelas principais |
| Média | O texto usa muitas frases metadiscursivas e conclusões categóricas | Reduzir expressões como “merece registro”, “é determinante” e “a evidência decisiva” |
| Média | Algumas passagens têm ritmo uniforme, frases longas e vocabulário excessivamente abstrato | Alternar frases curtas e médias, usar verbos concretos e explicar a decisão antes da consequência |

## 1. Correções urgentes de coerência

### 1.1 Resumo em português versus abstract

O resumo em português informa:

> “a degradação é estimada com erro absoluto médio de 3,21 pontos percentuais, com 100,00 % das predições dentro de uma faixa de 10 pontos percentuais.”

O abstract informa:

> “degradation is estimated with a mean absolute error of 4.06 percentage points, with 99.88 % of predictions within one 10 percentage point band.”

Esses números não podem coexistir sem uma explicação explícita. A diferença pode decorrer de campanhas, configurações de sensor ou versões do modelo, mas o resumo precisa indicar isso. Se o resultado oficial for o da configuração final verificada, o abstract deve ser traduzido a partir do resumo final, e não redigido como uma versão independente.

**Procedimento recomendado:** escolher uma única execução como resultado principal e registrar, em uma nota metodológica ou no início dos resultados, a campanha, o número de simulações, o particionamento, a versão do simulador e o modelo utilizado.

### 1.2 Contradição interna na conclusão

Na Seção 6.1 aparece a frase:

> “A estabilidade entre essas condições — 3,98 contra 3,21 p.p., diferença de 0,08 p.p. — é o resultado mais relevante...”

A diferença entre 3,98 e 3,21 é **0,77 p.p.**, não 0,08 p.p. Além disso, mais adiante o texto afirma que os valores são “4,06 e 3,00 p.p.”. É necessário decidir quais números pertencem a cada configuração e remover a comparação incorreta.

**Sugestão de redação, caso os valores oficiais sejam 3,21 e 3,00 p.p.:**

> “Na validação interna, o erro absoluto médio foi de 3,21 p.p.; na avaliação com graus de degradação ausentes da grade de treinamento, foi de 3,00 p.p. A proximidade entre esses valores sugere que o modelo interpolou os níveis não observados sem perda expressiva de desempenho. Essa interpretação permanece restrita ao intervalo de saúde avaliado e ao ambiente simulado.”

### 1.3 Validação externa de 48 simulações

O próprio Apêndice B informa que a linha “Só-assento” da Tabela 21 não foi reproduzida pelos artefatos preservados. Portanto, ela não deve sustentar frases como “as três validações confirmam” ou “o sistema mantém desempenho estável nas três condições”.

Até que o teste seja reexecutado, usar uma das duas alternativas:

1. **Reexecutar o teste** e atualizar a tabela, a síntese, o resumo e a conclusão; ou
2. **Manter o resultado como histórico**, com marcação visual na tabela e a seguinte formulação:

> “A validação externa de 48 simulações foi confirmada para a configuração de referência, mas não pôde ser reproduzida para a configuração de sensor único. Por esse motivo, a conclusão sobre o sistema final apoia-se apenas na validação interna e na avaliação com graus fora da grade.”

### 1.4 Mistura entre simulador corrigido e simulador anterior

O documento relata uma divergência introduzida na conversão Python: entradas de amortecimento foram utilizadas em posições que deveriam conter coeficientes de rigidez. O texto também informa que parte das tabelas foi produzida antes da correção.

Isso exige uma tabela de rastreabilidade no corpo do trabalho. Recomenda-se incluir uma tabela como a seguinte:

| Resultado | Campanha | Versão do simulador | Correção aplicada? | Pode sustentar a conclusão? |
|---|---|---|---|---|
| Tabela 13 | C | Python corrigido | Sim | Sim, após conferência |
| Tabela 21 | Externa | versão anterior | Não informado/pendente | Não para o sensor único |
| Tabela 22 | Fora da grade | Python corrigido | Sim | Sim, com ressalvas |
| Figuras 9 e 10 | B | versão anterior | Não | Regerar ou retirar |

A banca tende a valorizar essa transparência, mas pode questionar a manutenção de resultados antigos no texto principal. Se uma figura antiga não for indispensável, é preferível removê-la ou substituí-la.

## 2. Redução do tom artificial e aumento da autoria

### 2.1 Características que dão aparência de texto automatizado

O documento usa com frequência uma sequência muito regular: definição, consequência, “ponto determinante”, previsão teórica e confirmação numérica. Esse padrão é claro, mas repetido muitas vezes produz um tom excessivamente uniforme.

Também aparecem expressões abstratas e categóricas, por exemplo:

- “O foco central deste estudo é a exploração de dados...”
- “Uma propriedade do formalismo empregado merece registro...”
- “Este ponto é determinante...”
- “A evidência decisiva...”
- “O resultado mais relevante do ponto de vista prático...”
- “A cadeia completa consome...”
- “O acelerômetro do chassi compra 1,5 p.p. de erro...”

Essas expressões não são incorretas, mas podem ser substituídas por explicações mais diretas e pessoais, especialmente quando descrevem decisões tomadas durante o desenvolvimento.

### 2.2 Princípio de reescrita

Para cada parágrafo, responder a quatro perguntas:

1. **O que foi feito?**
2. **Com quais dados ou condições?**
3. **O que foi observado?**
4. **Qual é o limite dessa observação?**

Essa sequência produz uma escrita mais natural e dificulta generalizações indevidas. Também ajuda a mostrar que o autor compreende o percurso experimental, em vez de apenas apresentar uma narrativa pronta.

### 2.3 Exemplos de reescrita

| Formulação atual | Problema | Formulação sugerida |
|---|---|---|
| “O estudo da dinâmica vertical veicular é um campo consolidado, porém em constante evolução frente à crescente digitalização...” | Abertura genérica e ampla; não apresenta o problema específico | “Este trabalho trata do diagnóstico da suspensão a partir da vibração medida no assento. O problema combina a dinâmica vertical do veículo, a resposta do ocupante e a variabilidade do perfil da via.” |
| “O foco central deste estudo é a exploração de dados provenientes de sensoriamento de vibração...” | Substantivos abstratos e pouca informação operacional | “A proposta utiliza a aceleração vertical do assento para estimar a saúde da suspensão e a classe de rugosidade da via.” |
| “A transposição desta tecnologia para o setor automotivo impõe desafios analíticos significativamente superiores.” | Afirmação forte e genérica | “No veículo, a resposta medida depende simultaneamente da velocidade, da rugosidade da via e do estado da suspensão. Essa combinação dificulta separar a contribuição de cada fator.” |
| “Uma propriedade do formalismo empregado merece registro...” | Metacomentário desnecessário | “A simetria das matrizes de massa, amortecimento e rigidez foi usada como teste de montagem do modelo.” |
| “Este ponto é determinante para o Estágio 1...” | Tom enfático antes da explicação | “Essa definição explica por que a amplitude do sinal é necessária para classificar a via no primeiro estágio.” |
| “A evidência decisiva...” | Certeza excessiva para simulação | “O teste mais informativo para essa questão foi a avaliação com níveis de saúde ausentes do treinamento.” |
| “O acelerômetro do chassi compra 1,5 p.p. de erro...” | “Comprar erro” é coloquial e inadequado em texto acadêmico | “A inclusão do acelerômetro do chassi reduziu o erro absoluto médio em 1,5 p.p.” |
| “O custo marginal de hardware não é apenas baixo, é nulo.” | Frase de efeito; um telefone e sua fixação ainda têm custo e limitações | “Na configuração simulada, não foi necessário acrescentar um sensor dedicado ao veículo. Essa conclusão não inclui o custo nem os efeitos da fixação do telefone.” |
| “A cadeia completa consome 5 ms...” | Pode soar como promessa de implantação | “Na implementação testada, o processamento de um ensaio de 30 s levou aproximadamente 5 ms em um núcleo de processador convencional. Esse valor não inclui aquisição, comunicação ou processamento em um aplicativo móvel.” |

## 3. Pontos de linguagem e padronização

### 3.1 Português técnico

- Substituir “full car” por **modelo de veículo completo** na primeira ocorrência e manter o termo em inglês apenas entre parênteses, se necessário.
- Usar “graus de liberdade” por extenso na primeira ocorrência e “GL” depois.
- Preferir “saúde da suspensão” ou “fator de saúde” de modo consistente. “Grau de degradação” e “integridade” não devem alternar sem definição.
- Definir se o alvo é **saúde**, **integridade** ou **degradação**. Se a variável for saúde, deixar claro que 100% representa a condição nominal e 50% a maior degradação avaliada.
- Usar “pontos percentuais” para diferenças entre porcentagens. Reservar “porcentagem” para proporções.
- Padronizar “via”, “pista” e “estrada”. Escolher um termo principal e explicar os sinônimos apenas uma vez.
- Evitar “sinal bruto” quando o sinal já passou por filtragem, janelamento ou reamostragem. Informar exatamente o pré-processamento.
- Escrever “validação cruzada leave-one-out” ou “validação cruzada deixando uma observação de fora” e explicar a unidade deixada de fora: janela, simulação ou campanha.

### 3.2 Siglas e termos em inglês

A nomenclatura está extensa e inclui siglas de modelos que não compõem o sistema final. Isso pode dar a impressão de escopo maior do que o efetivamente executado. Sugere-se separar:

- **Siglas utilizadas no texto principal:** ISO, MFCC, PSD, RMS, GL, DoE, FFT e p.p.;
- **Modelos avaliados:** Ridge, Random Forest, PINN, LSTM e NARX;
- **Siglas apenas mencionadas na revisão da literatura:** manter somente se forem necessárias para compreender a comparação.

Na primeira ocorrência, apresentar o termo em português e a expressão original em itálico ou entre parênteses. Depois, usar uma única forma.

### 3.3 Títulos e legendas

Os títulos das tabelas e figuras são informativos, mas alguns estão longos demais e contêm conclusões. A legenda deve dizer o que a figura mostra; a interpretação deve ficar no parágrafo seguinte.

Em vez de:

> “Figura 22 — Resposta a valores nunca vistos: a regressão produz uma nuvem contínua ao longo da diagonal; a classificação produz faixas horizontais.”

Preferir:

> “Figura 22 — Predições dos modelos para níveis de saúde ausentes da grade de treinamento.”

No texto, explicar:

> “A regressão produziu valores distribuídos ao longo da diagonal, enquanto o classificador apresentou seis faixas horizontais, correspondentes aos níveis disponíveis no treinamento.”

## 4. Revisão por capítulo

### Introdução

A introdução apresenta bem o problema, mas começa com contextualização ampla demais. Recomenda-se iniciar pela situação concreta: **a suspensão altera a vibração medida, mas a mesma vibração também depende da via e da velocidade**. Em seguida, apresentar a lacuna, o objetivo e a contribuição.

A afirmação de que amortecedores desgastados “comprometem a segurança ativa” deve ser usada com cuidado. Se as referências citadas comprovam apenas alteração de estabilidade e dirigibilidade, escrever exatamente isso, sem ampliar para uma consequência de segurança que não foi medida.

A pergunta de pesquisa está clara, mas o texto deve explicar que “sem instalar sensor no veículo” não significa ausência de qualquer dispositivo de aquisição. O uso de telefone sobre o assento continua dependendo de fixação, orientação, taxa de amostragem e acesso à velocidade.

### Fundamentação teórica

A fundamentação é detalhada e tecnicamente rica, porém alguns parágrafos parecem mais próximos de uma nota de auditoria do que de um capítulo teórico. A discussão sobre a matriz de rigidez e a conversão de código é importante, mas deve ser deslocada para a metodologia ou para uma seção de verificação do modelo.

A seção sobre MFCC é uma das partes mais fortes do trabalho. Para torná-la mais autoral, explicar com maior clareza por que o descritor foi mantido apesar de ter origem no reconhecimento de fala: **não por analogia superficial com áudio, mas porque o objetivo é compactar a distribuição da energia espectral em bandas**.

Evitar frases como “o logaritmo separa a excitação da via da resposta do sistema” se essa separação não for demonstrada matematicamente. Uma formulação mais segura seria:

> “O logaritmo reduz a influência da escala de energia e transforma relações multiplicativas em diferenças aditivas. Neste trabalho, essa transformação foi usada para representar a forma do envelope espectral, não para separar perfeitamente a contribuição da via e a da suspensão.”

### Metodologia

Esta seção deve deixar mais explícita a unidade de análise. Em diferentes passagens aparecem simulações, quadros, sequências e campanhas. O leitor precisa saber, em cada etapa, se o modelo recebe:

- uma janela;
- todos os quadros de uma simulação;
- atributos agregados por simulação; ou
- uma campanha inteira.

Também é importante declarar, em uma tabela única, quais fatores foram sorteados e quais foram fixados. Isso ajuda a banca a entender por que um teste pode generalizar para novos perfis, mas não necessariamente para novas velocidades ou novos ocupantes.

### Resultados

Separar melhor **resultado**, **interpretação** e **limitação**. Em várias passagens os três aparecem na mesma frase, o que aumenta o tom de certeza. Uma estrutura mais clara seria:

> “O erro absoluto médio foi de X p.p. no conjunto de teste. Esse valor foi menor que o observado nos demais modelos avaliados sob o mesmo particionamento. A comparação, contudo, não deve ser extrapolada para as campanhas produzidas com a versão anterior do simulador.”

Não usar “confirmou” quando o teste apenas “sugeriu”, “indicou” ou “foi compatível com”. Reservar “confirmou” para verificações diretamente reproduzidas.

O texto deve distinguir três afirmações:

1. **O modelo interpolou níveis de saúde dentro do intervalo simulado.**
2. **O modelo generalizou para perfis de via não usados no treinamento.**
3. **O método funciona em um veículo real.**

As duas primeiras podem ser sustentadas por simulação, com ressalvas. A terceira não pode ser afirmada com os dados atuais.

### Conclusão

A conclusão deve ser mais curta e menos promocional. O texto atual repete detalhes de implementação e apresenta a configuração final como pronta para operação. Recomenda-se concentrar a conclusão em quatro pontos: resposta à pergunta de pesquisa, principal resultado quantitativo, contribuição metodológica e limitações que impedem a generalização para campo.

**Versão sugerida para o núcleo da conclusão:**

> “Nas condições simuladas, foi possível estimar a saúde da suspensão dianteira esquerda a partir da aceleração vertical do assento e da velocidade longitudinal, sem fornecer previamente a classe da via ao segundo estágio. O modelo de Ridge apresentou erro absoluto médio de [NÚMERO OFICIAL] p.p. no conjunto de teste e [NÚMERO OFICIAL] p.p. para os níveis de saúde ausentes da grade de treinamento. Esses resultados indicam capacidade de interpolação dentro do intervalo de 50% a 100% de saúde e para os perfis de via incluídos no delineamento.
>
> A principal contribuição foi mostrar que a representação espectral baseada em MFCC foi mais informativa do que os descritores estatísticos testados. No entanto, a evidência ainda é exclusivamente numérica. O modelo de degradação, a massa do ocupante, a fixação do telefone, o ruído de medição e os regimes transientes não foram validados experimentalmente. Assim, o método deve ser interpretado como uma solução promissora para diagnóstico baseado em simulação, e não como um sistema já validado para uso veicular.”

## 5. Recomendações para parecer mais autoral

O texto ficará naturalmente mais autoral se incluir decisões e dificuldades reais do desenvolvimento. O autor pode acrescentar, quando forem verdadeiras, informações como:

- por que a conversão para Python foi necessária;
- qual foi a primeira hipótese sobre RMS e por que ela não funcionou;
- como foi identificado o problema de agrupamento das sementes;
- por que o modelo de sensor único foi escolhido mesmo apresentando erro maior;
- qual foi o critério usado para excluir LSTM e NARX;
- quais resultados mudaram depois da correção do simulador;
- quais verificações ainda não puderam ser realizadas.

Esses relatos não devem virar um diário informal. Devem ser escritos como decisões metodológicas. Por exemplo:

> “A primeira versão do delineamento sorteava uma realização de via para cada simulação. Esse procedimento dificultava separar o efeito da degradação da variabilidade da via. Por isso, a realização foi mantida fixa dentro de cada grupo formado por classe e velocidade, enquanto o fator de saúde era variado.”

Essa passagem é mais convincente do que uma justificativa genérica sobre “rigor técnico”, porque mostra o problema, a decisão e a consequência.

## 6. Checklist de revisão antes da entrega

### Coerência dos resultados

- [ ] O resumo e o abstract apresentam os mesmos números.
- [ ] A conclusão usa apenas resultados reproduzidos.
- [ ] Todas as diferenças aritméticas foram recalculadas.
- [ ] As Tabelas 13, 21, 22, 23 e 24 usam a mesma definição de erro.
- [ ] Cada figura informa a campanha e a versão do simulador.
- [ ] Resultados anteriores à correção do simulador foram removidos, atualizados ou marcados como históricos.
- [ ] O intervalo de confiança do Estágio 1 está preenchido.
- [ ] Não existem símbolos ou equações ausentes na versão final do PDF.

### Método e validade

- [ ] Está indicado quais variáveis foram usadas no treinamento e quais foram usadas apenas para gerar os dados.
- [ ] Está claro se o teste é feito por simulação, quadro, janela, semente ou campanha.
- [ ] A separação entre perfis de via de treinamento e teste está demonstrada.
- [ ] A separação entre velocidades vistas e não vistas está descrita sem contradição.
- [ ] A validação externa do sensor único foi reexecutada ou retirada das conclusões.
- [ ] A equivalência MATLAB–Python é descrita como conferência estrutural, caso não haja comparação ponto a ponto das séries.
- [ ] O texto não afirma validação em campo.

### Estilo

- [ ] Foram removidas aberturas genéricas e frases de efeito.
- [ ] Cada parágrafo apresenta uma ideia principal.
- [ ] Os verbos estão preferencialmente na voz ativa.
- [ ] “Sugere”, “indica” e “é compatível com” são usados quando a evidência é indireta.
- [ ] “Confirma” é reservado para resultados reproduzidos.
- [ ] Termos como “determinante”, “decisivo”, “robusto” e “viável” foram acompanhados da condição em que se aplicam.
- [ ] As legendas descrevem as figuras sem antecipar toda a interpretação.
- [ ] A conclusão não promete implantação prática além do que foi testado.

## Parecer final

O TCC tem potencial para uma boa defesa porque apresenta uma pergunta objetiva, uma abordagem tecnicamente articulada e uma preocupação incomum com a auditabilidade dos resultados. O maior risco é a presença de inconsistências que o próprio texto já identifica, especialmente a diferença entre métricas do resumo e do abstract, a validação externa não reproduzida e a mistura de campanhas com versões diferentes do simulador.

Depois de corrigir esses pontos, a revisão de estilo deve buscar **clareza, especificidade e responsabilidade na interpretação**, e não simplesmente tornar o texto menos formal. Um texto acadêmico autoral não precisa parecer coloquial; ele precisa mostrar com precisão o que foi feito, o que foi observado e até onde os dados permitem concluir.

## Referência analisada

[1]: /home/ubuntu/upload/TCC_Gabriel_Mozel.pdf "TCC_Gabriel_Mozel.pdf — documento fornecido para revisão"

> Observação: este relatório não substitui a conferência final das normas da UFRGS, do curso e da ABNT, nem a verificação dos resultados diretamente nos scripts e arquivos de métricas.
