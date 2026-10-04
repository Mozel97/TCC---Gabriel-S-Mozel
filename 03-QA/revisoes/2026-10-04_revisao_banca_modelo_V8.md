# Revisão de banca: TCC "Análise de vibrações utilizando machine learning para detecção de degradação de suspensão veicular"

- **Data:** 04/10/2026.
- **Modelo de referência:** TCC-Mecanica-RELATORIO-2026-1, versão V8 (fevereiro de 2026). Pontos duvidosos conferidos também no .docx do modelo (`01-Documentacao/Versoes-anteriores/modelo_DEMEC_relatorio_2026-1.docx`).
- **Arquivo revisado:** `01-Documentacao/LaTeX/TCC_Gabriel_Mozel.pdf`, gerado em 04/10/2026 às 00:30, 27 páginas, igual a `build/main.pdf`, e os fontes `.tex` e `.bib`. O PDF já inclui a alteração não commitada de `2-capitulos/01-introducao.tex`.
- **Tipo de trabalho:** estudo de problema físico, numérico (simulação de um modelo de 20 GL e aprendizado de máquina). Não é experimental nem de projeto. A análise de incertezas não é cobrada; o caso de estudo deve trazer procedimento, programas usados e sequência de cálculo.
- **Páginas:** citadas pela numeração impressa. Pré-texto i a viii (capa = i, sem número), texto 1 a 15, pós-texto 16 a 19.

---

## 1. Veredito

Não está pronto para a banca. Os três problemas que mais pesam:
1. Pré-texto com sobras do modelo e dados errados: "Prof. ou Profa. [preencher]" em amarelo na folha de aprovação, título duplicado na capa, ficha-exemplo do modelo na p. ii, data com dia, referência do Resumo e do Abstract fora do texto do modelo. O capítulo 1 se chama "INTRODUÇÃO2222".
2. Figuras e equações fora da regra: as sete legendas de figura estão acima da figura, e nenhuma das seis equações traz logo depois os termos com unidade.
3. Estrutura: objetivo antes da revisão, revisão sem o que cada trabalho concluiu, ensaios descritos só nos resultados e nas discussões, Conclusão sem os objetivos 1 e 3.

---

## 2. Problemas em ordem de gravidade

### 1. [OBRIGATÓRIO] Folha de aprovação com sobras do modelo
- **Onde:** p. iii. "Orientador(a): Prof. ou Profa. [preencher]" e as três linhas da Comissão de Avaliação "Prof. ou Profa. [preencher]", todas com fundo amarelo.
- **Regra:** orientador e os três membros com "Prof." ou "Profa.", um ou outro, nunca os dois. "preencher" e "Prof. Ou Profa." são sobra do modelo. "Orientador(a)" é sobra do mesmo tipo de "Aluno/Aluna".
- **Fazer:** preencher `\orientador`, `\membrobancaum`, `\membrobancadois` e `\membrobancatres` em `dados.tex`, sem `\colorbox`. Trocar "Orientador(a):" por "Orientador:" ou "Orientadora:" em `config/layout-aprovacao.tex`, linha 29.

### 2. [OBRIGATÓRIO] Título duplicado na capa
- **Onde:** capa (p. i). Sai "ANÁLISE DE VIBRAÇÕES UTILIZANDO MACHINE LEARNING PARA DETECÇÃO DE DEGRADAÇÃO DE SUSPENSÃO VEICULAR DETECÇÃO DE DEGRADAÇÃO DE SUSPENSÃO VEICULAR POR VIBRAÇÃO".
- **Regra:** a capa traz o título do trabalho.
- **Fazer:** `config/layout-capa.tex`, linha 19, imprime `\@shortTitle` logo depois do título. Apagar a linha.

### 3. [ESTILO] Capítulo 1 com o título "INTRODUÇÃO2222"
- **Onde:** p. 1, título do capítulo, e sumário (p. viii).
- **Por quê:** é a primeira linha do texto que a banca lê.
- **Fazer:** `2-capitulos/01-introducao.tex`, linha 1: voltar para `\section{Introdução}`. A alteração não foi commitada.

### 4. [OBRIGATÓRIO] Data com dia, gerada na compilação
- **Onde:** capa e p. iii: "Porto Alegre, 4 de outubro de 2026".
- **Regra:** "Porto Alegre, mês de ano" na capa e na folha de aprovação.
- **Fazer:** em `dados.tex`, linha 26, trocar `\date{\today}` pelo mês de entrega (ex.: `\date{outubro de 2026}`). Hoje a data muda a cada compilação. O campo `\dataaprovacao` não é usado em lugar nenhum: `config/layout-aprovacao.tex`, linha 40, imprime `\@date`. Preencher `\dataaprovacao` não muda o PDF, e o aviso de "campos em amarelo" do `compilar_tcc.sh` continua contando esse campo. Usar `\@dataaprovacao` na linha 40 ou apagar o campo.

### 5. [OBRIGATÓRIO] Página de catalogação com a instrução e a ficha-exemplo do modelo
- **Onde:** p. ii. Parágrafo "Página obrigatória com a ficha catalográfica que consiste..." e a imagem com "Sobrenome, Nome do Autor, ano de nascimento-" e "Orientador: Xxxxx Xxxxx xx Xxxxx".
- **Regra:** a página DADOS INTERNACIONAIS DE CATALOGAÇÃO é obrigatória. Texto de instrução e exemplo esquecido são sobra do modelo. Na versão final entra a ficha gerada no SBUFRGS, como imagem.
- **Fazer:** gerar a ficha no SBUFRGS e passar o arquivo em `\fichacatalografica{}` (`dados.tex`). O layout tira o texto e a imagem-exemplo quando o campo é preenchido. Se a ficha não existir na versão da banca, deixar só o título da página.

### 6. [OBRIGATÓRIO] Referência antes do Resumo e do Abstract fora do modelo
- **Onde:** p. iv e p. v.
- **Regra:** "Sobrenome, Nome. **Título**. ano. número de páginas. Monografia de Trabalho de Conclusão do Curso em Engenharia Mecânica – Curso de Engenharia Mecânica, Universidade Federal do Rio Grande do Sul, Porto Alegre, ano." No Abstract: "Family name, Name. **Title**. year. Number of pages. Mechanical Engineering End of Course Monography – Mechanical Engineering degree, The Federal University of Rio Grande do Sul, Porto Alegre, year."
- **O que está:** "Projeto de Trabalho de Conclusão de Curso em Engenharia Mecânica" no lugar de "Monografia de Trabalho de Conclusão do Curso em Engenharia Mecânica". No Abstract, "Final Monograph Project of the Mechanical Engineering, Federal University of Rio Grande do Sul", sem "Mechanical Engineering degree" e sem "The". O título não está em negrito em nenhuma das duas páginas (pdffonts: só Times regular nas pp. iv e v).
- **Fazer:** em `config/layout-referencias.tex`, usar `\textbf{\@title{}}` e `\textbf{\@titleEN{}}` e escrever o texto fixo do modelo no lugar de `\@disciplina{} em \@curso{}` (linha 9) e de `\@disciplinaEN{} of the \@cursoEN{}` (linha 23).

### 7. [OBRIGATÓRIO] Legenda acima das figuras
- **Onde:** Figuras 1 a 7 (pp. 3, 6, 8, 10, 11 e 12).
- **Regra:** figura e legenda centralizadas, legenda embaixo da figura. No .docx do modelo a imagem vem antes da legenda.
- **Fazer:** em cada ambiente `figure`, pôr `\caption{...}\label{...}` depois do `\includegraphics`, com o `\source` por último.

### 8. [OBRIGATÓRIO] Equações sem a descrição dos termos com unidade
- **Regra:** logo depois da equação, a descrição dos termos com unidade, no formato "sendo k a condutividade térmica do material (W/(m K)) e T a sua temperatura (K)".
- **Onde e o que falta:**
  - Eq. (1), Seção 3.1, p. 4: nenhuma unidade. `{q̇}` e `{q̈}` não são descritos.
  - Eq. (2), Seção 3.2, p. 4: `G_d(n)` e `G_d(n_0)` sem unidade (m³). A unidade de `n` vem por extenso.
  - Eq. (3), Seção 3.4, p. 4: `k_1`, `k_1,nom`, `c_1` e `c_1,nom` aparecem antes da equação e sem unidade. Depois dela só se descreve `s`.
  - Eq. (4), Seção 3.4, p. 5: nenhuma descrição depois. `{φ}` e `ω` não são definidos no texto.
  - Eq. (5), Seção 3.4, p. 5: `f_roda` é descrito antes; `k_t` e `m_1` vêm sem unidade.
  - Eq. (6), Seção 3.5, pp. 5 e 6: `c_q`, `M` e `q` não são descritos; `E_m` e `ε` vêm sem unidade.
- **Fazer:** trocar cada "onde ..." por "sendo ..." com todos os termos e a unidade entre parênteses. Custa de quatro a seis linhas no total (ver o limite de páginas na seção 4).

### 9. [OBRIGATÓRIO] Objetivo antes da revisão, revisão fora da Introdução
- **Onde:** o Capítulo 1 termina com a questão de pesquisa e os objetivos (p. 1). A revisão é o Capítulo 2 (pp. 1 e 2).
- **Regra:** a Introdução tem motivação, revisão bibliográfica e objetivo. O objetivo vem depois da revisão, e antes dele a questão de pesquisa.
- **Fazer:** transformar o Capítulo 2 em seções da Introdução (1.1 Motivação, 1.2 Revisão bibliográfica, 1.3 Questão de pesquisa e objetivos). Passar a questão de pesquisa e os objetivos para depois da Tabela 1. Um título de capítulo a menos ajuda no limite de páginas.

### 10. [OBRIGATÓRIO] Revisão sem "como foi feito" e sem "o que concluiu"
- **Onde:** Seções 2.1 a 2.3 (pp. 1 e 2).
- **Regra:** para cada trabalho citado, o que foi feito, como foi feito e o que concluiu.
- **Situação:** nenhum trabalho traz conclusão ou resultado.
  - Jardine et al. (2006) e Surucu et al. (2023): só o tema.
  - Menegazzo (2021) e Folz (2021): o que e como, sem resultado.
  - Guba et al. (2006) e Bedük et al. (2013): "quantificam o efeito", sem dizer qual.
  - Zehelein et al. (2020), Ott et al. (2024), Ott et al. (2025) e Băicoianu et al. (2022): o que e como, sem acurácia nem conclusão.
  - Davis e Mermelstein (1980) e Abdul e Al-Talabani (2022): só a proposta.
- **Fazer:** uma oração por trabalho com o resultado principal. [falta: os números de cada artigo]

### 11. [OBRIGATÓRIO] Motivação sem o que levou ao tema
- **Onde:** Introdução, 1º parágrafo (p. 1), "O estudo da dinâmica vertical veicular...".
- **Regra:** a motivação traz o que levou o autor ao tema, seguido da justificativa.
- **Situação:** a justificativa existe (2º e 3º parágrafos). O que levou ao tema não aparece, e o 1º parágrafo é genérico (seção 3, trecho 1).
- **Fazer:** uma ou duas frases impessoais com a origem do tema. [falta: origem do tema, por exemplo a linha do grupo (Menegazzo, 2021; Folz, 2021) ou a base de Fedatto (2019)]

### 12. [OBRIGATÓRIO] Métodos descritos só nos resultados e nas discussões
- **Regra:** equacionamento e metodologia ficam na fundamentação e no caso de estudo, não misturados com os resultados.
- **Onde:**
  - Seção 5.4 e Tabela 6: "campanha fatorial de 484 simulações" (onze velocidades × onze níveis de saúde). Não está em 4.2 nem na Tabela C.1.
  - Seção 5.8: reamostragem a 500 e 200 Hz em seis registros; ruído branco de 100 e 300 µg/√Hz; "variante destinada a hardware desconhecido"; varredura de quinze velocidades, quatro registros por ponto, vias B e C, saúde de 70 e 90 %.
  - Seção 6.2: um parâmetro degradado por vez (12 a 18 registros por condição), ganho de 3 %, pneu, carga, ocupantes de 60 e 110 kg, suporte do telefone.
  - Seção 6.4: "48 simulações inéditas em formato de intercâmbio". O formato não é dito.
  - Seção 6.6: buraco de 3 cm por 1 m em 18 registros.
  - Figura 4 (diagrama da cascata, que é método) está em 5.5.
  - O inverso também ocorre: 3.3 traz um resultado do "sistema final" (variação máxima de 0,54 p.p. com passo de 0,1 ms) antes de o sistema ser definido.
- **Fazer:** em 4.2, uma subseção curta de ensaios complementares, uma linha por ensaio (número de simulações, condições, o que se mede), com as linhas correspondentes na Tabela C.1. Mover a Figura 4 para 4.4. Os números novos de 6.2, 6.4 e 6.6 vão para o Capítulo 5; a discussão só interpreta.

### 13. [OBRIGATÓRIO] Resumo sem conclusão qualitativa
- **Onde:** p. iv, última frase: "A cascata supera Random Forest, LSTM, NARX e redes informadas pela física."
- **Regra:** o Resumo tem objetivo, metodologia, resultados quantitativos e conclusão qualitativa, e se sustenta sozinho.
- **Situação:** a última frase é uma comparação sem número, não a resposta à questão de pesquisa. O Resumo não diz que a resposta vale só em simulação, nem que o sistema não identifica perda isolada de amortecimento (6.2).
- **Fazer:** trocar a última frase pela conclusão: viável em simulação, com acelerômetro rigidamente acoplado ao assento, sem identificar perda isolada de amortecimento, dependente de validação experimental. O Resumo tem 193 palavras; cortar na primeira ou na segunda frase para caber.

### 14. [ESTILO] Resumo e Abstract com frases que o texto não sustenta
- **Onde:** p. iv e p. v.
- **Situação:**
  - (a) "a via é identificada com 99,9 % de acurácia" em 864 simulações: no teste de 864 a acurácia foi 100,00 % (Tabelas 3 e 7). 99,91 % é a média da validação cruzada (5.2).
  - (b) "desloca a resposta em frequência sem alterar sua amplitude": o valor eficaz cai 7,5 % (5.1, Figura 3c), `c_0` cai 1,78 (Figura 2d) e a Seção 3.4 diz "altera pouco a amplitude".
  - (c) "com todas as predições dentro de uma faixa de 10 pontos percentuais": o medido foi "nenhuma estimativa discretizada a mais de uma faixa da classe correta" (Tabela 7, "Dentro de ±1 faixa"). Isso admite erro acima de 10 p.p.
  - (d) "gera 14 400 simulações": o sistema final foi treinado na campanha C refeita com velocidades contínuas, gerada depois e fora das 14 400 (nota da Tabela C.1). 7 920 das 14 400 são da campanha D, de um estudo não reportado.
  - (e) "A cascata supera ... LSTM, NARX": ver item 15.
- **Fazer:** corrigir as mesmas frases no Resumo e no Abstract.

### 15. [ESTILO] Comparação com LSTM e NARX não equivalente; Tabela 4 com o simulador antigo
- **Onde:** Tabela 4 (p. 9), Seção 6.1 (p. 13), Resumo, Abstract e Conclusão (2º parágrafo).
- **Situação:** a nota da Tabela 4 diz que todas as linhas usam o simulador anterior à correção. A Seção 4.1 diz que a correção "exigiu regerar todas as simulações". LSTM e NARX só aparecem na Tabela 4 (descritores estatísticos, simulador antigo); a LSTM com perdas auxiliares aparece na Tabela 6 (grade fixa). Nenhuma das duas foi avaliada sobre os coeficientes cepstrais da Tabela 5. Mesmo assim, 6.1 diz que o modelo linear "supera arquiteturas recorrentes ... sobre os mesmos dados", o Resumo diz que a cascata supera LSTM e NARX, e a Conclusão apoia uma contribuição na Tabela 4. A Tabela 4 ainda mistura alvo e métrica: "saúde contínua" com "F1 macro = 0,904".
- **Fazer:** refazer a Tabela 4 com o simulador corrigido ou retirar as conclusões que dependem dela. Restringir a frase do Resumo e de 6.1 ao que a Tabela 5 compara (Random Forest, PINN e regressão logística).

### 16. [OBRIGATÓRIO] Conclusão não retoma os objetivos 1 e 3
- **Onde:** Capítulo 7 (p. 15).
- **Regra:** a Conclusão retoma os objetivos da Introdução.
- **Situação por objetivo:**
  - 1, implementar o modelo e verificar a conversão: não aparece. Falta dizer que a conferência achou o erro na matriz de rigidez e que a verificação foi de parâmetros e matrizes, sem séries temporais (4.1).
  - 2, gerar o banco e extrair os atributos: aparece em parte (descritores estatísticos contra cepstrais).
  - 3, comparar modelos sobre os mesmos dados: não aparece como resultado. A Tabela 5 dá 0,51 p.p. para Ridge contra 3,36 a 4,14 das alternativas, e a Conclusão não cita.
  - 4, avaliar em condições ausentes do treino: respondido (3,19 e 3,00 p.p.).
- **Fazer:** um período por objetivo, na ordem de 1 a 4.

### 17. [OBRIGATÓRIO] Conclusão sem base nos resultados
- **Onde:** Capítulo 7, 4º parágrafo: "A arquitetura dispensa a instalação de sensores dedicados ..., como o de um telefone celular" e "foi organizada como pacote de software autocontido, descrito no Apêndice A".
- **Regra:** a maior parte do conteúdo da conclusão já está nos resultados; conclusão sem base neles é erro.
- **Situação:** nenhum ensaio usou telefone. Os resultados apontam o contrário do tom da frase: ruído no nível de acelerômetros MEMS levou o erro de 1,64 para 8,7 e 14,6 p.p. (5.8), e um suporte com ressonância a 4 ou 6 Hz deslocou a estimativa em +45 a +75 p.p. (6.2). O pacote de software não tem resultado no texto.
- **Fazer:** reescrever com esses números ou cortar a frase. Tirar o pacote da Conclusão.

### 18. [OBRIGATÓRIO] Conclusão começa pelo mais importante
- **Onde:** Capítulo 7, 1º parágrafo, "O trabalho investigou se o grau de degradação...": abre com a resposta à questão de pesquisa.
- **Regra:** das conclusões mais simples para as mais importantes.
- **Fazer:** abrir pela verificação do modelo e pelo banco de simulações, passar pela comparação de modelos e pelo delineamento das velocidades e fechar com a resposta à questão. As sugestões de trabalhos futuros ficam no fim, como já estão.

### 19. [OBRIGATÓRIO] Figura 7 aparece antes de ser citada
- **Onde:** Seção 5.8, p. 12. A figura vem depois do 1º parágrafo ("Em seis registros reamostrados..."), que não a cita. A primeira citação está no parágrafo seguinte ("O estudo de maior consequência...").
- **Regra:** a figura é citada no texto antes de aparecer.
- **Fazer:** mover o ambiente `figure` para depois desse parágrafo.

### 20. [OBRIGATÓRIO] Figura 2 sem discussão
- **Onde:** Seção 3.5, p. 6. O texto diz só "A Figura 2 mostra as etapas do cálculo".
- **Regra:** toda figura é citada, descrita e discutida.
- **Situação:** a figura traz dois resultados que o texto não comenta. A maior diferença entre níveis de saúde está na banda de 4,3 Hz (painel b), longe do modo 2 (1,36 a 1,60 Hz). `c_0` cai 1,78 com a degradação, "energia total cai" (painel d), o que contradiz o Resumo (item 14b).
- **Fazer:** duas frases: por que a maior diferença aparece em 4,3 Hz e o que a queda de `c_0` significa.

### 21. [OBRIGATÓRIO] Figuras e legendas sem o significado dos símbolos
- **Regra:** o conjunto figura mais legenda é compreensível fora do texto, com o significado dos símbolos usados.
- **Onde:**
  - Figura 1 (p. 3): `a_1`, `a_8`, `m_20`, `m_a`, `m_c`, `k_a`, `c_a` e `m_2` não estão na legenda nem na nomenclatura. A legenda fala em "suspensão dianteira esquerda", mas a vista lateral só marca "dianteira".
  - Figura 4 (p. 10): `a_8`, `a_1`, `v` e "α = 0,01" sem explicação na legenda.
  - Figura 6 (p. 12): a legenda fala em "regressão e classificação"; os painéis dizem "Ridge" e "PINN".
  - Figura 7 (p. 12): a legenda não menciona o painel inferior (acerto do Estágio 1) nem a linha pontilhada de 5 p.p.
- **Fazer:** completar as legendas (ex.: "`a_8`: aceleração no assento; `a_1`: aceleração no chassi") e pôr os símbolos na nomenclatura.

### 22. [OBRIGATÓRIO] Citações com três autores sem et al
- **Onde:**
  - Jardine, Lin e Banjevic (2006) e (JARDINE; LIN; BANJEVIC, 2006): Introdução e 2.1.
  - Surucu, Gadsden e Yawney (2023): Introdução e 2.1.
  - Zehelein, Hemmert-Pottmann e Lienkamp (2020): 2.2, Tabela 1 e 6.5.
  - Băicoianu, Stănoiu e Velea (2022): 2.2, Tabela 1 e 6.5.
  - Stevens, Volkmann e Newman (1937): 2.3.
  - Hastie, Tibshirani e Friedman (2009) e (HASTIE; TIBSHIRANI; FRIEDMAN, 2009): 2.3 e 3.6.
  - (RAISSI; PERDIKARIS; KARNIADAKIS, 2019): 2.3 e 3.6.
- **Regra:** três autores ou mais: et al depois do primeiro, "Arias et al (2008)".
- **Fazer:** o `abntex2-alf.bst` só usa et al. a partir de quatro autores (padrão `abnt-etal-cite=3`). Em `config/configuracoes.cls`, linha 149: `\RequirePackage[alf,abnt-etal-cite=2]{abntex2cite}` e testar. O exemplo do modelo grafa "et al" sem ponto; o abnTeX2 imprime "et al.". Ajustar se o orientador cobrar.

### 23. [OBRIGATÓRIO] Periódico e livro em itálico, não em negrito
- **Onde:** lista de referências, pp. 16 a 18, todas as entradas.
- **Regra:** título do livro ou nome do periódico em negrito. O .docx do modelo usa negrito.
- **Fazer:** acrescentar `abnt-emphasize=bf` no mesmo `\RequirePackage` do item 22.

### 24. [OBRIGATÓRIO] Entradas fora do padrão ABNT dos exemplos
- **Regra:** padrão ABNT dos exemplos do modelo, com volume, número, páginas e ano.
- **Onde:**
  - Folz (2021) e Menegazzo (2021), pp. 16 e 17: saem como "Dissertação (Trabalho de Conclusão de Curso (Engenharia Mecânica))", com o mês como número solto ("11 2021", "5 2021"). São TCCs (o LUME confirma). No `.bib`: `@thesis` com `type = {Trabalho de Conclusão de Curso (Graduação em Engenharia Mecânica)}` e sem `month`.
  - Guba et al. (2006), p. 16: sem volume. As fontes encontradas indicam SAE Transactions, v. 115, n. 6, p. 400 a 408, artigo SAE 2006-01-0563 (conferir).
  - Ott et al. (2024), p. 17: "In: Advanced Vehicle Control Symposium. [S.l.]: Springer". Os anais são do 16th International Symposium on Advanced Vehicle Control (AVEC 2024). Faltam local e o nome completo dos anais.
  - Ott et al. (2025), p. 17: "[s.n.]". A editora é a IEEE.
  - Băicoianu et al. (2022), p. 16: "In: TRANSILVANIA UNIVERSITY OF BRAŞOV." aparece como autor do evento (vem do campo `organization`). Faltam editora e páginas.

### 25. [OBRIGATÓRIO] Sumário sem REFERÊNCIAS e com título fora do padrão
- **Onde:** p. viii. O sumário passa de "7 CONCLUSÃO 15" para "APÊNDICES 18"; falta "REFERÊNCIAS 16". O título sai "Sumário" em negrito, com cerca de 17 pt. RESUMO, ABSTRACT e NOMENCLATURA saem em 12 pt, maiúsculas, sem negrito, e o modelo usa "SUMÁRIO".
- **Regra:** o sumário bate com os títulos do trabalho. Times New Roman 12.
- **Fazer:** em `\postexto` (`config/configuracoes.cls`, linha 675 em diante), pôr `\phantomsection\addcontentsline{toc}{section}{REFERÊNCIAS}` antes de `\bibliography`. No título, `\renewcommand{\cfttoctitlefont}{\normalfont\normalsize}` e o nome "SUMÁRIO" (com babel, via `\addto\captionsbrazil{...}`). As páginas do sumário conferem todas com o PDF.

### 26. [OBRIGATÓRIO] Fundamentação repete a revisão
- **Onde:** Seção 2.3, de "A regressão de Ridge (HOERL; KENNARD, 1970) trata a colinearidade..." até o fim do parágrafo, e Seção 3.6. As duas citam os mesmos métodos (Ridge, Random Forest, LSTM, NARX, PINN) com as mesmas fontes.
- **Regra:** a fundamentação não se confunde com a revisão bibliográfica.
- **Fazer:** deixar os métodos só em 3.6 e cortar de 2.3. São cerca de cinco linhas a menos.

### 27. [OBRIGATÓRIO] Apêndice B não é citado no texto
- **Onde:** Apêndice B, p. 18. O texto cita o Apêndice A (3.5 e Conclusão) e o C (4.2), nunca o B.
- **Regra:** cada apêndice é citado no texto.
- **Fazer:** citar em 3.1 ou 4.1. O Apêndice B também não traz os parâmetros: remete ao "repositório do trabalho", sem endereço. Sem `k_1,nom`, `c_1,nom`, `k_t` e `m_1` não se conferem os 9,26 e 8,52 Hz da Eq. (5). Pôr a tabela de parâmetros ou o link. O pós-texto tem 4 de 5 páginas.

### 28. [OBRIGATÓRIO] Unidades fora do SI
- **Onde:** velocidade em km/h em todo o texto (3.3, 4.2, 5.8, 6.3, 6.4, 6.6, Figura 7, Tabela C.1), enquanto a nomenclatura declara `v` em [m s⁻¹]. Densidade de ruído em µg/√Hz (5.8).
- **Regra:** grandezas em unidades do SI.
- **Fazer:** velocidade em m/s (20 a 120 km/h = 5,6 a 33,3 m/s). Ruído em m s⁻²/√Hz (100 µg/√Hz ≈ 9,8 × 10⁻⁴ m s⁻²/√Hz; 300 µg/√Hz ≈ 2,9 × 10⁻³ m s⁻²/√Hz). Se o orientador aceitar km/h, ao menos a nomenclatura precisa dizer km/h.

### 29. [OBRIGATÓRIO] Nomenclatura com símbolo de dois significados e siglas faltando
- **Onde:** pp. vi e vii.
- **Situação:** "c" é amortecimento (`c_1`, `[C]`) e coeficiente cepstral (`c_q`); com q = 1, `c_1` vira as duas coisas. "q" é o vetor dos graus de liberdade (`{q}`) e a ordem do coeficiente cepstral (`q`). MEMS (5.8 e 6.6) e RMS (Figura 3c) não estão definidos. `X`, `y` e `β` estão na nomenclatura e não aparecem no texto.
- **Regra:** nenhum símbolo com dois significados; todo símbolo na nomenclatura ou definido no texto.
- **Fazer:** outra letra para o coeficiente cepstral e para a sua ordem. Incluir MEMS. Trocar "RMS" por "valor eficaz" na figura. Tirar `X`, `y` e `β` ou usá-los numa equação da regressão de Ridge.

### 30. [OBRIGATÓRIO] Tabelas em 10 pt
- **Onde:** Tabelas 1 a 8 e C.1, com legendas, fontes e notas em `\footnotesize` (10 pt).
- **Regra:** Times New Roman 12. As tabelas do .docx do modelo estão em 12 pt. Para as legendas, o próprio modelo usa 10 pt na Figura 1 e 12 pt na Figura 2: conferir com o orientador.
- **Fazer:** se o orientador cobrar 12 pt nas tabelas, o texto passa de 15 páginas. Planejar os cortes antes (seção 4, limite de páginas).

### 31. [RECOMENDADO] Agradecimentos ausentes
- **Onde:** pré-texto.
- **Regra:** opcionais, mas bastante desejáveis.
- **Fazer:** escrever em `1-pre-texto/01-agradecimentos.tex`.

### 32. [RECOMENDADO] Resultados mais em tabela do que em gráfico
- **Onde:** Capítulo 5: seis tabelas (3 a 8) e quatro gráficos.
- **Regra:** resultados de preferência em forma visual; prefira gráfico a tabela.
- **Fazer:** a Tabela 6 (oito variantes) e a Tabela 8 (linhas de base) cabem em gráficos de barras. A Tabela 3 (matriz sem nenhum erro) cabe numa frase e libera cerca de oito linhas.

### 33. [RECOMENDADO] Resultados não começam pelo óbvio
- **Onde:** as linhas de base e o teste de permutação (5.6), a parte mais simples, vêm depois do sistema final (5.5). Quais tabelas usam grade fixa e quais usam velocidades contínuas só aparece no fim do capítulo (5.8, último parágrafo).
- **Regra:** começar pelo óbvio e ir sofisticando a análise.
- **Fazer:** abrir o Capítulo 5 com essa informação e com as linhas de base.

### 34. [ESTILO] Contradição na Seção 5.6
- **Onde:** p. 10, "Na validação cruzada, a diferença entre classe predita e real, 3,29 contra 3,21 pontos percentuais, mede o custo...". A diferença é 0,08 p.p., e a frase seguinte diz que diferenças menores que 0,1 p.p. não são interpretáveis.
- **Fazer:** dizer que o custo de propagar o erro do Estágio 1 não se distingue da variabilidade entre dobras.

### 35. [ESTILO] Campanhas mal explicadas
- **Onde:** Seção 4.2, p. 7.
- **Situação:**
  - (a) Campanha D: 7 920 simulações, 55 % do banco, num "estudo de resolução não reportado".
  - (b) A Seção 5.5 diz que a cascata foi treinada na campanha de velocidades contínuas; a 4.2 diz que a campanha A é "usada na classificação da via". Não fica claro para que a A serviu no sistema final.
  - (c) Campanha B "na validação da correção do simulador", enquanto a 4.1 diz que não houve comparação de séries temporais.
  - Uma frase só lista as cinco campanhas, com dois-pontos e quatro ponto e vírgulas.
- **Fazer:** reportar a D ou tirá-la da conta; dizer o papel da A e o que a B validou; dividir a frase.

### 36. [ESTILO] Parâmetros e hiperparâmetros fora do texto
- **Onde:** α = 0,01 só aparece dentro da Figura 4. Não há a regularização da regressão logística, nem a configuração de Random Forest, LSTM, NARX e PINN, nem as versões das bibliotecas.
- **Por quê:** o caso de estudo de um problema físico pede programas e sequência de cálculo; sem isso o resultado não se reproduz.
- **Fazer:** tabela curta no Apêndice B, junto com os parâmetros do item 27.

### 37. [ESTILO] Figura 3 e Tabela 2 não batem à primeira vista
- **Onde:** Seção 5.1, p. 8. A 100 % de saúde o pico está em 1,8 Hz (Figura 3b, "modo alto"), mas a Tabela 2 põe o modo 2 em 1,60 Hz. O texto diz que a energia "migra de cerca de 1,8 para cerca de 1,4 Hz ..., onde se situa o modo 2 degradado".
- **Fazer:** explicar em uma frase (resolução de 0,2 Hz, contribuição do modo 4 a 1,96 Hz ou outra causa). A banca vai perguntar.

### 38. [ESTILO] Variações da Tabela 2 não batem com os valores impressos
- **Onde:** Tabela 2, p. 5. De 1,96 para 1,91 Hz dá −2,6 %, não −2,7 %. De 9,30 para 8,54 Hz dá −8,2 %, não −8,1 %. O −15,0 % confere.
- **Fazer:** se as porcentagens vêm de valores sem arredondamento, dizer na fonte da tabela. Senão, corrigir.

### 39. [ESTILO] "Erro" com dois sentidos e afirmação sem dado na Seção 5.4
- **Onde:** Tabela 5, p. 9. "Erro (p.p.)" é calculado depois da discretização em faixas (nota) e dá 0,51 para Ridge; no resto do capítulo "erro" é o erro absoluto médio contínuo (3,19). "A ordenação por acerto exato se repete na configuração de sensor único" não tem dado no texto.
- **Fazer:** renomear a coluna ("Erro após discretização") e mostrar os números do sensor único ou cortar a frase.

### 40. [ESTILO] Título do trabalho
- **Onde:** capa, p. iii e referências das pp. iv e v.
- **Situação:** "MACHINE LEARNING" em inglês, quando o texto usa "aprendizado de máquina"; "UTILIZANDO"; "DETECÇÃO", quando o trabalho estima o grau por regressão e a Seção 6.2 diz que o sistema não deve ser apresentado como detector de amortecedor desgastado.
- **Fazer:** título com as palavras do texto, por exemplo "Estimativa da degradação da suspensão veicular a partir da vibração no assento por aprendizado de máquina".

### 41. [ESTILO] Tabelas 1 e 2 com espaçamento ruim; legenda da Tabela 1
- **Onde:** Tabela 1 (p. 3) e Tabela 2 (p. 5). Colunas justificadas, com espaços largos e quebras como "convoluci-/onal", "Li-/enkamp", "estabi-/lidade" e "rolagem   e   arfagem   da".
- **Fazer:** alinhar à esquerda (`>{\raggedright\arraybackslash}p{...}`), como já está na Tabela C.1. A legenda da Tabela 1 fala em "trabalhos que propõem diagnóstico ou descritor", mas inclui Băicoianu et al. (2022), que pelo próprio texto não propõe nenhum dos dois.

### 42. [ESTILO] Letra pequena nas figuras
- **Onde:** Figura 5 (0,40 da largura do texto), Figura 7 (0,52), Figura 6 (0,62) e Figura 1 (0,72). Os rótulos internos ficam com cerca de 4 a 6 pt na página (estimativa pela largura de cada imagem).
- **Fazer:** aumentar a fonte em `02-Scripts/Python/5_figuras/Figuras_LaTeX.py` ou a largura das figuras. O LEIA-ME registra o redesenho da Figura 1 como pendente.

### 43. [ESTILO] Tabela 7 e Figura 5 caem dentro da Seção 5.6
- **Onde:** p. 11. As duas são de 5.5 e aparecem depois do texto de 5.6.
- **Fazer:** com a Figura 4 em 4.4 (item 12), sobra espaço em 5.5.

### 44. [ESTILO] Abstract com quatro diferenças pequenas
- **Comparação frase a frase (sete frases nos dois):**
  - Frase 1: "continued use" acrescenta "continued".
  - Frase 2: "occupant seat" acrescenta "occupant". "road profile" muda o sentido de "via": o que o sistema desconhece é a classe de rugosidade da via (questão de pesquisa). "smartphone" igual nas duas línguas.
  - Frase 4: "synthesised according to ISO 8608" acrescenta "synthesised". "20" virou "twenty".
  - Frases 3, 5, 6 e 7: fiéis. As correções dos itens 13 e 14 valem também para o Abstract.
- **Fazer:** "road" ou "road roughness class" na frase 2. O resto pode ficar.

### 45. [ESTILO] Nome do autor, número de páginas e espaço sobrando na referência
- **Onde:** pp. iv e v, "Silva Mozel, Gabriel. ... 19 p."
- **Situação:** a ABNT entra pelo último sobrenome ("MOZEL, Gabriel Silva"), forma que a ficha do SBUFRGS também vai usar; a macro corta o nome no primeiro espaço. "19 p." conta só as páginas em arábico; o PDF tem 27. Há um espaço sobrando no início da referência e do primeiro parágrafo do Resumo e do Abstract.
- **Fazer:** seguir a forma da ficha. Decidir com o orientador se o número é 19 ou 27. Tirar o espaço: vem da quebra de linha depois de `\resumo{`, de `\myabstract{` e da abertura das macros em `config/layout-referencias.tex`.

### 46. [ESTILO] Nomes próprios em minúscula e sobrenome errado na lista
- **Onde:** pp. 16 a 18: "numpy", "Pytorch", "python", "Scipy", "part i". "SHETH, I.; KAHOU, S. E." e "(SHETH; KAHOU, 2023)", quando o sobrenome é Ebrahimi Kahou, como está no próprio `.bib`.
- **Fazer:** proteger com chaves no `.bib` (`{NumPy}`, `{PyTorch}`, `{Python}`, `{SciPy}`, `{Part I}`) e escrever `{Ebrahimi Kahou}, Samira`.

### 47. [ESTILO] Números das fórmulas em outra fonte
- **Onde:** pdffonts mostra Latin Modern (LMRoman) nas pp. vi, 4, 5, 8, 9, 12 e 13. Dígitos e texto reto em modo matemático saem em Latin Modern ao lado de dígitos em Times: "n₀ = 0,1" e "0,01 a 2,5" na mesma linha da p. 4; "−15,0 %" na Tabela 2.
- **Fazer:** configurar a fonte reta da matemática para Times (ex.: `\setmathrm{Times New Roman}` em `config/configuracoes.cls`, depois da linha 82, e testar) ou escrever números isolados fora do modo matemático.

---

## 3. Trechos com cara de IA

**1. "O estudo da dinâmica vertical veicular é um campo consolidado, entretanto vem apresentando contates evoluções..."** (Introdução, 1º parágrafo, p. 1)
- Soa genérico: abertura do tipo "com o avanço da tecnologia", que caberia em qualquer TCC da área. Não tem número, equipamento nem fonte, e o tom destoa do resto do texto, seco e cheio de números.
- Redação: "contates" (constantes); "a crescente automatização dos meios automotivos buscam por mais sistemas" fica sem sujeito; "crescente" e "mais" repetidos.
- Falta: [falta: fonte ou dado que sustente a frase sobre digitalização e automatização].
- Reescrita: cortar a primeira frase, abrir pelo problema (hoje no 2º parágrafo) e manter a frase do modelo: "O trabalho usa o modelo de 20 graus de liberdade de Fedatto (2019), que acopla um veículo completo (full car) a um modelo biodinâmico do ocupante."

**2. "Este modelo é a base numérica de todo o trabalho."** (Introdução, 1º parágrafo, p. 1)
- Frase de fecho que repete a anterior. Cortar.

**3. "A suspensão concilia aderência, conforto e controle do veículo."** (Introdução, 2º parágrafo, p. 1)
- Trinca de substantivos sem fonte, serve para qualquer texto sobre suspensão.
- Falta: citação (Pacejka, 2006, ou Mastinu e Plöchl, 2014, já estão na lista) ou cortar.

**4. "Molas e amortecedores, porém, perdem desempenho de forma gradual e silenciosa..."** (Introdução, 2º parágrafo, p. 1) e **"A degradação de molas e amortecedores é gradual e silenciosa..."** (Resumo, 1ª frase)
- Par de adjetivos de efeito, sem dado. "Silenciosa" não é definido.
- Falta: [falta: fonte ou dado sobre a perda de desempenho com o uso].
- Reescrita: "Molas e amortecedores perdem desempenho com o uso, sem sintoma evidente ao condutor [falta: fonte]."

**5. "Um indicador quantitativo obtido durante o uso contribuiria para estratégias de manutenção preditiva..."** (Introdução, 2º parágrafo, p. 1)
- Promessa genérica. "Níveis críticos" não é definido.
- Falta: qual nível é crítico e a fonte. Ou cortar: o parágrafo seguinte, com Jardine et al. (2006), já justifica.

**6. "...telefones celulares embarcam acelerômetros com taxas de amostragem da ordem de 100 Hz ou mais."** (Introdução, 3º parágrafo, p. 1) e **"Como qualquer smartphone contém um acelerômetro..."** (Resumo, 2ª frase)
- Afirmação técnica sem fonte. No Resumo, generalização ("qualquer") e anglicismo; o texto usa "telefone celular".
- Falta: [falta: fonte para a taxa de amostragem de acelerômetros de telefones].
- Reescrita no Resumo: "Como telefones celulares têm acelerômetro, este trabalho estima..."

**7. "Os trabalhos de diagnóstico de suspensão, porém, usam em sua maioria os sensores do próprio veículo..."** (Introdução, 3º parágrafo, p. 1)
- Afirmação sobre a literatura ("em sua maioria") sem citação no ponto.
- Falta: citar aqui Zehelein et al. (2020) e Ott et al. (2025), os casos da Tabela 1.

**8. "Trata-se de hipótese de modelagem, e não de descrição geral:"** (Seção 3.4, pp. 4 e 5)
- Fórmula "não se trata de X, mas de Y".
- Reescrita: "A hipótese é de modelagem: vazamento de óleo e perda de gás reduzem sobretudo o amortecimento, ..."

**9. "...acima do que a dinâmica de interesse deste estudo é considerada desprezível."** (Seção 3.5, p. 6)
- "É considerada" sem dizer por quem nem por quê.
- Falta: [falta: critério ou fonte para o corte em 50 Hz].

**10. "A metodologia segue um fluxo único, da verificação do modelo às métricas de avaliação."** (Capítulo 4, abertura, p. 6)
- Frase que caberia em qualquer TCC e não informa nada.
- Cortar, ou trocar pela sequência real: verificação do simulador, geração das campanhas, extração dos atributos, cascata e métricas.

**11. "Na matriz, cada linha é a classe verdadeira e cada coluna a predita; a diagonal reúne os acertos..."** (Seção 5.2, p. 8)
- Ensina a ler matriz de confusão a leitor especializado. "Seriam as esperadas" é palpite sem dado.
- Cortar.

**12. "A limitação estava na representação, e não na capacidade do modelo."** (Seção 5.3, p. 9)
- Fórmula "X, e não Y" fechando o parágrafo com o que ele já disse. Ainda se apoia na Tabela 4, feita com o simulador antigo (item 15).
- Reescrita: "Com os mesmos sinais, a regressão de Ridge chega a F1 macro de 0,904 sobre coeficientes cepstrais e de 0,209 sobre descritores estatísticos (Tabela 4)."

**13. "...nesta campanha, o delineamento do treinamento pesou mais que a instrumentação."** (Seção 5.4, p. 9)
- Fecho que repete a frase anterior.
- Reescrita: "o pior modelo de velocidades contínuas (3,36 p.p.) erra cerca de metade do melhor de grade fixa (6,76 p.p.)."

**14. "...a primeira estima uma grandeza, a segunda reconhece rótulos."** (Seção 5.7, pp. 11 e 12)
- Aforismo que repete a frase anterior (432 valores contra seis). Cortar.

**15. "Contra a expectativa inicial, um modelo linear regularizado supera arquiteturas recorrentes..."** (Seção 6.1, p. 13)
- A "expectativa inicial" não foi declarada antes. Abertura retórica seguida de "O primeiro... O segundo... O terceiro...". "Sobre os mesmos dados" não vale para as redes recorrentes (item 15).
- Falta: [falta: qual era a expectativa e de onde vinha]. Ou cortar a oração.

**16. "Alcance do descritor: o que é medido e o que não é medido"** (título da Seção 6.2)
- Fórmula de título.
- Reescrita: "Sensibilidade à rigidez, ao amortecimento e à montagem do sensor".

**17. "A grade de um fator contínuo não é, portanto, escolha neutra: avaliar só nos pontos da grade mede o desempenho nas condições vistas, e não em condição arbitrária."** (Seção 6.3, p. 14)
- Duas fórmulas ("não é...", "X, e não Y") num fecho que repete a Seção 5.8.
- Reescrita: "Avaliado só nos pontos da grade, o modelo erra 3,24 p.p.; entre eles, 76,44 p.p. (Seção 5.8)."

**18. "portanto" em série**
- Onde: Introdução (3º parágrafo), 3.2, 5.2, 6.2, 6.3, 6.4 e Conclusão (3º parágrafo). Sete vezes, quase sempre em frase de fecho que repete o parágrafo.
- Fazer: cortar onde a frase só repete; nas outras, ligar as ideias direto.

**19. "...os erros de faixa concentram-se no extremo superior: 47 dos 144 registros com saúde real de 100 % caem na faixa de 90 %: nesse nível..."** (Seção 5.5, p. 10)
- Dois-pontos duas vezes na mesma frase. Os dois-pontos fazem o papel do travessão no texto todo ("O trabalho é numérico:", "O primeiro é a razão...:", "O segundo é a representação:", "O terceiro é o sobreajuste:").
- Reescrita: "Os erros de faixa concentram-se no extremo superior. Dos 144 registros com saúde real de 100 %, 47 caem na faixa de 90 %; nesse nível a estimativa média é de 96,8 %, e no de 50 %, de 49,0 %."

**20. Lista de limitações em marcadores** (Seção 6.6, pp. 14 e 15) e **"As principais limitações delimitam esse resultado..."** (Conclusão, 3º parágrafo)
- Marcadores de lista onde cabe parágrafo, e o mesmo conteúdo aparece duas vezes.
- Fazer: manter em um lugar só. Economiza cerca de dez linhas.

**21. "A arquitetura dispensa a instalação de sensores dedicados no chassi ou na suspensão..."** (Conclusão, 4º parágrafo, p. 15)
- Tom de propaganda, sem ensaio que sustente (item 17).
- Reescrita com dados do texto: "Em simulação, bastam um acelerômetro rigidamente acoplado ao assento e a velocidade. Com ruído no nível de acelerômetros MEMS, o erro sobe de 1,64 para 8,7 e 14,6 p.p. (Seção 5.8), e um suporte com ressonância a 4 ou 6 Hz desloca a estimativa em +45 a +75 p.p. (Seção 6.2)."

**22. Mesmo conceito com nomes diferentes** (sinal de texto montado aos pedaços)
- "condutor" (Resumo e 3.1) e "ocupante" (resto do texto).
- "smartphone" (Resumo) e "telefone celular" ou "telefone" (texto).
- "valor eficaz" (texto) e "RMS" (Figura 3c).
- "modos de carroceria" (texto e legenda da Figura 3) e "modo do corpo" (Figuras 2 e 3), que se lê como modo do corpo humano.
- "variante genérica" (Tabela 6) e "variante destinada a hardware desconhecido" (5.8 e Apêndice A).
- "cadeia completa" para a cascata com 26 atributos (5.6, Tabela 8) e para o processamento a partir do sinal bruto (6.4, Conclusão).
- "machine learning" (título) e "aprendizado de máquina" (texto); "detecção" (título) e "estimativa do grau" (objetivo).
- Fazer: um nome por conceito, no texto e nas figuras.

**23. Referências com dados que não batem** (conferir manualmente; nenhuma foi tratada como inventada)
- Băicoianu et al. (2022): o `.bib` tem três autores; as fontes encontradas listam quatro (com C. Husar). O `.bib` põe o evento em "Białystok, Polônia"; o dblp lista o INISTA 2022 em Biarritz, França. Conferir na página do IEEE Xplore (documento 9894160). A descrição no texto (rede neural que prevê curso, velocidade e aceleração a partir de um modelo de suspensão simulado) bate com o resumo encontrado.
- Guba et al. (2006): falta o volume (as fontes indicam SAE Transactions v. 115, n. 6, p. 400 a 408, artigo 2006-01-0563). A lista de autores varia entre as fontes; o `.bib` tem seis. Conferir.
- Ott et al. (2024): o trabalho existe (AVEC 2024, Springer). Conferir páginas e o nome dos anais.
- Ott et al. (2025): título, autores e evento conferem (IEEE IV 2025, documento 11097637, mesmo número do DOI do `.bib`). Conferir páginas.
- Fedatto (2019): não localizado on-line. Conferir tipo (dissertação de mestrado ou TCC), título e nome completo do autor.
- Folz (2021) e Menegazzo (2021): títulos conferem com o LUME; o tipo de documento está errado (item 24).
- Sheth e Ebrahimi Kahou (2023): sobrenome (item 46).

**O que procurei e não achei:** ponto como separador decimal no texto em português, negrito no meio de frase, asterisco, cerquilha, emoji, travessão no texto, 1ª pessoa, adjetivos de propaganda (robusto, inovador, abrangente, promissor, crucial, significativo), "estudos mostram que" e conclusão sem número.

---

## 4. Checklist do modelo

| Item | Situação | Observação |
|---|---|---|
| **Pré-texto** | | |
| Ordem: capa, ficha, aprovação, opcionais, resumo, abstract, nomenclatura, sumário | OK | |
| Capa: UFRGS, Escola de Engenharia e curso, "TRABALHO DE CONCLUSÃO DE CURSO" | OK | |
| Capa: título | NÃO | duplicado com o título curto (item 2) |
| Capa: "por", autor e texto da monografia | OK | texto igual ao do modelo |
| Capa: "Porto Alegre, mês de ano" | NÃO | "4 de outubro de 2026" (item 4) |
| Folha de rosto | NÃO DEU PARA CONFERIR | conferir com o orientador; o trabalho não tem folha de rosto separada, como as páginas do modelo |
| Página DADOS INTERNACIONAIS DE CATALOGAÇÃO | NÃO | existe, com instrução e ficha-exemplo do modelo (item 5) |
| Aprovação: autor, título, texto padrão, coordenador | OK | |
| Aprovação: uma área de concentração | OK | Mecânica dos Sólidos |
| Aprovação: orientador e três membros com "Prof." ou "Profa." | NÃO | "[preencher]" em amarelo (item 1) |
| Aprovação: "Porto Alegre, mês de ano" | NÃO | item 4 |
| Sem sobras do modelo | NÃO | "Prof. ou Profa.", "[preencher]", "Orientador(a)", instrução e ficha-exemplo |
| Dados curriculares, dedicatória, apoio financeiro, epígrafe | OK | ausentes; opcionais |
| Agradecimentos | NÃO | ausentes; opcionais, mas bastante desejáveis (item 31) |
| Referência antes do Resumo, título em negrito | NÃO | item 6 |
| Referência antes do Abstract, título em negrito | NÃO | item 6 |
| Resumo: objetivo | OK | |
| Resumo: metodologia | OK | |
| Resumo: resultados quantitativos | OK | com números que não batem com o texto (item 14) |
| Resumo: conclusão qualitativa | NÃO | item 13 |
| Resumo: impessoal, sem equações, sem citações | OK | |
| Resumo: até 200 palavras | OK | **193 palavras** (191 sem contar "%" isolado e com "14 400" como uma). Abstract: 188 |
| Resumo no presente | OK | |
| Palavras-chave, até 5 | OK | 5 |
| Keywords, até 5 | OK | 5 |
| Abstract fiel ao Resumo | OK | quatro diferenças pequenas (item 44) |
| Nomenclatura: seção única | OK | Símbolos, Símbolos gregos, Abreviaturas e acrônimos |
| Nomenclatura: contorno invisível | OK | |
| Nomenclatura: unidades entre colchetes | OK | |
| Símbolos das equações na nomenclatura ou no texto | OK | os das Eq. (1) a (6) estão; os das Figuras 1 e 4 não (item 21) |
| Nenhum símbolo com dois significados | NÃO | "c" e "q" (item 29) |
| Sumário presente | OK | |
| Sumário bate com os títulos | NÃO | falta REFERÊNCIAS; "INTRODUÇÃO2222"; título "Sumário" fora do padrão (itens 3 e 25) |
| Sumário bate com as páginas | OK | todas conferem |
| **Texto** | | |
| Introdução, desenvolvimento e conclusão | OK | |
| Motivação: o que levou o autor ao tema | NÃO | item 11 |
| Justificativa | OK | |
| Revisão dentro da Introdução | NÃO | capítulo separado (item 9) |
| Revisão: o que, como e o que concluiu | NÃO | item 10 |
| Revisão: visão crítica ligada ao TCC | OK | Tabela 1 e último parágrafo do Capítulo 2 |
| Questão de pesquisa com "?" antes do objetivo | OK | |
| Objetivo depois da revisão | NÃO | item 9 |
| Fundamentação: problema, modelagem, equacionamento e método, em ordem | OK | |
| Fundamentação não didática | OK | o trecho didático está em 5.2 (seção 3, trecho 11) |
| Fundamentação separada da revisão | NÃO | item 26 |
| Equacionamento e metodologia fora dos resultados | NÃO | item 12 |
| Caso de estudo: hipóteses e simplificações | OK | espalhadas em 3.1, 3.2, 3.4 e 6.6 |
| Caso de estudo (problema físico): procedimento | OK | Capítulo 4, incompleto para os ensaios do item 12 |
| Caso de estudo (problema físico): programas usados | OK | Python, scikit-learn, PyTorch, NumPy, pandas e SciPy; sem versões (item 36) |
| Caso de estudo (problema físico): sequência de cálculo | OK | 4.4 e Figura 4; sem hiperparâmetros (item 36) |
| Análise de incertezas | OK | não se aplica: trabalho não experimental |
| Até 4 níveis de subdivisão | OK | no máximo 2 níveis |
| Equações: termo em evidência à esquerda | OK | |
| Equações: alinhadas à esquerda, número à direita na mesma linha | OK | |
| Equações: numeração simples e contínua | OK | (1) a (6) |
| Equações: termos com unidade logo depois | NÃO | todas (item 8) |
| Unidades do SI | NÃO | km/h e µg/√Hz (item 28) |
| Símbolos em itálico | OK | |
| Texto impessoal | OK | nenhuma 1ª pessoa |
| Figuras: citadas antes de aparecer | NÃO | Figura 7 (item 19) |
| Figuras: perto da citação | OK | menos a Figura 7 |
| Figuras: "Figura N" com maiúscula | OK | |
| Figuras: centralizadas | OK | |
| Figuras: legenda embaixo | NÃO | todas acima (item 7) |
| Figuras: legenda com o significado dos símbolos | NÃO | Figuras 1, 4, 6 e 7 (item 21) |
| Figuras: legenda sem "gráfico" | OK | |
| Figuras: descritas e discutidas | NÃO | Figura 2 (item 20) |
| Hífen depois de "Figura N" e "Tabela N" | NÃO DEU PARA CONFERIR | conferir com o orientador; o texto usa "–" |
| Tabelas: numeração, citação antes, legenda acima | OK | |
| Tabelas: descritas e discutidas | OK | a Tabela 3 é trivial (item 32) |
| Resultados: preferência por gráfico | NÃO | recomendação (item 32) |
| Resultados: apresenta e depois comenta | OK | |
| Resultados: do óbvio ao sofisticado | NÃO | recomendação (item 33) |
| Conclusão: retoma os objetivos | NÃO | objetivos 1 e 3 (item 16) |
| Conclusão: do simples ao importante | NÃO | item 18 |
| Conclusão com base nos resultados | NÃO | item 17 |
| Conclusão: sugestões de trabalhos futuros | OK | |
| **Citações e referências** | | |
| Toda citação com referência completa | OK | 31 chaves citadas, 31 na lista |
| Nenhuma referência sem citação | OK | |
| Autor na frase: Sobrenome (ano) | OK | |
| Três autores ou mais com et al | NÃO | item 22 |
| Entre parênteses, sobrenomes em maiúsculas | OK | |
| Lista em ordem alfabética | OK | |
| SOBRENOME, iniciais | OK | |
| Periódico ou livro em negrito | NÃO | itálico (item 23) |
| Volume, número, páginas e ano | NÃO | item 24 |
| Site com link e data de acesso | OK | não há referência de site |
| **Pós-texto** | | |
| Apêndice só com material do autor | OK | |
| Apêndices com nome | OK | |
| Apêndices citados no texto | NÃO | Apêndice B (item 27) |
| Apêndices com letras; Tabela C.1 | OK | |
| Anexos | OK | não há |
| Ordem entre apêndice e anexo | NÃO DEU PARA CONFERIR | sem anexos; conferir com o orientador se algum entrar |
| **Limites** | | |
| Texto até 15 páginas | OK | **15 páginas** (1 a 15), sem folga. As correções dos itens 8, 10, 11, 12, 13, 16 e 20 acrescentam texto. Cortes já apontados: Tabela 3 (item 32), sobreposição de 2.3 e 3.6 (item 26), limitações repetidas e abertura genérica (seção 3, trechos 1 e 20), explicação da matriz (trecho 11) |
| Pós-texto até 5 páginas | OK | **4 páginas** (16 a 19): referências de 16 a 18, apêndices de 18 a 19 |
| **Formatação** | | |
| Times New Roman 12 | OK | no texto corrido (pdffonts e altura dos caracteres). Exceções: título "Sumário" com cerca de 17 pt (item 25), tabelas em 10 pt (item 30), números das fórmulas em Latin Modern (item 47) |
| Espaçamento 1,0 | OK | |
| Recuo de 1 cm na primeira linha | OK | |
| Texto justificado | OK | hifenização ativa (opcional) |
| Folha A4 | OK | 595 × 842 pt |
| Margens: superior e esquerda 3 cm, inferior e direita 2 cm | OK | medidas no PDF: texto de 85 pt (3,0 cm) a 538,6 pt (2,0 cm da borda direita); pontuação avança até 2 pt na margem pela protrusão do microtype |
| Linha em branco depois do título de capítulo | OK | medido: uma linha |
| Linha em branco antes e depois de equação, figura e tabela | OK | medido |
| Numeração: capa sem número | OK | |
| Numeração: pré-texto em romanos minúsculos | OK | no rodapé, como no .docx do modelo |
| Numeração: texto em arábicos desde 1 na Introdução, canto superior direito | OK | |
| Maiúsculas e ponto na numeração dos subtítulos | NÃO DEU PARA CONFERIR | conferir com o orientador. No texto: "2.1. MONITORAMENTO..."; no sumário: "2.1 Monitoramento..." |

---

## 5. O que ficou sem conferir e o que precisaria receber

- **Ficha catalográfica oficial:** não foi gerada. Preciso do arquivo do SBUFRGS para conferir dados e posição.
- **Folha de aprovação:** nomes do orientador e da banca e o mês da defesa.
- **Folha de rosto e tamanho de fonte das legendas:** o modelo é ambíguo nos dois. Conferir com o orientador.
- **Referências não confirmadas:** Fedatto (2019) não foi localizado on-line (preciso da ficha do LUME ou do PDF). De Băicoianu et al. (2022), Guba et al. (2006), Ott et al. (2024) e Ott et al. (2025) faltam páginas e dados de evento (preciso dos PDFs ou das páginas das editoras). As demais entradas conferem com o que conheço desses trabalhos, sem conferência na fonte.
- **Números do texto:** conferi só a consistência interna. Conferem: soma das campanhas (1 584 + 144 + 4 320 + 7 920 + 432 = 14 400) e as 120 h de sinal; partição de 2 592, 864 e 864; contagens da Tabela 5 sobre 864 registros; Figura 5 com 713 acertos (82,52 %, igual à Tabela 7) e nenhum erro a mais de uma faixa; 15,00/3,19 = 4,7 vezes; 3,19 − 2,26 = 0,93 p.p.; 76,44/3,24 = 23,6 vezes ("mais de vinte"); 4,2 pontos por período e alongamento de 16 % a 237 Hz com passo de 1 ms; ganho de 3 % = 0,26 dB, ou cerca de 16 p.p./dB; 29 % de queda de frequência para um oscilador isolado. Não refiz nada a partir de `03-QA/metricas`.
- **Parâmetros do modelo** (`k_1,nom`, `c_1,nom`, `k_t`, `m_1`): sem eles não confiro os 9,26 e 8,52 Hz da Eq. (5). Preciso da tabela de parâmetros.
- **Hiperparâmetros:** só α = 0,01 aparece (Figura 4). Preciso da configuração de cada modelo.
- **Fonte em impressão:** conferi fonte, margens e espaçamentos no PDF; não conferi a impressão em papel nem a leitura das figuras em preto e branco.

**Fontes consultadas para as referências (04/10/2026):**
- IEEE Xplore, Băicoianu et al. (2022): https://ieeexplore.ieee.org/document/9894160/
- dblp, INISTA 2022: https://dblp.org/db/conf/inista/inista2022.html
- Universidade Transilvania de Brașov, lista de publicações de A. Băicoianu: https://www.unitbv.ro/documente/cercetare/doctorat-postdoctorat/abilitare/teze-de-abilitare/baicoianu-alexandra/3-Baicoianu_Alexandra-Fisa_standarde_minimale.pdf
- IEEE Xplore, Ott et al. (2025): https://ieeexplore.ieee.org/document/11097637/
- ResearchGate, Ott et al. (2024): https://www.researchgate.net/publication/384626610_Simulating_Effects_of_Suspension_Damper_Degradation_on_Common_Sensor_Signals_for_Diagnosis_Models_in_the_Context_of_Condition-Based_Maintenance
- ResearchGate, Guba et al. (2006): https://www.researchgate.net/publication/300815075_The_Impact_of_Worn_Shocks_on_Vehicle_Handling_and_Stability
- LUME, Folz (2021): https://www.lume.ufrgs.br/handle/10183/234141
- LUME, Menegazzo (2021): https://lume.ufrgs.br/handle/10183/222597
