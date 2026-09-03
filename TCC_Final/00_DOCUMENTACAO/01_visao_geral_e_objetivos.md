# 01 — Visão Geral, Motivação e Objetivos

> Material de base para o capítulo **1. INTRODUÇÃO** do relatório (Motivação,
> Revisão Bibliográfica, Objetivo).

---

## 1.1 Motivação e justificativa

O amortecedor é um componente de desgaste progressivo e silencioso: perde
capacidade de dissipação gradualmente, sem falha abrupta e sem indicação no
painel. As consequências são diretas em **segurança** — aumento da distância de
frenagem, perda de aderência em curva e maior transferência de carga — e em
**conforto e saúde ocupacional**, pela elevação da vibração transmitida ao
ocupante. Bedük et al. (2013) e Guba et al. (2006) quantificam a degradação do
comportamento veicular associada a amortecedores desgastados.

A inspeção convencional exige bancada (teste de plataforma ou de ressalto),
imobilizando o veículo e demandando infraestrutura. Já a Manutenção Baseada em
Condição (CbM) propõe monitorar continuamente o estado do componente e intervir
apenas quando necessário, reduzindo custo de manutenção e evitando falhas não
programadas (Jardine et al., 2006; Martin, 1994).

A justificativa deste trabalho está na **disponibilidade dos sensores**. Um
veículo moderno já dispõe de acelerômetros no chassi (conjunto de sensores do
ESC), e o ocupante carrega um acelerômetro triaxial no bolso — o do celular.
Se for possível inferir o estado da suspensão a partir desses dois sinais, a
funcionalidade de diagnóstico passa a ter **custo marginal de hardware
essencialmente nulo**.

O obstáculo técnico é que o sinal de vibração medido depende simultaneamente de
três fatores: a **rugosidade da via**, a **velocidade do veículo** e o **estado da
suspensão**. Os dois primeiros dominam a amplitude do sinal em ordens de
grandeza; o terceiro — o que se deseja medir — é um efeito sutil sobreposto a
eles. Separar esses efeitos é o problema central deste trabalho.

## 1.2 Questão de pesquisa

> É possível estimar o grau de degradação da suspensão de um veículo em
> movimento, a partir apenas de dois acelerômetros (chassi e assento), sem
> conhecimento prévio do perfil da via percorrida?

E, como desdobramento metodológico:

> Qual representação do sinal de vibração — estatística no tempo ou espectral —
> carrega efetivamente a informação de degradação, e quanto dado é necessário
> para extraí-la?

## 1.3 Objetivo geral

Desenvolver e validar, em ambiente de simulação, um sistema de dois estágios
capaz de (i) classificar a via percorrida segundo a norma ISO 8608 e (ii)
estimar o grau de degradação da suspensão dianteira esquerda, empregando somente
sinais de aceleração de chassi e assento.

## 1.4 Objetivos específicos

1. Implementar em Python o modelo biodinâmico veicular de 20 graus de liberdade
   de Fedatto (2019) e o gerador de perfis de via ISO 8608, ambos originalmente
   em MATLAB, **verificando a equivalência da conversão**.
2. Executar um Plano de Experimentos (DoE) fatorial completo cruzando classe de
   via, velocidade e grau de degradação.
3. Comparar representações de features — estatísticas de janela contra
   coeficientes cepstrais (MFCC) — quanto à capacidade de discriminar degradação.
4. Comparar arquiteturas de aprendizado de máquina (NARX, LSTM, Ridge, PINN)
   nas duas tarefas.
5. Formular e avaliar uma função de perda que respeite a **natureza ordinal** dos
   níveis de degradação, premiando erros de ordem próxima e penalizando mais os
   discrepantes.
6. Incorporar conhecimento físico ao treinamento (Physics-Informed Neural
   Network), na linha proposta por Ott et al. (2025) para o mesmo problema.

## 1.5 Delimitação do escopo

| Incluído | Não incluído |
|---|---|
| Degradação simultânea de rigidez e amortecimento (`k1` e `c1`) da suspensão dianteira esquerda | Degradação de múltiplas rodas simultaneamente |
| Vias estocásticas ISO 8608 classes A–D | Obstáculos determinísticos (lombadas, buracos isolados) |
| Velocidade constante, 20–120 km/h | Aceleração, frenagem, curvas |
| Dados de simulação numérica | Validação em veículo instrumentado real |
| Ruído do processo (perfil aleatório da via) | Ruído de sensor, deriva térmica, quantização |

A limitação mais relevante para a interpretação dos resultados é a ausência de
ruído de medição — ver Seção 2.6 de `02_fundamentacao_modelo_fisico.md`.

## 1.6 Estado da arte — síntese para a revisão bibliográfica

| Linha | Referência | Contribuição relevante para este trabalho |
|---|---|---|
| Modelo biodinâmico veicular | Fedatto (2019); Liang e Chiang (2006) | Modelo de 20 GL (7 GL veículo + 13 GL corpo humano) adotado como planta |
| Perfis de via | ISO 8608; Pacejka (2006) | Síntese espectral de irregularidade por classe |
| Diagnóstico de amortecedor por ML | Zehelein et al. (2020) | Redes convolucionais sobre sinais do ESC |
| PiML para amortecedores | **Ott et al. (2025)** | Perdas auxiliares physics-informed; representação em frequência (FFT); base direta da abordagem PINN aqui |
| Simulação de degradação e efeito em sinais | Ott et al. (2024) | Acoplamento entre degradação e sinais de sensores comuns |
| PiML — fundamentos | Karniadakis et al. (2021); Raissi et al. (2019) | Formalismo de resíduo físico como termo de perda |
| Perdas auxiliares e separação em espaço latente | Sheth e Ebrahimi Kahou (2023); Ranasinghe et al. (2021) | Perda de separação de features; ortogonalidade |
| MFCC em diagnóstico de máquinas | Davis e Mermelstein (1980) (origem); literatura de CbM | Envelope espectral como descritor compacto |

Referências completas em formato ABNT: `09_referencias.md`.

## 1.7 Contribuições deste trabalho

1. **Diagnóstico da representação de features.** Demonstra-se quantitativamente
   que features estatísticas de janela (RMS, curtose, fator de crista) são
   praticamente cegas à degradação (|r| ≈ 0,15), enquanto o envelope espectral
   capturado por MFCC atinge |r| até 0,999 na mesma comparação controlada — e
   explica-se o porquê a partir das equações do modelo.
2. **Identificação de um efeito de projeto experimental.** Mostra-se que sortear
   um perfil de via distinto para cada simulação mascara o efeito da degradação,
   e que fixar o perfil dentro de cada grupo (via, velocidade) o revela. O achado
   veio da verificação da conversão MATLAB→Python (`03_metodologia_geracao_dados.md`).
3. **Formulação de perda ordinal normalizada** para o problema, com evidência
   experimental de que ela ajuda no regime de poucos dados e se torna dispensável
   quando a representação e o volume de dados são adequados.
4. **Avaliação crítica de termos physics-informed**, mostrando que seu efeito
   principal, neste caso, é a **redução de variância** entre inicializações
   (≈3×) e não o ganho de desempenho médio.
5. **Curva de escala de dados** para a tarefa de degradação (10 → 20 → 30
   campanhas), evidenciando que o desempenho ainda não saturou.
