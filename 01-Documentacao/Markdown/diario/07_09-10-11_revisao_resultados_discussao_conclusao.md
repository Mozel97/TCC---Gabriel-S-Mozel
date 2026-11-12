# Fase 7 (09 e 10/11/2026): revisão de Resultados, Discussões e Conclusão

## Pedido

Tirar do texto a configuração de referência (assento + chassi), que ocupava espaço e
confundia o leitor, já que o trabalho é sobre um único acelerômetro. Deixar os capítulos 5 a
7 mais simples e coerentes com os dados de velocidade contínua. As mudanças foram feitas com
risco no texto antigo (`\apagado`) e grifo azul no novo (`\azul`, macro criada nesta rodada).
Os riscos são apagados seção por seção quando o autor pede.

## O que mudou no texto

**Capítulo 5 (Resultados)**

- **Referência retirada** de todas as tabelas, figuras e frases. A última menção, "acrescentar
  um acelerômetro no chassi reduziria o erro em 0,921 p.p.", foi riscada na 5.3 e na
  Conclusão.
- **5.2, Estágio 1:**
  - nova Tabela 3, com LSTM 0,990 e NARX 0,898 (descritores estatísticos) e a regressão
    logística do sistema final com 1,000;
  - a seção "Efeito da representação do sinal" saiu.
- **5.3, Estágio 2:**
  - as seções do Estágio 2 viraram uma só, "Estágio 2: escolha do modelo e sistema final";
  - linhas de base, permutação e validação cruzada viraram um parágrafo, com média 15,000,
    permutação 15,082 e validação cruzada 3,206 / 3,293;
  - a Figura 4 (cascata) perdeu a nota da referência;
  - a Tabela 5 ganhou unidades.
- **Tabela 4 e Figura 6 nos dados contínuos.** As duas passaram para a campanha C contínua, só
  com o assento, para não misturar grade e contínuo:
  - Ridge com 82,523 % de acerto exato, F1 0,827 e sobreajuste 0,005;
  - Random Forest classificador com F1 de 1,0 no treino e 0,605 no teste;
  - fora da grade, Ridge 3,002 p.p. contra PINN 5,620.
- **5.4 e 5.5:** renomeadas para "Generalização de…". A legenda da Figura 7 passou a nomear o
  modelo (regressão logística + Ridge).

**Capítulo 6 (Discussões)**

- **6.1, Desempenho do Ridge, reescrita.** O Ridge vence por três razões, nenhuma delas a
  penalização:
  - a representação deixa a relação com a saúde quase linear;
  - modelos flexíveis decoram a variação aleatória dos perfis;
  - entre os modelos lineares, a regressão aproveita a ordem dos níveis, coisa que a
    classificação logística não faz.
- **6.3:** ganhou o desfecho, isto é, as velocidades contínuas resolvem a falha da grade.
- **6.4:** perdeu as sobras da referência e passou a citar o teste (3,186).
- **6.5:** liga a comparação com Zehelein e Ott ao fato de o sistema quase não ver o
  amortecedor.
- **6.6:** a rugosidade intermediária, antes dada como "não avaliada", passou a constar com o
  resultado: 19 a 52 p.p.

**Capítulo 7 (Conclusão), reescrita**

- **Erro corrigido:** a frase dizia que a regressão logística previa a integridade da
  suspensão. Ela prevê a classe de via.
- **Referências quebradas:** saíram a remissão ao "Apêndice A" do software, que está comentado,
  e a referência à tabela de representação.
- **Ressalva na resposta:** a resposta "afirmativa" vale para degradação conjunta e para vias
  com a rugosidade das classes.
- **Limitações e desdobramentos:**
  - a rugosidade intermediária entrou nas limitações e o ruído na transposição para campo;
  - o treino com rugosidade contínua entrou como desdobramento.
- **Contribuições** reescritas em três frases curtas.
- **Unidades:** o 3,002 e o 2,703 passaram a trazer a unidade (p.p.).

## O que mudou no código

- **`3_modelos/comparacao_so_assento.py`:**
  - o α do Ridge passou a usar a grade do sistema final (`logspace(-2, 3, 20)`) e reproduz
    3,186;
  - a saída leva o sufixo da campanha;
  - a PINN fica salva em `modelos_treinados/pinn_so_assento_mfcc_vcont/`.
- **`4_avaliacao/Teste_ForaDaGrade.py`:** nova função `predizer_vcont` (Ridge do
  `pipeline_final` e PINN contínua, com a classe predita).
- **`5_figuras/Figuras_LaTeX.py`:**
  - `fig_fora_da_grade` passou a usar os dados contínuos;
  - `fig_cascata` saiu sem a nota da referência.
- **Novos arquivos:** `comparacao_so_assento_10pp_mfcc_vcont.csv` e
  `teste_fora_da_grade_vcont_ridge_pinn.csv`, em `03-QA/metricas`.
- **LaTeX:** macro `\azul` e pacote `placeins` (`\FloatBarrier` segura as figuras na própria
  seção).

## Verificações

- **α do Ridge:** α = 0,01 é o menor valor da grade, mas a penalização é desprezível. Um α
  menor muda o erro de 3,186 para 3,185. Quem dá a vantagem é a forma linear, não a
  regularização.
- **Pesos do Ridge** (26 entradas + intercepto 75):
  - as médias de c0 (+187) e c1 (+125) dominam;
  - os 10 desvios pesam menos de 1 cada;
  - via e velocidade têm pesos grandes de sinal oposto ao do c0, porque descontam a energia
    que vem da via, e não da suspensão.
- **Números da 6.2 a 6.6**, conferidos contra os CSV da sabatina, da varredura e da validação
  2, todos do sistema final contínuo:
  - só rigidez 56,1 % e só amortecimento 97,2 %;
  - 16 p.p./dB;
  - pneu −15, carga −9;
  - cadeia completa 6,530 / 2,703;
  - contato negativo de 5,26 % na via D.
- **Rugosidade intermediária explicada pelo nível:** ¼ de classe equivale a 1,5 dB, e a
  16 p.p./dB isso dá cerca de 24 p.p., o mesmo deslocamento observado. É a mesma lição da
  grade de velocidades, agora aplicada à rugosidade.

## Incidentes

- **Arquivos truncados:** um script de edição abriu `03-fundamentacao.tex` e
  `06-discussoes.tex` para escrita antes de lê-los e os esvaziou. Os dois foram restaurados da
  cópia de segurança e as edições foram refeitas.
- **CSV sobrescrito:** `03-QA/metricas/teste_fora_da_grade_vcont.csv` (final contra
  referência) foi sobrescrito por engano e restaurado com `git restore`. A saída nova ganhou
  nome próprio.

## Pendências

- **Páginas:** o corpo tem 16 páginas, com 9 linhas na última. É preciso cortar umas 9 linhas.
- **Norma:** "ISO 8606" deve ser ISO 8608 (Conclusão, linha 75, e 6.6, item da via). Ao trocar
  "gaussiana" pela norma, a limitação perdeu o sentido de "sem eventos impulsivos".
- **Fundamentação:**
  - a referência ao Apêndice `ap:iso8608` está quebrada;
  - "A normalização… está no Apêndice A" aponta para um apêndice comentado;
  - "Anormalização" está sem espaço.
- **5.4:** "com sensor único" é sobra da comparação com a referência.
- **Resumo:** o 14.400 não inclui as campanhas contínuas, e a afirmação sobre o NARX está
  desatualizada.
- **Revisão final:** apagar os riscos e tirar os grifos das seções que ainda os têm.
