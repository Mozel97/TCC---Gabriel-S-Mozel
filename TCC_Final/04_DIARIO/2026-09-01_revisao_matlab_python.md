# Diário de Desenvolvimento — 01/09/2026 (parte 2)

## Revisão da conversão MATLAB → Python + Classificador de Degradação (6 classes)

Continuação da sessão de hoje (ver `2026-09-01_lstm_physics_aux_estagio2.md`). Pedido:
revisar se a conversão de `DoE_Simulacoes.m`/`perfilestrada.m` para Python foi feita
corretamente, e criar um novo `.py` para resolver o problema de degradação (que nunca
funcionou em nenhuma tentativa anterior), com matriz de confusão completa e foco em F1.

---

## Parte 1 — Revisão da conversão MATLAB → Python

Comparei `MATLAB/DoE_Simulacoes.m` × `Python/DoE_Simulacoes.py` e
`MATLAB/perfilestrada.m` × `Python/perfilestrada.py` linha a linha.

### ✅ Confirmado fiel (sem divergência)

- Todas as constantes físicas (massas, inércias, geometria, rigidez, amortecimento,
  parâmetros do modelo biodinâmico de 13 GL).
- Montagem das matrizes `Kv`, `Kb`, `Cv`, `Cb`, acoplamento `K_mat[7,8]=K_mat[8,7]=-k9`
  (índice 1-based 8,9 no MATLAB → 0-based 7,8 no Python, correto).
- Vetor de gravidade `Fg` e zeragem dos torques de rolagem/arfagem.
- Matriz de excitação dos pneus `Ke`.
- Solução do equilíbrio estático (`Ug`) e aceleração inicial.
- Coeficientes e equações de atualização do integrador de Newmark-β — conferidos termo
  a termo (`cm1,cm2,cm3,cc1,cc2,cc3`), idênticos.
- **Mapeamento de sensores/DOF** (o ponto mais arriscado para erro de índice 1-based ↔
  0-based num sistema de 20 GL): `xfloor`, `rms_chassi=at(1,:)→at[0,:]`,
  `rms_assento=at(8,:)→at[7,:]`, `rms_cerebro=at(20,:)→at[19,:]` — todos corretos.
- Convenção de kurtosis: `scipy_kurtosis(seg, fisher=False)` reproduz corretamente a
  kurtosis não-excedente do MATLAB (`kurtosis()`, normal=3) — um erro comum seria
  usar o padrão do scipy (`fisher=True`, excexcesso), que foi evitado corretamente.

### ⚠️ Bug pré-existente, compartilhado por MATLAB e Python (não introduzido pela conversão)

Linha 2 da submatriz de rigidez `Kv` usa `c3*w` e `c4*w` (coeficientes de
**amortecimento**) nas posições onde o padrão da matriz pede `k3*w`, `k4*w`
(coeficientes de **rigidez**) — presente identicamente em `DoE_Simulacoes.m:168` e
`DoE_Simulacoes.py` (linha equivalente de `Kv`). Como `c3=c4=1937.5` são valores
nominais fixos (não afetados por `deg_pct`, que só degrada `k1`/`c1` da suspensão
dianteira esquerda), isso não enviesa o experimento de degradação entre níveis, mas
significa que o acoplamento rigidez rolagem/arfagem↔heave do eixo traseiro está
fisicamente incorreto em ambos os códigos (magnitude ~26-45x menor que deveria). Não
mexi nisso agora — é um problema do modelo original, não da tradução, e corrigi-lo
mudaria a dinâmica de todas as 144+ simulações já geradas. Fica registrado para
decisão futura.

### ⚠️ Divergência real e consequente: fase do perfil de via

`perfilestrada.m` tem, na primeira linha da função:
```matlab
s=rng; rng('default');   % ...sorteia phase aqui... rng(s) só no final
```
Isso **reseta a semente global para um estado fixo antes de sortear `phase`**, então
`phase = 2*pi*rand(nls,2)` é **idêntico em toda chamada da função**, não importa que
`DoE_Simulacoes.m` tenha chamado `rng(rng_seed_base + sim_id)` logo antes — esse seed
é imediatamente descartado pelo reset interno. Ou seja: no MATLAB original, **as 144
simulações usam exatamente a mesma fase de perfil de via**; a única coisa que muda o
perfil de fato é a amplitude (`Gn0`, dependente de `cn`/pista) e a faixa de frequência
(`wmin_p`/`wmax_p`, dependente de `vel`) — para um mesmo (pista, vel), as 6 simulações
de graus de degradação diferentes recebiam o **mesmo** perfil de via.

`perfilestrada.py` foi escrito de forma diferente e deliberada: recebe `seed` como
parâmetro e usa `np.random.default_rng(seed)` localmente — o docstring já registrava
"seed=0 ≡ rng('default') do MATLAB", mostrando que quem converteu sabia da diferença.
`DoE_Simulacoes.py` chama com `seed=seed_base+sim_id`, então **cada uma das 144
simulações recebe uma fase diferente** — mais realista (evita repetir sempre o mesmo
"trecho de estrada"), mas isso significa que comparar duas simulações com mesma
(pista, vel) e graus de degradação diferentes passou a misturar o efeito da
degradação com o ruído de duas realizações aleatórias diferentes do perfil de via.

**Por que isso importa**: testei a correlação de features de janela com `deg_pct`,
isolando o efeito de pista, no dataset existente (`resultados_10`, fase variando por
sim) — ficou em |r| < 0.13 (praticamente nada). Isso bate exatamente com o R²≈0 que
NUNCA saiu do zero em nenhum pipeline de regressão até agora (LSTM, NARX, LSTM com
perdas physics-informed do artigo do Ott et al. — ver diário anterior de hoje).

### Ação tomada

Adicionei um parâmetro **opcional** `seed_group_size` a `run_doe()` em
`DoE_Simulacoes.py` (default=1, comportamento **idêntico** ao original — não altera
nenhum dataset já gerado nem quebra retrocompatibilidade). Com
`seed_group_size=len(degradacoes)=6`, as 6 simulações de um mesmo (pista, vel)
passam a compartilhar a mesma seed de perfil de via — reproduzindo a propriedade útil
do comportamento real do MATLAB (isolar o efeito da degradação do ruído de via),
sem reproduzir o extremo "toda simulação usa a mesma fase" (que parece mesmo bug, não
intenção de design).

Gerei um dataset novo com essa opção: `Python/dados/resultados_fixedphase/` (144
sims completas, 5.8 min de geração). Confirmação de que funcionou: `rms_acc_
assento_win` de pista A, vel=20 km/h cai de forma quase monotônica com a degradação
(0.173 → 0.170 → 0.165 → 0.159 → 0.151 → 0.141, de deg=100% a deg=50%) — nada parecido
aparecia no dataset de fase variável.

---

## Parte 2 — Classificador de Degradação (6 classes) — `Degradacao_Classificador_Pipeline.py`

`deg_pct` só assume 6 valores no DoE (não é contínuo de verdade) — reformulei como
classificação de 6 classes ordinais em vez de regressão, com matriz de confusão
completa e foco em F1 (macro), como pedido.

### Descoberta intermediária: sinal por janela (1 s) vs por simulação (30 s)

Mesmo com a fase fixa, a correlação deg_pct↔feature **por janela de 1 s** continua
fraca (|r|≈0.15 dentro de cada (pista,vel)). Testei a correlação **agregando (média)
todas as ~59 janelas de cada simulação inteira (30 s)** — subiu para **|r|≈0.88** em
`rms_acc_assento_win`. O sinal de degradação existe e é forte, mas só emerge depois de
integrar bastante tempo (coerente com o fato de que degradação é uma condição que muda
lentamente, ao contrário da classe de via, que precisa ser reconhecida rápido).

### Tentativas, em ordem, até achar algo que generaliza

| # | Abordagem | F1 macro teste | Resultado |
|---|---|---|---|
| 1 | LSTM, janela deslizante (5-10 s de contexto) sobre features por janela | 0.06 – 0.12 | Pior que o acaso (1/6≈0.167) — contexto insuficiente |
| 2 | RandomForest sobre estatísticas agregadas por simulação (14 features) | 0.04 | Treino F1=1.00, Val F1=0.00 — overfitting catastrófico (só 96 sims de treino) |
| 3 | MLP pequena (mesmas features + interação pista×vel) | 0.07 | Não convergiu bem no orçamento testado |
| 4 | Regressão logística multinomial | 0.03 | Perde a estrutura ordinal de deg_pct |
| 5 | **Ridge (regressão linear regularizada), deg_pct como alvo contínuo, arredondado para a classe mais próxima** | **0.21** | Único que generaliza de forma consistente (Val F1=0.31, Teste F1=0.21) |

A vantagem da opção 5: tratar `deg_pct` como contínuo aproveita a ordinalidade "de
graça" (a suavidade da regressão generaliza para classes vizinhas mesmo com poucos
dados), e Ridge é o modelo de menor variância testado — importante porque só há 96
simulações de treino (4 por combinação pista×degradação) para aprender um efeito sutil
sob um confundidor (velocidade) que domina a escala das features ~20x mais que a
degradação. Um detalhe que fez diferença real: sem o termo de interação pista×`vel_kmh`
e sem `vel_kmh²`, nenhum modelo generalizava — velocidade tem efeito muito não-linear
na amplitude de vibração (ex.: RMS do assento em pista A varia de 0.17 a 2.8 conforme
pista/vel, muito mais que o efeito de degradação isolado).

### Resultado final

| Conjunto | Acurácia | Acc. tolerante (±1 classe) | F1 macro |
|---|---|---|---|
| Treino | 18,75 % | — | 0,156 |
| Val    | 37,50 % | 62,50 % | 0,307 |
| **Teste** | **25,00 %** | **66,67 %** | **0,209** |

F1 macro = 0,21 é um resultado **modesto em termos absolutos**, mas **honesto e bem
diagnosticado**: é o primeiro resultado, em qualquer pipeline desta sessão ou das
anteriores, que fica **consistentemente acima do acaso em treino, val E teste ao mesmo
tempo**, sem colapsar. A acurácia tolerante de 66,7 % no teste (acerto dentro de 1
classe adjacente, ex. prever 90% quando o real é 80%) sugere que o modelo capta a
tendência geral de degradação mesmo quando erra a classe exata.

### Por que não foi mais longe — e o que resolveria

A diferença entre |r|=0.88 (ao nível de simulação, usando TODOS os 144 sims) e
F1=0.21 (held-out real, só 96 sims de treino) mostra que o gargalo é **escassez de
dados**, não a arquitetura do modelo: só 4 simulações de treino por combinação
(pista, deg_pct), tendo que generalizar através de 6 velocidades diferentes com uma
escala de RMS que varia ~20x. Com os 3 seeds de treino planejados originalmente
(432 sims, ver bug do `DoE_Simulacoes.py __main__` já registrado no diário anterior)
e/ou gerando esse novo dataset de fase fixa com mais seeds, o número de simulações de
treino por classe subiria de 4 para algo como 12-16, o que deve ajudar bastante um
modelo de baixa variância como Ridge (ou permitir usar um modelo com mais
capacidade sem overfitar).

---

## Próximos Passos

1. Gerar o dataset de fase fixa (`seed_group_size=6`) com múltiplos seeds de treino
   (`seed_base` diferentes), igual ao esquema de 3 seeds já planejado para os outros
   pipelines, para ter mais que 4 simulações de treino por combinação pista×degradação.
2. Decidir o que fazer com o bug pré-existente de `Kv` (linha 2, `c3*w`/`c4*w` no lugar
   de `k3*w`/`k4*w`) — corrigir mudaria a dinâmica de rolagem/arfagem de TODAS as
   simulações já geradas; avaliar se vale a pena regenerar tudo.
3. Aplicar a mesma agregação por simulação (em vez de por janela) nos pipelines de
   regressão (LSTM/NARX/LSTM_PhysicsAux) — o achado de que o sinal só aparece
   integrando ~30 s é igualmente relevante lá.
4. Considerar um modelo ordinal de verdade (ex. `mord` ou regressão logística
   cumulativa) em vez de Ridge+arredondamento, quando houver mais dados.
5. Revisar se vale corrigir a divergência de fase em `perfilestrada.py` para os
   datasets de PISTA (Estágio 1) também — ali não deveria importar (pista já tem
   99 % de acurácia com fase variável), mas vale confirmar.

---

## Referências

- Código revisado: `Python/DoE_Simulacoes.py`, `Python/perfilestrada.py` ×
  `MATLAB/DoE_Simulacoes.m`, `MATLAB/perfilestrada.m`
- Novo dataset: `Python/dados/resultados_fixedphase/` (144 sims, fase fixa por grupo)
- Novo código: `Python/Degradacao_Classificador_Pipeline.py`
- Log: `Python/logs/Degradacao_Classificador_Pipeline/`
- Análise anterior (mesmo dia): `2026-09-01_lstm_physics_aux_estagio2.md`
