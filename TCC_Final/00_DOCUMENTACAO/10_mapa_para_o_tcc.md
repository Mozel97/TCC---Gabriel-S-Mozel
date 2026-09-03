# 10 — Mapa para a Redação do TCC

> Mapeamento seção a seção entre esta documentação e o template
> `TCC-Mecanica-RELATORIO-2026-1.docx`.
> O template do relatório sugere 15 páginas da INTRODUÇÃO à CONCLUSÃO. A
> Seção 10.2 traz **duas distribuições**: uma enxuta, dentro desse limite, e uma
> estendida, para o caso de o orientador aceitar (ou de o trabalho ser submetido
> em formato de monografia completa). O material desta pasta comporta as duas.

---

## 10.1 Regras do template a observar

| Item | Regra |
|---|---|
| Fonte | Times New Roman 12, espaçamento 1,0, texto justificado |
| Página | A4; margens superior e esquerda 3 cm, demais 2 cm |
| Tabulação | 1 cm |
| **Voz** | **Impessoal** — nunca 1ª pessoa do singular ou do plural |
| Equações | Alinhadas à esquerda, numeração sequencial à direita, sem "Eq." antes do número |
| Símbolos | Em itálico, unidades do SI, declarados após a equação ("sendo *x* …") |
| Figuras | Citadas **antes** de aparecer; legenda **abaixo**, centralizada; devem ser descritas e discutidas |
| Tabelas | Legenda **acima**; mesma lógica de citação e discussão |
| Nomenclatura | Seção única com símbolos, símbolos gregos, abreviaturas e siglas |
| Citações | ABNT NBR 14724 |

> Erro comum a evitar: inserir figura ou tabela sem discutir. O template é
> explícito — não basta apresentar, é preciso comentar o que o dado mostra.

---

## 10.2 Distribuição de páginas sugerida

| Capítulo | Páginas | Fonte nesta documentação |
|---|---|---|
| 1. Introdução | 2,0 | `01_visao_geral_e_objetivos.md` |
| 2. Fundamentação | 3,5 | `02_fundamentacao_modelo_fisico.md` |
| 3. Caso de estudo | 4,5 | `03_metodologia_geracao_dados.md`, `04_`, `05_` |
| 4. Resultados e discussão | 4,0 | `06_resultados_e_validacao.md` |
| 5. Conclusões | 1,0 | Seção 10.5 abaixo |
| **Total** | **15,0** | |
| Referências + apêndices | ≤5 | `09_referencias.md`, `07_`, `08_` |

### Versão estendida (sem limite de páginas)

Se não houver restrição rígida, a estrutura abaixo aproveita todo o material
produzido, sem inflar — cada seção adicional corresponde a um resultado real.

| Capítulo | Páginas | Fonte |
|---|---|---|
| 1. Introdução | 3 | `01_…md` |
| 2. Fundamentação — modelo físico | 5 | `02_…md` |
| 3. Metodologia — DoE e dados | 4 | `03_…md` |
| 4. Metodologia — features | 4 | `04_…md` |
| 5. Metodologia — modelos | 5 | `05_…md`, **`11_metodo_ridge.md`** |
| 6. Resultados — via | 2 | `06_…md` §6.1 |
| 7. Resultados — degradação | 6 | `06_…md` §6.2–6.4, **`12_comparacao_modelos.md`** |
| 8. Estudos de sensibilidade | 4 | `06_…md` §6.4-b/c, §6.5 |
| 9. Discussão e limitações | 3 | `06_…md` §6.7 |
| 10. Conclusões | 2 | Seção 10.5 |
| **Total** | **38** | |
| Apêndices (replicação, catálogo, tutorial) | 8 | `07_`, `08_`, `TUTORIAL.md` |

---

## 10.3 Roteiro capítulo a capítulo

### 1. INTRODUÇÃO (2 páginas)

**1.1 Motivação e justificativa** — `01_…md` §1.1.
Amortecedor degrada de forma silenciosa e progressiva; impacto em segurança
(Bedük et al., 2013; Guba et al., 2006) e conforto; CbM como alternativa à
inspeção em bancada (Jardine et al., 2006). Justificativa central: **os sensores
já existem** (ESC + celular), logo o custo marginal de hardware é nulo.

**1.2 Revisão bibliográfica** — `01_…md` §1.6.
Organizar em três blocos: (i) modelagem biodinâmica veicular; (ii) diagnóstico de
amortecedor por aprendizado de máquina (Zehelein et al., 2020; Ott et al., 2024);
(iii) *physics-informed machine learning* (Karniadakis et al., 2021; Raissi et
al., 2019), culminando em Ott et al. (2025) como referência direta.

**1.3 Objetivo** — `01_…md` §1.2–1.4. Apresentar a **questão de pesquisa** antes
do objetivo, como recomenda o template.

### 2. FUNDAMENTAÇÃO (3,5 páginas)

Conforme o template, este capítulo traz o equacionamento — **nunca** resultados.

**2.1 Modelo de 20 GL** — Equação (1); tabela de GLs; tabela de parâmetros
nominais. *Sugestão de figura:* esquema do modelo (7 GL veículo + 13 GL humano),
indicando os dois pontos de medição.

**2.2 Modelagem da degradação** — Equação (6) e, na sequência, as Equações (7) e
(8). **Este é o ponto teórico central do trabalho**: como *k*₁ e *c*₁ escalam
pelo mesmo fator, tanto *ω*ₙ quanto *ζ* escalam com √*d*, e o efeito da
degradação é **espectral**. Toda a escolha metodológica posterior decorre daqui —
vale um parágrafo explícito de encadeamento.

**2.3 Integração numérica** — Equações (9)–(12); justificar *α* = 0,25 e
*β* = 0,5 pela estabilidade incondicional.

**2.4 Perfil de via ISO 8608** — Equações (13)–(18); tabela das classes A–D.
*Sugestão de figura:* PSD das quatro classes em escala log-log, com a faixa de
frequência espacial utilizada destacada.

### 3. CASO DE ESTUDO (4,5 páginas)

**3.1 Plano de experimentos** — `03_…md` §3.1. Fatorial completo 4 × 6 × 6.

**3.2 Implementação e verificação da conversão** — `03_…md` §3.2. Mencionar a
verificação item a item; é evidência de rigor metodológico.

**3.3 Delineamento do perfil de via** — `03_…md` §3.3, Equação (19).
Seção de alto valor: descreve um **achado metodológico**, não apenas um
procedimento. Apresentar a tabela de RMS monotônica como evidência.

**3.4 Extração de features** — `04_…md`. Equações (20)–(25) para as estatísticas
e (26)–(29) para o MFCC. Justificar a janela de 5 s pela resolução espectral
necessária (0,2 Hz para resolver 0,44 Hz) e a adaptação da escala mel.
*Sugestão de figura:* espectro do sinal do assento para *d* = 1,0 e *d* = 0,5,
com o deslocamento do pico anotado. É a figura mais didática do trabalho.

**3.5 Modelos e funções de perda** — `05_…md`. Equações (37)–(42). Detalhar a
perda ordinal e a normalização por (*K*−1). *Sugestão de figura:* diagrama do
encoder com as duas cabeças.

**3.5-b O método Ridge** — **`11_metodo_ridge.md`**, Equações (44)–(56). Seção
obrigatória na versão estendida, já que a Ridge é o modelo final: formulação,
solução fechada, compromisso viés-variância, escolha de *α* por validação
cruzada, e o argumento de que a não-linearidade foi resolvida na engenharia de
features em vez de aprendida.

**3.6 Protocolo de avaliação** — `03_…md` §3.6 e `05_…md` §5.6. Explicitar a
divisão **por campanha** e a Equação (43).

### 4. RESULTADOS E DISCUSSÃO (4 páginas)

**4.1 Classificação da via** — `06_…md` §6.1. Matriz de confusão e a tabela de
generalização nas 5 campanhas independentes. Discutir que os erros são só entre
classes adjacentes, e por quê.

**4.2 Evolução das abordagens para a degradação** — `06_…md` §6.2. **Não omitir
as tentativas malsucedidas.** A tabela das 8 abordagens é material de discussão
de alto valor: mostra que o gargalo era a *representação*, não a arquitetura.

**4.3 Classificação em 6 classes (PINN)** — `06_…md` §6.3. Matriz de confusão
tridiagonal; discutir por que as classes extremas são mais fáceis.

**4.3-b Modelo final: regressão** — `06_…md` §6.4-d e **`12_comparacao_modelos.md`**.
**Seção mais importante do capítulo.** Usar a Figura 5 (matriz de confusão) e a
Figura 9 (dispersão e histograma do erro). Reportar o erro absoluto médio (2,3–2,6 p.p.) como métrica principal
e a matriz de confusão da grade de 10 pp (90,4 %, 100 % dentro de ±1 faixa).
Discutir por que a regressão vence: a relação é suave e monotônica, e a
classificação em N classes independentes descarta essa estrutura.

**4.4 Curva de escala** — `06_…md` §6.4. Evidencia que o desempenho não saturou.

**4.4-b Comparação sistemática de modelos** — **`12_…md`**, Figuras 1 a 4.
Apresentar as duas métricas de acerto (exato e ±1 classe) e a tabela de
treino × teste, que evidencia o sobreajuste dos modelos de alta capacidade.

**4.5 Ablação** — `06_…md` §6.5. Dois pontos de discussão madura: (i) a perda
ordinal ajuda no regime de poucos dados e se torna dispensável depois; (ii) os
termos físicos reduzem a **variância** (≈3×) mais do que elevam a média.
*Sugestão de figura:* F1 macro versus número de campanhas.

**4.6 Limitações** — `06_…md` §6.7. Ser explícito quanto à ausência de ruído de
medição.

### 5. CONCLUSÕES (1 página)

Ver Seção 10.5.

---

## 10.4 Elementos pré e pós-textuais

**Resumo** — deve conter obrigatoriamente objetivo, metodologia, **resultados
quantitativos** e conclusão qualitativa. Números a incluir: F1 = 0,99 (via);
erro de 2,3–2,6 p.p. na degradação, equivalente a 90,4 % de acerto em faixas de
10 pp com 100 % dentro de uma faixa adjacente.

**Palavras-chave sugeridas:** dinâmica veicular; manutenção baseada em condição;
MFCC; redes neurais informadas pela física; ISO 8608.

**Nomenclatura** — montar a partir das tabelas de símbolos de `02_…md` e
`05_…md`. Incluir as siglas: MFCC, PINN, LSTM, NARX, DoE, PSD, GL, CbM, ESC, RMS.

**Apêndices** (≤5 páginas): condensar `07_replicacao.md` (guia de replicação) e
`08_catalogo_de_dados.md` (dicionário de dados). Como o limite é apertado,
sugere-se apresentar a estrutura de pastas e a tabela de campanhas, remetendo à
documentação completa desta pasta.

---

## 10.5 Esqueleto das conclusões

Redigir em voz impessoal, cobrindo:

1. **Resposta à questão de pesquisa.** É possível estimar a degradação a partir
   de dois acelerômetros: o modelo final estima o grau de saúde da suspensão com
   **erro absoluto médio de 2,3 a 2,6 pontos percentuais** (R² = 0,96,
   ρ de Spearman = 0,98). Apresentado em seis faixas de 10 pp, isso corresponde a
   90,4 % de acerto e 100 % das predições dentro de uma faixa adjacente.

2. **Resultado da tarefa auxiliar.** A classificação da via é praticamente
   resolvida (F1 = 0,990 em teste; 98,56 % ± 0,22 em cinco campanhas
   independentes), o que valida a arquitetura em dois estágios.

3. **Achado metodológico principal.** O fator determinante foi a **representação
   do sinal**: descritores estatísticos no tempo são praticamente cegos à
   degradação (|*r*| ≈ 0,15), enquanto o envelope espectral capturado por MFCC
   atinge |*r*| até 0,999 — resultado previsto pelas Equações (7) e (8) e
   confirmado experimentalmente.

4. **Achado sobre delineamento experimental.** Sortear um perfil de via distinto
   para cada simulação mascara o efeito da degradação; o delineamento pareado,
   Equação (19), o revela.

5. **Achado sobre a formulação do problema.** Tratar a degradação como
   **regressão** em vez de classificação em N classes reduz o erro de 3,60 para
   0,96 p.p. com um modelo muito mais simples — a relação é suave e monotônica, e
   a classificação descarta essa estrutura. Quanto às perdas, a penalidade
   ordinal contribui no regime de poucos dados e se torna dispensável quando
   representação e volume são adequados; os termos physics-informed atuam
   principalmente reduzindo a variância entre inicializações (≈3×).

6. **Limitação principal.** Ausência de ruído de medição nas simulações, o que
   torna os resultados um limite superior otimista frente a hardware real.

7. **Trabalhos futuros.** Ruído de sensor sintético; ampliação do conjunto de
   dados (a curva de escala não saturou); degradação independente de rigidez e
   amortecimento; validação em veículo instrumentado.

---

## 10.6 Figuras disponíveis

Todas em `03_RESULTADOS/figuras/`, geradas por `01_CODIGO/analise/Comparacao_Modelos.py`
(1–10), `01_CODIGO/analise/Teste_ForaDaGrade.py` (11–12) e
`01_CODIGO/analise/Figuras_Espectro_MFCC.py` (13–14) — reprodutíveis a qualquer
momento.

| Arquivo | Conteúdo | Onde usar |
|---|---|---|
| `fig1_comparacao_modelos_10pp.png` | Acerto exato × ±1 classe, 5 modelos, grade 10 p.p. | Resultados — comparação |
| `fig2_comparacao_modelos_5pp.png` | Idem, grade de 5 p.p. | Estudo de resolução |
| `fig3_erro_pontos_percentuais.png` | Erro médio em p.p., ambas as grades | Resultados — métrica principal |
| `fig4_treino_vs_teste.png` | F1 treino × teste — evidencia sobreajuste | Discussão |
| `fig5_matriz_ridge_10pp.png` | Matriz de confusão do modelo final | Resultados — modelo final |
| `fig6_matriz_rf_10pp.png` | Matriz do Random Forest, para contraste | Discussão |
| `fig7_curva_escala_dados.png` | F1 e ±1 classe versus nº de campanhas | Resultados — escala |
| `fig8_quadro_mfcc.png` | Sinal × ruído e erro por comprimento de quadro | Estudo de sensibilidade |
| `fig9_ridge_dispersao_erro.png` | Predito × real e histograma do erro | Resultados — modelo final |
| `fig10_matriz_ridge_5pp.png` | Matriz de confusão, grade de 5 p.p. | Estudo de resolução |
| `fig11_resposta_fora_da_grade.png` | Predito × real em graus inéditos — Ridge contínua, PINN em degraus | **Resultados — validação final** |
| `fig12_erro_fora_da_grade.png` | Erro por nível fora da grade, 3 modelos | **Resultados — validação final** |
| `fig13_espectro_degradacao.png` | Espectro do assento × degradação; RMS satura, centroide desloca | **Fundamentação / Metodologia — justifica o MFCC** |
| `fig14_pipeline_mfcc.png` | Banco mel → log-energias → MFCC → assinatura discriminante | **Metodologia — a representação** |

### Figuras ainda a produzir

| # | Elemento | Como obter |
|---|---|---|
| A | Esquema do modelo de 20 GL com os pontos de medição | desenhar (Inkscape/PowerPoint) a partir de `02_…md` §2.1 |
| B | PSD das classes ISO 8608 (log-log) | plotar as Equações (13)–(14) |

A antiga pendência "espectro do assento em duas degradações" foi **produzida** e
superada: é a Figura 13, que mostra seis graus de degradação e acrescenta a
comparação direta entre um descritor no tempo e um no espectro. Ver
`04_metodologia_features.md` §4.5.

### Tabelas recomendadas

| # | Conteúdo | Fonte |
|---|---|---|
| 1 | Parâmetros do modelo veicular | `02_…md` §2.1 |
| 2 | Classes ISO 8608 e *G*d(*n*₀) | `02_…md` §2.4 |
| 3 | Correlação das features com deg_pct | `04_…md` §4.2 e §4.3 |
| 4 | Matriz de confusão — via | `06_…md` §6.1 |
| 5 | Comparação de modelos (exato × ±1 classe) | `12_…md` §12.2 e §12.3 |
| 6 | Treino × teste (sobreajuste) | `12_…md` §12.5 |
| 7 | Síntese das três validações | `14_…md` §14.5 |
| 8 | Regressão × classificação fora da grade | `14_…md` §14.6 |
| 7 | Ablação das perdas | `06_…md` §6.5 |
