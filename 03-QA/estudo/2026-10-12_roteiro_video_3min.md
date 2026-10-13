# Roteiro: vídeo de 3 minutos sobre o TCC

Texto para ser falado em primeira pessoa. Cada bloco traz o tempo aproximado, a fala e, em
**Na tela**, a sugestão do que mostrar. As figuras citadas são as do PDF
(`01-Documentacao/LaTeX/TCC_Gabriel_Mozel.pdf`).

A fala tem 437 palavras. Num ritmo calmo de apresentação, de 140 a 150 palavras por minuto, isso
dá de 2 min 55 s a 3 min 7 s (ver a nota no fim).

---

## 0:00 – 0:20 · O problema

> **Na tela:** você falando; depois, imagem de um amortecedor ou de um carro em estrada irregular.

Quando foi a última vez que alguém verificou os amortecedores do seu carro? Molas e
amortecedores se desgastam devagar, sem avisar. Hoje a troca é decidida pela quilometragem ou
pela impressão do mecânico. Assim, às vezes se jogam fora peças boas, e às vezes se continua
rodando com peças que já prejudicam a estabilidade do carro.

## 0:20 – 0:40 · A pergunta

> **Na tela:** título do trabalho, seu nome, UFRGS e o orientador.

Meu nome é Gabriel Mozel. No meu trabalho de conclusão em Engenharia Mecânica na UFRGS,
orientado pelo professor Herbert Gomes, eu parti de uma pergunta. Todo celular tem um
acelerômetro. Será que dá para estimar o quanto a suspensão está gasta só com a vibração medida
no banco, com o carro andando, e sem saber em que tipo de estrada ele está?

## 0:40 – 1:25 · Como eu fiz

> **Na tela:** Figura 1 (modelo de 20 graus de liberdade); depois a Figura 3 (espectro migrando
> de 1,8 para 1,4 Hz).

O trabalho é numérico. Usei um modelo de vinte graus de liberdade, que junta o carro completo e
o corpo do motorista, e simulei catorze mil e quatrocentas viagens. As estradas seguem a norma
ISO 8608, do asfalto bom ao degradado, entre 20 e 120 quilômetros por hora. A degradação reduz
juntas a rigidez da mola e o amortecimento da suspensão dianteira esquerda, até a metade do
valor original.

O detalhe importante é que esse desgaste quase não muda a intensidade da vibração. O que muda é
onde a energia aparece no espectro: ela desce de cerca de 1,8 para 1,4 hertz. Por isso descrevi
o sinal com coeficientes cepstrais em escala mel, os MFCC, uma técnica do reconhecimento de voz
que eu adaptei para a faixa de meio a cinquenta hertz.

## 1:25 – 2:10 · Os resultados

> **Na tela:** Figura 4 (a cascata de dois estágios); depois a Tabela 7.

O sistema funciona em cascata. Primeiro, uma regressão logística descobre o tipo de estrada.
Depois, uma regressão de Ridge estima a saúde da suspensão, levando em conta a estrada prevista.

Testei em 864 simulações com estradas e velocidades que o modelo nunca tinha visto. O tipo de
estrada foi identificado corretamente em todos os casos, e a saúde da suspensão foi estimada
com erro médio de 3,2 pontos percentuais. E esse modelo simples ganhou de Random Forest, de
redes LSTM e NARX e de redes informadas pela física.

## 2:10 – 2:35 · O que aprendi

> **Na tela:** Figura 7 (erro ao longo da varredura de velocidade).

Duas descobertas me surpreenderam. A primeira: treinar só com algumas velocidades fixas parecia
suficiente, mas entre essas velocidades o erro ficou mais de vinte vezes maior. Foi preciso
treinar com velocidades contínuas. A segunda: o sistema percebe principalmente a perda de
rigidez. Um amortecedor que perde só o amortecimento passa despercebido.

## 2:35 – 3:00 · Fechamento

> **Na tela:** você falando; no fim, título e contato.

Os dados são de simulação, então o próximo passo é testar num carro de verdade, com um celular
bem preso ao banco. Mas o resultado mostra que um único sensor, como o que já existe em
qualquer celular, carrega informação suficiente para acompanhar a saúde da suspensão. Obrigado!

---

## Notas para a gravação

- **Tempo.** Lida pela mesma voz sintética do audiolivro, que é rápida (cerca de 165 palavras por
  minuto), a fala deu 2 min 38 s. Falando com calma, fica perto de 3 min. Se passar, os cortes
  mais fáceis são a frase sobre os MFCC virem do reconhecimento de voz (0:40–1:25) e a lista de
  modelos superados (1:25–2:10), que juntas economizam de 10 a 15 s.
- **Números arredondados.** O texto diz 3,186 pontos percentuais. No vídeo, 3,2 é suficiente.
  "Identificado corretamente em todos os casos" vale para o teste de 864 simulações; na
  validação cruzada a acurácia foi de 99,907 %.
- **O que não dizer.** Não diga que o sistema funciona com o celular no bolso nem que detecta
  amortecedor gasto. O texto diz o contrário nas Seções 6.2 e 6.6.
