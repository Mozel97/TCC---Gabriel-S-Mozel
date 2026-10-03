# Relatório de revisão — versão de 20 páginas em LaTeX

| | |
|---|---|
| **Trabalho** | *Análise de vibrações utilizando machine learning para detecção de degradação de suspensão veicular* — Gabriel S. Mozel |
| **Versão examinada** | `Template_Monografia_TCC____Eng__MEC_UFRGS/`, sete capítulos, corpo em 20 páginas, 02/10/2026 |
| **Versões anteriores** | artefato de 85 páginas; relatórios Manus, V1 e V2 de 15/09 |
| **Critério** | `Revisor/prompt.txt`: exige número e física, separa o demonstrado do afirmado, rejeita limitação citada como se fosse limitação respondida, e concede o ponto quando a resposta é quantitativa |

> **Nota sobre o contexto do prompt.** O `prompt.txt` descreve a versão de 85
> páginas e está desatualizado em dois pontos que o aluno pode e deve corrigir em
> voz alta: o passo de integração é de **1 ms**, não de 0,5 ms, e o amortecimento
> **não é de Rayleigh**. Ambos são detalhados abaixo.

---

## Parecer em um parágrafo

A versão curta é substancialmente mais defensável que a longa, e por uma razão
específica: o eixo A, a conflação entre rigidez e amortecimento, saiu do silêncio.
Era o ataque sobre o qual o prompt mandava pressionar mais forte, por não constar
das limitações, e agora está declarado na Seção 3.4 e **quantificado** na Seção
6.3. Isso vale o ponto. Em compensação, a concessão abre um problema novo que o
texto não resolve: o trabalho é motivado por amortecedor desgastado e admite não
enxergar amortecedor desgastado. Três eixos continuam intocados, e um deles
regrediu em relação à versão longa, porque a limitação sobre a via gaussiana
estacionária foi perdida no corte. **Veredito: revisão maior.**

---

## 1. Eixo por eixo

### A. O mecanismo, conflação entre k e c — **PONTO CONCEDIDO, com ressalva grave**

O que a versão anterior não dizia, esta diz. A Seção 3.4 declara o defeito como
idealizado, nomeia quais falhas reais afetam qual parâmetro (vazamento de óleo e
perda de gás no amortecimento, fadiga de mola na rigidez, folgas introduzindo não
linearidade) e remete a generalização à lista de limitações. A Seção 6.3 faz o que
o examinador exigia, a decomposição:

| Condição imposta | O que o sistema lê |
|---|---|
| só rigidez a 50 % | 56,1 % de saúde |
| só amortecimento a 50 % | **97,2 %** de saúde |
| só rigidez a 75 % | 77,0 % |
| só amortecimento a 75 % | 95,4 % |

E acrescenta o detalhe que mais convence, por ser contraintuitivo: com só o
amortecimento degradado o RMS do assento **sobe** 16 %, e mesmo assim o modelo lê
suspensão saudável. Isso é resposta quantitativa e fisicamente ancorada. Concedido.

**A ressalva, que é séria.** A Seção 1 motiva o trabalho citando
\citeonline{guba2006} e \citeonline{beduk2013}, ambos sobre o efeito de
**amortecedores desgastados** na frenagem e na estabilidade. O método declara, na
Seção 6.3, que não detecta amortecedor desgastado. A motivação e a capacidade
demonstrada apontam para falhas diferentes, e o texto não reconcilia as duas em
nenhum lugar. Um examinador vai ler a Introdução, ler a Seção 6.3 e perguntar por
que o trabalho se justifica por um problema que ele não resolve. Isso não se
conserta com mais uma limitação: exige um parágrafo na Introdução dizendo que o
estudo trata da perda conjunta de capacidade elástica e dissipativa, e não do
desgaste isolado de amortecedor, ou exige trocar a motivação.

### B. Linearidade e Newmark — **dois pontos concedidos, um flanco aberto**

**Concedido, primeiro.** O prompt pressupõe amortecimento de Rayleigh e constrói
sobre isso o argumento de que o modelo "por construção não pode se comportar mal".
A Seção 3.1 derruba a premissa: a matriz de amortecimento é montada de
amortecedores discretos, não é proporcional, os modos são complexos, e o texto diz
explicitamente que a hipótese proporcional não é usada em etapa alguma. O aluno
ganha essa troca, e deve dizê-lo sem rodeio.

**Concedido, segundo.** O passo é de 1 ms, não de 0,5 ms. O código usa `dt = 0.001`
e o texto concorda.

**O flanco.** A justificativa do passo mudou de critério entre as versões, e
enfraqueceu. A Seção 3.3 agora o ancora na **banda de análise**, modos até 50 Hz,
com vinte pontos por período na extremidade superior. Mas o mesmo parágrafo afirma
que a convergência se dá "em torno de dez pontos por período do **modo mais alto
efetivamente excitado**", e não diz qual modo é esse. Se existir um modo em torno
de 114 Hz no modelo biodinâmico, como a versão longa indicava, 1 ms dá cerca de 8,8
pontos por período, **abaixo do critério que o próprio texto enuncia**. O aluno
precisa nomear a frequência do modo mais alto excitado e mostrar o número, ou
remover a frase dos dez pontos por período, que hoje trabalha contra ele.

**Não respondido.** A justificativa da linearidade **para o caso degradado**, que é
onde a não linearidade é pior. A Seção 6.7 declara o modelo linear e sem perda de
contato nem batentes, mas declarar não é responder. Um amortecedor degradado gera
harmônicos e intermodulação; o MFCC é descritor de envelope espectral e pressupõe o
quadro modal. Falta uma estimativa, ainda que de ordem de grandeza, do que o
descritor faz diante disso.

### C. Interface entre sensor e assento — **o maior vão, parcialmente coberto**

A Seção 6.3 traz o número que faltava: o Estágio 2 lê nível de energia a cerca de
**16 pontos percentuais de saúde por decibel**. Isso é mais do que a versão longa
oferecia e cobre ganho de sensor, pressão de pneu, carga e massa do ocupante, com
viés previsto dentro de dois pontos percentuais.

**Mas o texto estende essa cobertura além do que ela alcança.** A limitação diz que
"ganho do sensor, **forma de fixação**, pressão dos pneus e massa transportada
deslocam o resultado", sugerindo que a regra de 16 p.p. por decibel vale também
para a fixação. Não vale. A regra descreve mudança de **nível**; uma montagem
compliante é mudança de **forma** da função de transferência. Um telefone de 0,2 kg
sobre espuma automotiva tem ressonância e fator de qualidade que caem dentro da
faixa de 1 a 5 Hz, exatamente onde vive a assinatura da degradação. Nenhuma
estimativa de $H_{\text{mont}}(\omega)$ aparece no trabalho. Ruído branco aditivo,
verificado na Seção 5.8, não é substituto para uma transferência ressonante
multiplicativa que remodela a banda diagnóstica.

**Ausente por completo: qual assento.** O banco ocupado e o banco vazio são
sistemas diferentes. Os modos que o método usa têm participação do modelo
biodinâmico; num banco de passageiro vazio, lugar natural para apoiar um telefone,
a cadeia do ocupante não existe e a função de transferência não é aquela com que o
modelo foi treinado. O texto não menciona a hipótese em lugar nenhum, e a conclusão
fala em "telefone posicionado no assento" sem dizer qual.

### D. A cascata — **PONTO CONCEDIDO**

A Seção 6.5 é a melhor página do trabalho do ponto de vista de arguição. Ela não
esconde o resultado ruim, ela o disseca: 6,53 pontos percentuais na cadeia completa
contra 3,19 do teste interno, com a causa identificada em duas das 48 condições,
ambas a 20 km/h, nas quais o Estágio 1 errou a classe e o Estágio 2 explodiu para
cerca de 90 pontos percentuais em cada caso. Excluídas essas duas, 2,70. Isso é
exatamente a quantificação que o examinador pede, e mostra que o aluno entende a
fragilidade da própria arquitetura.

**Aberto.** Dois pontos do eixo D continuam sem resposta. Primeiro, o confundimento
do **Estágio 1**: pressão de pneu e carga alteram o RMS de marcha na mesma ordem de
um degrau de classe ISO, que é fator dois; o trabalho quantifica o efeito disso
sobre a leitura de nível do Estágio 2, mas não sobre a **decisão de classe** do
Estágio 1, que é onde o erro de 90 pontos percentuais nasce. Segundo, não há defesa
do repasse **duro** da classe. Uma classificação errada é um salto descontínuo;
propagar a probabilidade do Estágio 1 em vez do vetor um-de-quatro é a alternativa
óbvia e o texto não explica por que não o faz.

### E. Massa e postura do ocupante — **NÃO RESPONDIDO**

A Seção 6.3 trata a massa do ocupante como fator de **nível**, com viés dentro de
dois pontos percentuais. O ataque é outro: os modos diagnósticos têm participação
dos graus de liberdade do ocupante, de modo que a massa dele desloca **os próprios
modos** com que se diagnostica. A pergunta que o trabalho não responde é direta:
quanto o modo de corpo desloca entre um ocupante de 60 kg e um de 110 kg, e como
esse deslocamento se compara ao que o texto atribui à queda de saúde de 100 para
50 %, que a Tabela 2 põe em 1,50 para 1,06 Hz? Se forem da mesma ordem, degradação
e ocupante estão confundidos, e o treinamento com um único ocupante de 91,3 kg está
calibrado para um corpo. A Tabela 2 já existe; o cálculo análogo para massa de
ocupante é uma solução do mesmo problema de autovalores.

### F. Validade externa — **NÃO RESPONDIDO, e houve regressão**

Um veículo está declarado na Seção 6.7. Nenhuma transferência entre veículos é
mostrada, o que é aceitável para um TCC desde que o título não prometa o contrário.

**A regressão.** Na condensação para 20 páginas, a limitação sobre a via
**gaussiana estacionária** desapareceu da lista. A versão longa a declarava. Hoje a
Seção 3.2 descreve a síntese por superposição de harmônicas com fases sorteadas,
mas em nenhum momento o trabalho registra que isso exclui buraco, junta de
dilatação e tampa de bueiro, eventos impulsivos não gaussianos que dominam
episodicamente a faixa de 1 a 5 Hz, que é a faixa diagnóstica.

Agravante que o texto entrega sozinho: a Seção 4.3 agrega os quadros por **média e
desvio padrão**. A média não rejeita valor atípico. Um único buraco dentro de um
quadro de 5 s contamina o descritor daquele quadro e, pela média, contamina a
estimativa do registro. Mediana ou média aparada seriam a escolha robusta, e o
trabalho não discute a alternativa. Esse é um ponto em que o aluno pode converter
crítica em contribuição, porque o conserto é barato.

### G. Operação não estacionária, o confundimento da rolagem — **NÃO RESPONDIDO**

A Seção 6.7 diz "sem curva, frenagem ou aceleração longitudinal", e para aí. O
argumento forte não é tratado: o assento está fora da linha de centro, de modo que
lê rolagem, e a rolagem é excitada por curva com intensidade muito maior do que
pela rugosidade da via. A hipótese de trajetória retilínea exclui precisamente a
entrada que saturaria o melhor canal diagnóstico. Em uso real com telefone, uma
janela de 30 s em linha reta e velocidade constante é hipótese forte, e o trabalho
não a defende nem estima com que frequência ela ocorre.

Há aqui uma oportunidade que o texto desperdiça: o telefone tem acelerômetro de
três eixos e giroscópio. Usá-los para **detectar e descartar** janelas com curva ou
frenagem, e para resolver a orientação desconhecida pela projeção da gravidade, é a
resposta natural. Não está nem nos trabalhos futuros.

### H. Verificação e verificabilidade — **PONTO CONCEDIDO**

A Seção 4.1 faz o que a versão anterior não fazia com clareza: diz que a conferência
foi de código, parâmetro a parâmetro e matriz a matriz, com a simetria como condição
necessária; diz que a comparação por execução **não** foi feita e está fora do
escopo; e nomeia as duas divergências deliberadas, o passo de 1 ms e a massa de
32,697 kg contra 62,697 kg, para que quem rode o MATLAB não as atribua a erro de
conversão. É honesto e é específico.

A Validação 2, que o prompt mandava riscar por ser irreproduzível, **foi
reexecutada** e aparece na Seção 6.5 com 6,53 pontos percentuais, incluindo a linha
de sensor único que antes nunca havia sido rodada. O ataque H perdeu o alvo.

A frase de uma linha que o examinador exige está na Seção 7: "Nos cenários numéricos
avaliados, a resposta é afirmativa". Aceita.

---

## 2. Veredito

### (i) Decisão

**Revisão maior.** Não por erro de física nem de método, e sim por três razões, em
ordem de peso:

1. a Introdução se justifica por uma falha que a Seção 6.3 declara indetectável;
2. os eixos E, F e G não têm resposta quantitativa, e o F regrediu em relação à
   versão longa;
3. a Seção 3.3 enuncia um critério de passo de integração que ela própria pode não
   satisfazer, por não nomear o modo mais alto excitado.

Nada disso exige experimento novo. Um cálculo de autovalores para duas massas de
ocupante, uma frase na Introdução, a reinserção de uma limitação e a nomeação de uma
frequência resolvem os três.

### (ii) As três passagens mais fracas, citadas do texto

1. Seção 6.7, limitação 3: *"A estimativa depende do nível de energia do sinal, de
   modo que ganho do sensor, **forma de fixação**, pressão dos pneus e massa
   transportada deslocam o resultado."* A fixação não pertence a essa lista. As
   outras três mudam o nível, e a regra de 16 p.p. por decibel as cobre. A fixação
   muda a forma da função de transferência, e nenhuma regra do trabalho a cobre. A
   frase empresta credibilidade quantitativa a um caso que não a tem.

2. Seção 3.3: *"o erro sobre a aceleração do assento estabiliza em torno de dez
   pontos por período do modo mais alto efetivamente excitado, condição atendida com
   folga pelo passo adotado."* "Com folga" é adjetivo, não número, e o modo não é
   nomeado. Como está, o aluno fornece ao examinador o critério e esconde o valor
   que o verifica.

3. Seção 1, segundo parágrafo: a motivação por amortecedores desgastados, apoiada em
   duas referências, sem nenhuma ressalva de que o defeito modelado é outro. O leitor
   só descobre na página 18.

### (iii) As três perguntas a dominar antes da defesa

1. **"Seu trabalho se motiva por amortecedor gasto e admite não enxergar amortecedor
   gasto. O que exatamente você está propondo medir?"** A resposta honesta existe: o
   método mede a perda conjunta de capacidade elástica e dissipativa de um canto, que
   é o que a Equação 4 define, e serve como indicador de estado do conjunto mola mais
   amortecedor, não como detector de falha de amortecedor. Essa frase precisa estar na
   Introdução, não só na cabeça do aluno.

2. **"Quanto o modo de corpo desloca entre um ocupante de 60 e de 110 kg, comparado
   aos 1,50 para 1,06 Hz que você atribui à degradação?"** Hoje não há resposta. É um
   problema de autovalores com duas massas trocadas, da mesma natureza do que gerou a
   Tabela 2.

3. **"Qual é a frequência do modo mais alto efetivamente excitado, e quantos pontos
   por período o passo de 1 ms dá nele?"** Pergunta de uma linha, com resposta de uma
   linha, e hoje o texto não a oferece.

### (iv) O que este trabalho faz melhor que a maioria

Ele publica os números que o enfraquecem. A Seção 6.3 relata que o sistema lê 97,2 %
de saúde quando o amortecedor está a 50 %, e a Seção 6.5 relata a validação em
cadeia completa com 6,53 pontos percentuais, quase o dobro do resultado de vitrine,
e identifica as duas condições responsáveis em vez de omitir o caso. A maioria das
monografias que examino relata o melhor número de cada experimento e silencia sobre
o resto. Um trabalho que sabe declarar com precisão o que não faz é mais fácil de
defender do que um que afirma tudo, e esse hábito, aqui, já sobreviveu a três
rodadas de revisão.

---

## 3. Ações, em ordem de retorno

| # | Ação | Onde | Custo |
|---|---|---|---|
| 1 | Parágrafo reconciliando a motivação com o defeito modelado | Seção 1 | 15 min |
| 2 | Nomear o modo mais alto excitado e dar os pontos por período | Seção 3.3 | 15 min, mais a consulta ao resultado modal |
| 3 | Retirar "forma de fixação" da limitação de nível e criar limitação própria para a montagem | Seção 6.7 | 10 min |
| 4 | Reinserir a limitação da via gaussiana estacionária, sem buraco nem junta | Seção 6.7 | 10 min |
| 5 | Registrar a agregação por média como escolha não robusta a evento impulsivo, e a mediana como trabalho futuro | Seções 4.3 e 7 | 15 min |
| 6 | Deslocamento modal para 60 e 110 kg de ocupante, ao lado da Tabela 2 | Seção 3.4 ou 6.3 | 1 h, reaproveitando o solver |
| 7 | Rolagem excitada por curva como limitação própria, e giroscópio para gatilho de janela nos trabalhos futuros | Seções 6.7 e 7 | 15 min |

Os itens 1 a 5 e 7 são texto. Só o 6 exige rodar algo, e reaproveita código que já
existe.

> Este relatório não substitui a conferência das normas da UFRGS e da ABNT.
