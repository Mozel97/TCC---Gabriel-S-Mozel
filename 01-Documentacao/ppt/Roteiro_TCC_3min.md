# Roteiro: Meu TCC em 3 minutos

Slides: `TCC_3min_Gabriel_Mozel.pptx`. A mesma fala está nas anotações de cada slide.
Tempo total: 2:55, com 5 s de folga até o limite de 3:00. O ritmo é de cerca de 2,3 palavras por segundo, que é uma fala calma.

| Tempo | Slide | Fala |
|---|---|---|
| 0:00 a 0:09 | 1. Título (sem a sua imagem) | Olá! Sou o Gabriel Mozel, de Engenharia Mecânica da UFRGS, e este é o meu TCC, orientado pelo professor Herbert Gomes. |
| 0:09 a 0:34 | 2. A suspensão se desgasta em silêncio | A suspensão liga as rodas ao carro: são as molas e os amortecedores que absorvem os buracos. Com o uso, ela se desgasta aos poucos, e o motorista quase não percebe. Assim, peças boas são trocadas cedo demais, ou o carro roda com a suspensão comprometida. E o carro até tem sensores, mas os dados ficam com o fabricante. |
| 0:34 a 0:58 | 3. A ideia: escutar a vibração do banco | Mas quase todo mundo tem um sensor de vibração no bolso: o acelerômetro do celular. Minha ideia foi prender esse sensor no banco e escutar a vibração. Com o desgaste, a vibração fica mais lenta: o pico cai de 1,8 para 1,4 hertz. O desafio é separar o que é desgaste do que é a própria estrada. |
| 0:58 a 1:25 | 4. Um carro virtual para testar a ideia | Como ainda não dava para testar num carro de verdade, eu montei um carro virtual: um modelo de computador do veículo com o motorista sentado. Nele, simulei mais de quatro mil viagens de trinta segundos, em quatro tipos de estrada, do asfalto bom ao muito irregular, de vinte a cento e vinte quilômetros por hora, com a suspensão da frente indo de nova até metade da rigidez. |
| 1:25 a 1:53 | 5. Como o sistema decide, em duas etapas | O sistema funciona em duas etapas. Primeiro, a vibração vira uma espécie de impressão digital: vinte números, calculados com a mesma técnica usada para reconhecer a voz. Com eles e a velocidade, a primeira etapa reconhece o tipo de estrada. Sabendo a estrada, a segunda etapa estima a integridade da suspensão em porcentagem: cem por cento é nova, e cinquenta é metade da rigidez. |
| 1:53 a 2:28 | 6. Resultado em estradas nunca vistas | Eu testei o sistema em mais de oitocentas viagens, com estradas e velocidades que ele nunca tinha visto. Ele acertou o tipo de estrada em todas. E, na integridade, errou em média uns três pontos: com a suspensão em setenta por cento, ele diz algo entre sessenta e sete e setenta e três. Funciona até em níveis que ele nunca viu, seguindo a linha ideal. E, curiosamente, o modelo mais simples, linear, foi melhor que a rede neural. |
| 2:28 a 2:55 | 7. O que isso significa | Então, em simulação, um único sensor barato no banco já consegue acompanhar o desgaste da suspensão, sem saber nada sobre a estrada. Mas há limites: o sensor precisa estar bem preso ao banco, e o sistema não detecta um amortecedor gasto sozinho. O próximo passo é testar num carro de verdade. Quem sabe, um dia, o seu celular avise a hora de ir à oficina. Obrigado! |

## De onde vem cada número

| Na fala ou no slide | No TCC |
|---|---|
| Pico de 1,8 Hz para 1,4 Hz | Seção 5.1, Figura 3b |
| Carro e motorista com 20 graus de liberdade | Seção 3.1, Figura 1 |
| 4.320 viagens de 30 s, de 20 a 120 km/h, 4 classes de via | Campanha C<sub>CV</sub>, Seção 4.1 |
| 864 viagens inéditas e 100 % das vias reconhecidas | Seção 5.2 (Tabela 2) e Tabela 5 |
| Erro médio de cerca de 3 pontos | 3,186 p.p. no teste (Tabela 5) e 3,002 p.p. fora da grade (Seção 5.4) |
| Exemplo de 67 % a 73 % | Explicação de p.p. na Seção 3.5 |
| Duas etapas (MFCC, regressão logística, Ridge) | Figura 4 |
| Linear contra rede neural | Figura 6 (Ridge contra PINN) e Tabela 4 |

## Gravação, conforme as instruções da COMGRADMEC

- Os slides 2 a 7 usam o quadro inteiro, sem área reservada para a sua imagem. Na edição do vídeo, a sua imagem (cerca de 25 % do quadro) fica por cima de parte do slide, a menos que você reduza o slide para abrir espaço.
- O slide título abre o vídeo sem a sua imagem.
- Grave na horizontal, com fundo liso, câmera parada e um único ângulo.
- Não acelere o vídeo. Exporte em .mp4 com até 16 MB e envie pelo Moodle.
