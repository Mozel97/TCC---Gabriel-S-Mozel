# Revisão pré-orientador: Discussões (cap. 6) e Conclusão (cap. 7)

Primeira parte da revisão pedida em `2026-11-10_prompt_revisao_pre_orientador.md`. Cobre só
os capítulos 6 e 7, conferidos contra as fontes. Resumo, Abstract e capítulos 1 a 5 ficam
para a próxima rodada.

## Resumo

- **Estado geral:** os dois capítulos estão corretos no conteúdo. Todos os números batem com
  a fonte, menos um (5 %). Os problemas são de forma: uma norma errada, um item que se
  contradiz, frases emendadas por vírgula e erros de digitação.
- **Problemas:** 4 bloqueadores, 11 importantes e 13 menores.
- **Páginas do corpo:** 16 na versão limpa de hoje (sobram 7 linhas na 16ª). Com as correções
  abaixo, 15, sem nenhuma linha de folga.
- **Nada do TCC foi alterado.** As correções estão num patch testado e num PDF de prévia.
- **Duas decisões ficam com você** (itens I10 e I11): o termo "saúde" ou "integridade", e os
  resultados que só aparecem na Discussão.

## Arquivos desta revisão

| Arquivo | O que é |
|---|---|
| `2026-11-10_revisao_discussao_conclusao_marcada.pdf` | As 4 páginas dos capítulos 6 e 7 com as correções: riscado é o que sai, grifo verde é o que entra |
| `2026-11-10_patch_revisao_discussao_conclusao.diff` | As mesmas correções, prontas para aplicar. Cria a macro `\verde{}` no `main.tex` e marca tudo com `\apagado{}` e `\verde{}` |

Para aplicar, a partir da raiz do repositório:

```bash
git apply 03-QA/estudo/2026-11-10_patch_revisao_discussao_conclusao.diff
```

O patch foi testado sobre os arquivos de hoje (`git apply --check`). Compila com
`\revisaotrue` e com `\revisaofalse`, sem "Overfull". Se você editar o 06 ou o 07 antes de
aplicar, ele pode não encaixar mais.

Os números de linha abaixo são dos arquivos atuais, antes do patch.

---

## Bloqueadores

### B1. Norma errada: ISO 8606

- **Local:** `06-discussoes.tex:165` (6.6, 5º item) e `07-conclusao.tex:75` (3º parágrafo).
- **Problema:** a norma é a ISO 8608.
- **Evidência:** `03-fundamentacao.tex:43` e `:46`, Resumo e palavras-chave usam 8608.
- **Correção:**

```latex
\item A via segue a PSD da norma ISO \apagado{8606} \verde{8608}, e a agregação ...
```
```latex
via \apagado{seguindo a norma ISO 8606} \verde{da ISO 8608}. A degradação modelada ...
```

### B2. Item das Limitações contradiz outro item

- **Local:** `06-discussoes.tex:170-171` (6.6, 6º item).
- **Problema:** diz que a rugosidade intermediária "não foi avaliada". O 8º item, linhas
  175-179, mostra essa avaliação.
- **Evidência:** `sabatina_via_intermediaria_resumo.csv`, modelo `final`: erro de 18,865 a
  51,808 p.p., o "19 a 52" do 8º item. O 8º item já traz a faixa de 50 a 100 % e de 20 a
  120 km/h, então o 6º não acrescenta nada.
- **Correção:** retirar o 6º item.

```latex
\ifrevisao % item contradito e coberto pelo último item da lista
\item \apagado{O treinamento cobre de 50~\% a 100~\% de integridade e 20 a 120~km/h, e a rugosidade
intermediária entre classes da pista não foi avaliada.}
\fi
```

### B3. Número errado: "até 5 %" do tempo sem contato

- **Local:** `06-discussoes.tex:162` (6.6, 4º item).
- **Problema:** o máximo passa de 5 %.
- **Evidência:** `sabatina_dlc.csv`, via D, 120 km/h, saúde de 50 %: `p_tracao_pct` = 5,2604.
  O 0,060 % das classes A a C está certo (0,0597).
- **Correção:**

```latex
força de contato \apagado{calculada} fica negativa em até \apagado{5} \verde{5,260}~\% do tempo, ...
```

### B4. Conclusão chama o telefone de acelerômetro de referência

- **Local:** `07-conclusao.tex:89` (4º parágrafo).
- **Problema:** "acelerômetro de referência (Como de um telefone celular)" inverte o sentido.
  O telefone é o sensor a validar, e o de referência é o outro.
- **Evidência:** versão do último commit: "com acelerômetro de referência e telefone celular
  em paralelo".
- **Correção:**

```latex
com acelerômetro de referência \apagado{(Como de um telefone celular)} \verde{e telefone celular} em paralelo,
```

---

## Importantes

### I1. F1 de 0,832 não aparece em lugar nenhum

- **Local:** `06-discussoes.tex:41-42` (6.1, 2º parágrafo).
- **Problema:** o leitor procura 0,832 na Tabela 4 e acha 0,827.
- **Evidência:** `comparacao_so_assento_10pp_mfcc_vcont.csv`: 0,832 é o F1 de treino do
  *Ridge*, e 0,827 o de teste. A PINN no treino (0,765) fica abaixo dos dois, então a frase
  vale com o número da tabela e fica mais forte.
- **Correção:**

```latex
nem no treino, o F1 de \apagado{0,832 do} \verde{teste do}
\textit{Ridge}\apagado{: com poucos dados,}\verde{, de 0,827, sinal de que, com estes dados,} a rede não chega ...
```

### I2. Causa afirmada sem teste

- **Local:** `06-discussoes.tex:42-43` (mesma frase do I1).
- **Problema:** "com poucos dados, a rede não chega a encontrar a relação" é dito como fato.
  Não há curva de erro por tamanho de treino.
- **Correção:** a do I1, que troca a afirmação por "sinal de que, com estes dados,".

### I3. Última frase da 6.1 confusa

- **Local:** `06-discussoes.tex:53-55`.
- **Problema:** "faixas continuas" se contradiz, e a frase é longa.
- **Correção:**

```latex
\apagado{A decisão da saída ser em faixas continuas, não blocos discretos, é importante pois
auxilia na predição de valores não vistos anteriormente, como mostrado na}
\verde{A saída contínua, em vez de faixas discretas, também estima níveis ausentes do
treinamento} (Seção~\ref{sec:foradagrade}).
```

### I4. Duas seções chamadas "Limitações"

- **Local:** `06-discussoes.tex:58` (6.2) e `:149` (6.6).
- **Problema:** 6.2 "Limitações e alcance dos preditores" e 6.6 "Limitações" se confundem.
- **Correção:**

```latex
\subsection[Alcance dos preditores]{\protect\apagado{Limitações e alcance} \protect\verde{Alcance} dos preditores}
```

### I5. Frases emendadas por vírgula e "Assim" sem relação de causa

- **Local:** `06-discussoes.tex:65-66` e `:72-74` (6.2), `:154-164` (6.6, itens 2 a 4),
  `07-conclusao.tex:64` (2º parágrafo).
- **Problema:** onde havia ";" ficou vírgula, e duas frases viraram uma. Em `:73`, "Assim"
  liga duas frases que não são causa e efeito.
- **Correção:** ponto no lugar da vírgula. Exemplos:

```latex
integridade\apagado{, com}\verde{. Com} só o amortecimento a 50~\%, \verde{estima} 97,230~\% \apagado{, sem identificar} \verde{e não identifica} a degradação.
```
```latex
Seção~\ref{sec:degradacao}\apagado{. Assim}\verde{, e} um modelo treinado com degradação isolada ...
```
```latex
errou a classe de via\apagado{, sem}\verde{. Sem} elas, foi de 2,703~p.p.
```

### I6. Deslocamentos do pneu, da carga e dos ocupantes sem ordem declarada

- **Local:** `06-discussoes.tex:78-80` (6.2, 2º parágrafo).
- **Problema:** quatro causas e quatro valores sem "nessa ordem". "Carga de 150 kg" é carga a
  mais, não a carga total.
- **Evidência:** `sabatina_confundidores.csv`, modelo `final`, deslocamento em relação ao caso
  `base`: pneu −15,3, `carga_+150kg` −9,2, ocupante de 60 kg +5,9, de 110 kg −2,2. Os valores
  do texto estão certos.
- **Correção:**

```latex
menor, carga \verde{adicional} de 150~kg ... $-2$ p.p., \verde{nessa ordem,} sem alterar ...
```

### I7. "+45 a +75 p.p." são médias, e a frase tem dois erros de concordância

- **Local:** `06-discussoes.tex:81-83` (6.2, 2º parágrafo).
- **Problema:** lido como faixa, o intervalo está errado. Além disso: "dentro da
  frequências" e "pode deslocar ... e comprometendo".
- **Evidência:** `sabatina_confundidores.csv`: média de +44,8 a 6 Hz e de +74,5 a 4 Hz.
  Registro a registro, vai de +23,5 a +118,0. O Estágio 1 erra a via em todos os registros a
  4 Hz e em 4 de 18 a 6 Hz.
- **Correção:**

```latex
dentro da \verde{faixa de} frequências de interesse do veículo, \apagado{pode deslocar} \verde{deslocou} a estimativa em $+45$ a $+75$
p.p.\verde{, em média,} e \apagado{comprometendo} \verde{comprometeu} a identificação da via.
```

### I8. Conclusão remete o ruído à seção errada

- **Local:** `07-conclusao.tex:87-88` (4º parágrafo).
- **Problema:** "sensibilidade ao nível, ao ruído e à montagem (Seção 6.2)". O ruído está na
  5.5, e a 6.2 só trata de nível e montagem.
- **Correção:**

```latex
montagem do sensor (\apagado{Seção} \verde{Seções~\ref{sec:robustez} e}~\ref{sec:alcance}).
```

### I9. Último parágrafo da Conclusão difícil de ler

- **Local:** `07-conclusao.tex:85-94`.
- **Problema:** "ou seja" não é equivalência, "situações reais em campo" é redundante, e a
  lista de cinco desdobramentos tem vírgulas dentro e entre os itens.
- **Correção:** dois-pontos, e numerar os itens, já que o ";" está vetado.

```latex
no âmbito simulado\apagado{, ou seja,}\verde{:} a transposição para \apagado{situações reais em} campo depende ...
propõem-se\verde{: (i)} a validação experimental, ... \verde{(ii)} o treinamento ... \verde{(iii)} a degradação ...
\verde{(iv)} o uso do giroscópio ... e \verde{(v)} a extensão a \apagado{múltiplos lados de} \verde{mais de um lado da} suspensão.
```

### I10. "Saúde" e "integridade" misturados (decisão sua, fora do patch)

- **Local:** cap. 6: `:31, 66, 76, 155, 163, 168, 170` ("integridade") e
  `:38, 103, 123, 176` ("saúde"). Cap. 7: `:56` ("integridade") e `:60, 62, 66` ("saúde").
- **Problema:** os capítulos 3 a 5, as figuras e as tabelas só usam "saúde" (24 vezes). Os
  capítulos 6 e 7 alternam os dois, às vezes no mesmo parágrafo.
- **Correção:** escolher um. "Saúde" custa 8 trocas, todas nos capítulos 6 e 7.
  "Integridade" custa 31 trocas no texto, mais os eixos das figuras. Não entrou no patch
  porque as trocas para "integridade" são suas e de hoje.

### I11. Resultados que só aparecem na Discussão (decisão sua, fora do patch)

- **Local:** 6.2 inteira, 6.4 inteira e os itens 4, 5 e 8 da 6.6.
- **Problema:** a sua regra 3 diz que Discussão e Conclusão só afirmam o que os Resultados
  mostram. Estes números nascem no capítulo 6: 56,106 e 97,230 %, os deslocamentos de ganho,
  pneu, carga, ocupante e montagem, 6,530 e 2,703 p.p., o buraco, o contato do pneu e a via
  intermediária. A Conclusão cita três deles.
- **Evidência:** nenhum aparece em `05-resultados.tex` nem em `04-metodologia.tex`.
- **Correção:** não há espaço para mover (ver "Páginas"). O que cabe é avisar o orientador
  de que as verificações de alcance ficam na Discussão por escolha. O novo título da 6.2
  (I4) já ajuda.
- **A verificar:** a 6.4 fala em "48 simulações inéditas" sem dizer de onde vêm. O
  `validacao2_reexecucao_metricas.json` registra "campanha B, fase fixa, semente 700", com
  velocidades de 20 a 120 km/h em passos de 20. A Metodologia dá 144 simulações à campanha B,
  para "validação da correção do simulador". Não confirmei se as 48 são parte das 144.

---

## Menores

| # | Local | Problema | Correção |
|---|---|---|---|
| M1 | `06:29` | "uma regressão linear(Ridge)": falta espaço e itálico | `\verde{a regressão de \textit{Ridge}, linear,}` |
| M2 | `06:45-46` | "essa diferença mede o desempenho": a diferença mede a perda | `mede \verde{a perda ao passar para} perfis inéditos` |
| M3 | `06:48` | "o erro" não diz qual, e "ponto percentual" por extenso | `o erro \verde{absoluto médio} em 0,001 \verde{p.p.}` |
| M4 | `06:105` | "170 a 205 p.p.": o menor valor é 168,607 (`varredura_velocidade.csv`, 35 km/h) | `\apagado{170} \verde{169}` |
| M5 | `06:126`, `:169` | "p.p.." com dois pontos, e espaço antes do `~` em `:126` | `\verde{p.p.}` |
| M6 | `06:155` | "não pode ser identificada": o teste mostra que não é. A Conclusão diz "não é" | `não \verde{é} identificada` |
| M7 | `06:155` | "conjunto(amortecedor": falta espaço | `\verde{conjunto (amortecedor}` |
| M8 | `06:159` | "degrada o nível de acerto": o que a 5.5 mostra é o erro subir | `\verde{eleva o erro}` |
| M9 | `06:168`, `:171` | "classe da pista": o resto do texto usa "classe de via" | `\verde{de via}` |
| M10 | `06:173` | "entretanto, sabe-se que a curvas excitam" | `retilínea\verde{. As curvas, que} excitam ..., não foram simuladas.` |
| M11 | `07:59` | "99,907 %": os Resultados dão 99,9 % (`05:39` e `:144`) | `\apagado{99,907} \verde{99,9}` |
| M12 | `07:62`, `:85` | falta vírgula depois de "treinamento", e sobra uma antes de "e a velocidade" | no patch |
| M13 | `07:80` | "pontos percentuais" por extenso, o resto do capítulo usa "p.p." | `\verde{p.p.}` |

---

## Páginas

- **Hoje:** corpo com 16 páginas na versão limpa (PDF, páginas 9 a 24). A 16ª tem 7 linhas.
  O pós-texto tem 3 páginas.
- **Com o patch:** corpo com 15 páginas e pós-texto com 3. A 15ª fica cheia, sem folga.
- **O que rendeu as 7 linhas**, sem perder resultado:
  - o item repetido das Limitações (B2), 2 linhas;
  - 6.4: "no teste", "A causa é identificada" e "sobretudo no extremo inferior", 1 linha;
  - 6.5: saem "justamente" e "Além disso", e "os métodos existentes" vira "esses métodos",
    1 linha;
  - 6.6, itens 3 e 4: "eleva o erro" e "em até 0,060 %", 2 linhas;
  - Conclusão: sai "As principais limitações delimitam esse resultado.", e o último
    parágrafo encurta, 2 linhas.
- **Cuidado:** cortar na 6.1 ou na 6.2 não ajuda. A 6.3 abre a página 14 de qualquer jeito,
  porque o título não cabe no fim da 13. Só rendem os cortes da 6.3 em diante.
- **Cuidado:** qualquer linha nova da 6.3 em diante devolve a 16ª página.

---

## Conferido e correto

Números, cada um contra a fonte em `03-QA/metricas/`:

- 108 registros por classe de via e nível (2.592 / 24), recontado nos dados da campanha.
- F1 do *Random Forest* (1,0 e 0,605), da PINN (0,765 e 0,597) e diferença do *Ridge*
  (0,005). Erros de 4,977 e 1,748 p.p. Fonte: `comparacao_so_assento_10pp_mfcc_vcont.csv`.
- α = 0,01 é o menor da grade (`1_treinar.py:101`). Com α menor o erro vai de 3,1856 para
  3,1854. Refiz a conta em memória, sem gravar nada. A frase "a vantagem vem da forma linear,
  e não da penalização" se sustenta: com α = 1 o erro sobe para 3,567.
- 56,106, 97,230, 76,985 e 95,444 %. Valor eficaz +16 % e −14 %. "12 a 18 registros".
- Ganho de 3 %: 4,0 p.p., 15,6 p.p. por decibel.
- "Mais de vinte vezes" (76,444 / 3,237 = 23,6). Entre 25 e 35 km/h o Estágio 1 erra todos os
  registros na grade, e acerta todos com velocidades contínuas.
- 6,530 p.p. em 48 simulações. As duas condições a 20 km/h erram 95,9 e 93,2 p.p. Sem elas,
  2,703. O modelo é o final, de velocidades contínuas: grade e contínuo não se misturam.
- Buraco: 0,8 a 6,2 p.p. em 16 registros. Em 2 de 18, via B e 100 %, erros de 89,0 e 100,9.
- Via intermediária: 19 a 52 p.p. Ocupante de 91,308 kg. Contato nas classes A a C: 0,060 %.
- Conclusão: 864 simulações, 3,186 p.p., R² de 0,949, 3,002 p.p., correlação de 0,15, "até
  52".

Outros pontos:

- Todas as remissões dos capítulos 6 e 7 resolvem: Tabelas 1 e 4, Figuras 3 e 7, Equação
  (3), Seções 3.2, 3.4, 5.4, 5.5 e 6.2.
- `ott2025` e `zehelein2020` estão na bibliografia.
- A Conclusão responde à pergunta da Introdução, com as duas ressalvas certas: degradação
  conjunta e rugosidade das classes do treino.
- Não há sobra da configuração de referência nos capítulos 6 e 7.
- Não há ";" no texto novo.

## Fora desta rodada

Vistos de passagem, ficam para a revisão dos capítulos 1 a 5:

- `03-fundamentacao.tex:59`: `\ref{ap:iso8608}` segue indefinido (única referência quebrada
  no log).
- `05-resultados.tex:95` ("O melhor modelos o que se destaca"), `:63` ("acuracia"), `:72`
  ("teste(Tabela"), `:253` ("continua") e um comentário solto em inglês em `:137`.
- O capítulo 5 escreve "pontos percentuais" 9 vezes, e o 6 usa "p.p.".
