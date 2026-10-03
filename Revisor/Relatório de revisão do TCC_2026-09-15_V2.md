# Relatório de revisão do TCC — 15/09/2026, V2

| | |
|---|---|
| **Trabalho** | *Detecção de Degradação de Suspensão Veicular por Vibração com um Único Acelerômetro* — Gabriel S. Mozel |
| **Versão revisada** | `LATEX_TCC/TCC_artefato_revisado.html` e `TCC_Gabriel_Mozel.pdf` (86 páginas), últimas versões publicadas em 15/09/2026, após a correção da correspondência MATLAB–Python |
| **Relatórios anteriores** | `Relatório de revisão do TCC_Manus_AI.md` (sobre o PDF de 14/09) e `Relatório de revisão do TCC_2026-09-15.md` (V1, manhã de 15/09) |
| **Critério** | Banca definida em `Revisor/prompt.txt`: exige número e física, separa o demonstrado do afirmado, e concede o ponto quando a resposta é quantitativa |

---

> ## Escopo congelado
>
> **O trabalho não terá nenhum aumento de escopo.** Daqui até a entrega, só entram
> três tipos de mudança:
>
> 1. **revisão de texto** — redação, coerência, afirmações restringidas ao que foi
>    demonstrado;
> 2. **limitações** — o que não foi estudado passa a estar declarado, com clareza;
> 3. **correção de bugs existentes** — erros no texto ou no código que já estão no
>    trabalho.
>
> Nenhum experimento, campanha, modelo ou validação nova. Por isso, este relatório
> converte cada crítica que exigiria experimento em **limitação a declarar** ou em
> **trabalho futuro**. Os números medidos na sabatina simulada de 15/09 ficam no
> diário, para uso na arguição oral; não entram no texto como resultados.
>
> O teste **V3** (execução comparada MATLAB × Python) está **fora do escopo** e
> assim declarado no texto (3.1, 6.4 e 6.5).

---

## Parecer em um parágrafo

Entre o V1 e o V2 foram fechadas mais duas prioridades do relatório anterior: os
campos que sumiam na extração do PDF e a correspondência MATLAB–Python afirmada
além da evidência. A segunda correção fez mais do que trocar palavras. Revelou que
a B.5 estava desatualizada (dizia que a correção do `Kv` não havia sido feita,
quando foi feita em 10/09) e que a correção do m13, citada em duas seções como
"descrita no Apêndice B", não estava descrita em lugar nenhum. Agora está. Das oito
prioridades do relatório anterior, **quatro estão corrigidas**. As que restam são
todas de texto: nenhuma exige experimento. O trabalho sai da categoria "números
incoerentes" e fica numa só pendência de fundo: **o Resumo e a conclusão ainda
afirmam mais do que a simulação demonstra**. Isso se resolve com redação, dentro do
escopo congelado.

**Veredito: revisão de texto.** Nenhum experimento adicional é exigido, desde que
as afirmações sejam restringidas ao demonstrado e as limitações da §3 sejam
declaradas.

---

## 1. Situação de todos os apontamentos

Legenda: **Corrigido** · **Parcial** · **Pendente — texto** (em escopo) ·
**Pendente — bug** (em escopo) · **Fora do escopo** (vira limitação declarada).

### 1.1 Prioridades do relatório anterior (Manus)

| # | Apontamento | V1 (manhã) | **V2 (agora)** | Evidência | O que falta, dentro do escopo |
|---|---|---|---|---|---|
| 1 | Resumo e Abstract com métricas diferentes | Corrigido | **Corrigido** | Os dois: 3,19 p.p. (3,29 ± 0,11 em validação cruzada), 100,00 % (99,91 ± 0,15 %); uma só execução (`so_assento_mfcc_vcont`, 10/09 13:05) em Resumo, Abstract, Tabelas 13, 20, 24 e 25, Figura 16 e 6.1 | — (ver item 5) |
| 2 | Validação externa do sensor único não reproduzível | Corrigido | **Corrigido** | Reexecutada sobre as mesmas 48 condições: final 6,53 p.p., referência 4,75, genérico 3,42. O 3,44 aparece só como registro histórico não verificado | — |
| 3 | Campos incompletos na extração do PDF | Parcial | **Corrigido** | 181 fórmulas em linha convertidas em texto. Na extração do PDF, zero campos vazios; "99,91 ± 0,15 %" nas 8 menções; p. 27 com "(2592 simulações)… (864)… (864)"; DOCX com os mesmos valores | — |
| 4 | Equivalência MATLAB–Python afirmada além da evidência | Parcial | **Corrigido no texto** · V3 **fora do escopo** | 1.2: "conferindo parâmetros, matrizes e índices… contra o código de origem". 3.1: título "Conferência da Implementação" e as duas diferenças deliberadas (Δt, m13). 6.4: "conferida no código, não por execução… fora do escopo deste trabalho". B.5 reescrita (§2). B.7: "apoia-se apenas na conferência" | Opcional: citar na 6.4 a evidência indireta da 5.8.3 (§2.2) |
| 5 | Conclusão sugere viabilidade prática imediata | Pendente | **Pendente — texto** | Resumo: *"Conclui-se que o diagnóstico é viável sem instalar sensores no veículo."* 6.1: *"o custo marginal de hardware não é apenas baixo, é nulo."* | Reescrever (§4, item 1) |
| 6 | Campanhas antigas e novas misturadas | Parcial | **Parcial — texto** | Legendas de 13, 16, 20, 22 e 24 nomeiam a campanha; A.9 rastreia tudo | Nomear a campanha nas legendas das Tabelas 8–11 e 17 |
| 7 | Frases metadiscursivas e categóricas | Pendente | **Pendente — texto** | "merece registro" (2.1.1); "determinante" (2.2.1, 2.3, 6.3.3); "decisiva" (4.4, 5.8.2); "Registre-se" (6×) | Reescrever |
| 8 | Ritmo uniforme e vocabulário abstrato | Pendente | **Pendente — texto** | Abertura da introdução; "foco central"; "transposição desta tecnologia"; "compra" (4×, 5.7 e 6.1); "a cadeia completa consome 5 ms" | Reescrever |

**Balanço: 4 corrigidas, 1 parcial, 3 pendentes. As pendentes são todas de texto.**

### 1.2 Demais apontamentos (Manus e V1)

| Apontamento | Situação | Onde |
|---|---|---|
| Contradição aritmética na 6.1 (3,98 × 3,21 = 0,08) | **Corrigido** | 6.1, 5.8.2, 5.8.4, Tabela 22 |
| Resultados anteriores à correção do simulador | **Corrigido** no que sustenta conclusões | Tabela 21 separada; Figura 16 regerada; B.5 atualizada |
| Terminologia (saúde × integridade; via × pista × estrada) | **Parcial — texto** | "integridade" no Resumo, 4.3 e 5.9 |
| Legenda que antecipa a conclusão | **Pendente — texto** | Figura 22 |
| "Segurança ativa" na introdução | **Pendente — texto** | 1, segundo parágrafo |
| "O logaritmo… separando a excitação da via da resposta do sistema" | **Pendente — bug de texto** | 2.5 (afirmação tecnicamente incorreta; §3, ataque C) |
| Δt: "1 ms, o que satisfaz a Equação 5" logo após calcular 0,88 ms | **Pendente — bug de texto** | 2.2.1 |
| Remissão da calibração às "simulações externas da Seção 5.8.1" | **Pendente — bug de texto** | A.7.2 (a 5.8.1 não é mais sobre aquelas simulações) |
| Resumo reporta o sistema que falha com ruído de celular, e não o genérico recomendado na 6.2.3 | **Pendente — texto** | Resumo/Abstract (§4, item 1) |

---

## 2. A correção desta passada, avaliada pela banca

### 2.1 Correspondência MATLAB–Python — ponto concedido

O texto passou a afirmar exatamente o que foi feito: conferência de parâmetros,
matrizes e índices contra o código de origem. O que não foi feito — a comparação
das séries por execução — está declarado como fora do escopo, e não prometido. A
banca concede o ponto.

A correção encontrou três defeitos que o relatório anterior não tinha visto:

| defeito | antes | agora |
|---|---|---|
| B.5 desatualizada | "A correção implicaria regerar as 14 400 simulações, e não foi realizada" | as duas divergências foram corrigidas em 10/09 e as 14 400 simulações regeradas; efeito de +10,8 % (`Kv`), +4,7 % (m13) e +15,2 % no RMS do assento |
| Título contraditório | "Anomalia herdada do modelo original", enquanto o texto concluía que não era herdada | "Divergências da conversão e sua correção" |
| Remissão sem destino | 5.8.1 e A.10 citavam "as correções de `Kv` e `m13` descritas no Apêndice B", e o m13 não estava lá | a B.5 descreve o m13: 62,697 kg ativo e 32,697 kg comentado na base; só 32,697 fecha os ~90 kg; a implementação da 5.8.3 usa o mesmo valor |

A omissão mais importante também foi corrigida. O Python **diverge de propósito**
do MATLAB em dois pontos: a massa do segmento 13 e o passo de integração (1 ms
fixo, contra `1/(10·v·nmax)` na base). Sem essa informação, uma banca que rodasse
o MATLAB acharia diferenças e as atribuiria a erro de conversão.

### 2.2 O que a banca ainda vai perguntar sobre isso

"Se o V3 não foi feito, o que sustenta que o seu simulador é o de Fedatto?" A
resposta honesta, dentro do escopo, tem três partes, e o texto pode dizer as três
sem experimento novo:

1. conferência de código: os 60 parâmetros e as matrizes, com a simetria como
   teste necessário (3.1);
2. as divergências encontradas foram corrigidas, e as deliberadas estão
   declaradas (B.5);
3. **evidência indireta, não verificação:** um modelo treinado só com dados deste
   simulador erra 2,83 p.p. sobre 840 simulações de uma implementação
   independente, em MATLAB, que segue a mesma base (5.8.3, Tabela 23). Isso é
   *compatível com* as duas implementações produzirem sinais equivalentes no nível
   dos descritores. Não *demonstra* identidade ponto a ponto, e não deve ser
   chamado de verificação.

A sugestão é acrescentar o item 3 à limitação da 6.4 como atenuante, com essa
redação cautelosa. Não é obrigatório.

---

## 3. Críticas da banca convertidas ao escopo congelado

As críticas do V1 que exigiriam experimento viram **limitação declarada**. Os
números da sabatina ficam no diário para a arguição oral.

| Ataque | Crítica | Ação dentro do escopo | Onde |
|---|---|---|---|
| **A** mecanismo | A Eq. 10 degrada k e c juntos; o método responde sobretudo à perda de rigidez. A degradação só do amortecedor, que é a falha dominante em serviço, não foi estudada | Declarar na 6.4, com essa redação: "a degradação em que só o amortecimento se reduz não foi estudada; nas simulações, o efeito medido decorre principalmente da perda de rigidez". Retirar do Resumo qualquer leitura de "desgaste de amortecedor" | 2.4, 6.4 |
| **B** linearidade | Modelo linear, pneu com contato bilateral: na via D a velocidades altas o pneu perderia contato na realidade | Declarar na 6.4 que o modelo não representa perda de contato do pneu nem batentes, e que os resultados na classe D valem dentro dessa hipótese | 6.4 |
| **B** Newmark | Texto se contradiz: Δt ≤ 0,88 ms calculado, 1 ms adotado "satisfazendo" o critério; o maior autovalor (237 Hz) pediria 0,42 ms | **Bug de texto — corrigir**: enunciar o critério pela banda de análise (modos até 50 Hz), que 1 ms atende com folga, citando a convergência da Figura 3 | 2.2.1 |
| **C** fixação | O sensor é suposto rígido no assento; a fixação do celular não foi modelada | Já declarado na 6.4. Acrescentar que o descritor é sensível ao **nível** do sinal, de modo que ganho e fixação do sensor afetam a estimativa | 6.4 |
| **C** logaritmo | "O logaritmo converte produtos em somas — separando a excitação da via da resposta do sistema": com um sensor, a separação não é possível | **Bug de texto — corrigir**: "o logaritmo transforma produtos em somas; a separação entre excitação e resposta exigiria uma referência que um único sensor não fornece" | 2.5 |
| **D** cascata | As classes ISO são discretas no treino e contínuas na rua; o Estágio 1 falha em baixa velocidade (2 de 48 a 20 km/h) | Declarar na 6.4 que a avaliação usa quatro níveis discretos de rugosidade e que o desempenho para rugosidade intermediária não foi medido; manter a menção aos 20 km/h (já feita) | 6.4 |
| **E** ocupante | Ocupante único, 91,3 kg | Já declarado na 6.4 | — |
| **F** outro veículo, via real | Um veículo, via gaussiana estacionária | Já declarado. Ajustar o Resumo para "um veículo simulado" | Resumo |
| **G** operação | Sem curva, frenagem nem aceleração | Já declarado na 6.4 | — |
| **H** verificação | V3 não feito | **Fora do escopo — declarado** (3.1, 6.4, 6.5) | — |

---

## 4. Plano de ação — somente texto e bugs

### 4.1 Texto (em escopo)

| # | Ação | Onde | Tempo |
|---|---|---|---|
| 1 | Reescrever a frase final do Resumo e do Abstract e o fim da 6.1 com o que foi demonstrado: "em simulação, de um veículo, sem ruído de medição, com a via corretamente classificada"; retirar "custo … é nulo"; mencionar o genérico como variante para aquisição por celular | Resumo, Abstract, 6.1 | 30 min |
| 2 | Corrigir o critério de Δt | 2.2.1 | 20 min |
| 3 | Corrigir a frase do logaritmo | 2.5 | 10 min |
| 4 | Declarar as limitações A, B, C (nível), D | 6.4 | 40 min |
| 5 | Corrigir a remissão da calibração | A.7.2 | 10 min |
| 6 | Legenda da Figura 22; campanha nas legendas das Tabelas 8–11 e 17 | 5.x | 20 min |
| 7 | Estilo: "compra", "integridade", "segurança ativa", "determinante", "decisiva", "merece registro", abertura da introdução | vários | 45 min |
| 8 | Opcional: evidência indireta da 5.8.3 na limitação MATLAB–Python | 6.4 | 10 min |

Total: cerca de 3 horas.

### 4.2 Bugs de código existentes (em escopo)

| # | Bug | Onde | Correção |
|---|---|---|---|
| 1 | `Teste_Final.py` carrega o modelo de sensor único **da campanha em grade** (`so_assento_mfcc`), não o definitivo (`so_assento_mfcc_vcont`) | `Python/Teste_Final.py` e a cópia idêntica em `01_CODIGO/interop/`, linha 226 | apontar para `so_assento_mfcc_vcont`; a validação do relatório já usa `Validacao2_Reexecucao.py`, então o texto não muda |
| 2 | A cópia em `01_CODIGO/interop/` não roda no lugar: importa `gerar_dataset_mfcc` da própria pasta e procura `models/` ao lado de si | `01_CODIGO/interop/Teste_Final.py`, linhas 59–67 | ajustar os caminhos, ou declarar no A.10 que o pacote `01_CODIGO/` é arquivo, executado a partir de `Python/` (já parcialmente declarado) |
| 3 | `Teste_Final.py` interrompe diante de graus fora da grade de 10 p.p. (matriz de confusão com rótulos fixos 50…100) | `Teste_Final.py`, linhas 348–425 (diário de 14/09, item 6) | discretizar antes da matriz, ou pular a matriz para graus fora da grade; já declarado no A.10 |
| 4 | `main.tex` e `sections/*.tex` desatualizados em relação ao HTML | `LATEX_TCC/` | decidir: declarar no A.9 que o `.tex` é obsoleto e o HTML é a fonte, ou retirá-lo da entrega |

Não é bug: `DoE_Simulacoes.m` e `Carro_biod.m` mantêm m13 = 62,697 kg. A
implementação de origem fica preservada como está, para rastrear a conversão, e a
divergência está documentada na B.5.

---

## 5. Veredito

**(i) Decisão.** Revisão de texto. Os números estão coerentes, rastreáveis e
verificados. Nada do que resta exige experimento.

**(ii) As três passagens mais fracas, citadas do texto:**

1. *"Conclui-se que o diagnóstico é viável sem instalar sensores no veículo."*
   (Resumo) — afirma viabilidade de campo a partir de uma simulação sem ruído, de
   um veículo, com sensor rígido.
2. *"Adota-se, neste trabalho, Δt = 1 ms fixo, o que satisfaz a Equação 5."*
   (2.2.1) — o parágrafo anterior calcula 0,88 ms.
3. *"O logaritmo converte produtos em somas — separando a excitação da via da
   resposta do sistema."* (2.5) — com um único sensor, essa separação não é
   possível.

**(iii) As três perguntas que o aluno precisa saber responder na defesa**, com as
respostas orais que os números do diário sustentam:

1. "Com só o amortecedor degradado, o que o seu sistema lê?" — *Não foi estudado
   no trabalho; na verificação exploratória, o sistema lê perto de 97 % para um
   amortecedor a 50 %: ele responde à perda de rigidez. Está declarado como
   limitação.*
2. "Por que a validação em cadeia completa erra o dobro do teste interno?" —
   *Duas vias trocadas a 20 km/h custam ~94 p.p. cada; sem elas, 2,70 p.p. É a
   dependência da cascata em relação ao Estágio 1, declarada na 6.4.*
3. "O seu simulador é o de Fedatto?" — *Conferido no código, parâmetro a
   parâmetro e matriz a matriz; as divergências encontradas foram corrigidas, e as
   deliberadas estão declaradas; a comparação por execução ficou fora do escopo. A
   5.8.3 é compatível com as duas implementações gerarem descritores equivalentes,
   sem ser uma verificação.*

**(iv) O que o trabalho faz melhor que a maioria.** Em todas as correções de hoje
o trabalho trocou o conveniente pelo verificável: 3,19 no lugar de 3,21, 6,53 no
lugar de 3,44, "conferido" no lugar de "confirmou a equivalência". Um trabalho que sabe declarar com precisão o que não fez é mais
fácil de defender do que um que afirma tudo.

---

## 6. Checklist

### Coerência dos resultados
- [x] O resumo e o abstract apresentam os mesmos números.
- [x] A conclusão usa apenas resultados reproduzidos.
- [x] Todas as diferenças aritméticas foram recalculadas.
- [x] As tabelas principais usam a mesma execução; a 21 separa reexecução e histórico.
- [ ] Cada tabela informa a campanha (faltam 8–11 e 17).
- [x] Resultados anteriores à correção do simulador atualizados ou marcados como históricos (B.5 incluída).
- [x] O intervalo de confiança do Estágio 1 está preenchido e é extraível.
- [x] Não existem símbolos ausentes na extração de texto do PDF.

### Método e validade
- [x] A separação entre perfis de via de treino e teste está demonstrada.
- [x] A validação do sensor único na cadeia completa foi reexecutada.
- [x] A correspondência MATLAB–Python é descrita como conferência de código em todo o texto.
- [x] O V3 está declarado fora do escopo.
- [ ] O Resumo não afirma viabilidade sem condição.
- [ ] A degradação só do amortecedor está declarada como não estudada.
- [ ] A rugosidade intermediária está declarada como não avaliada.

### Bugs
- [ ] 2.2.1 (Δt), 2.5 (logaritmo), A.7.2 (remissão).
- [ ] `Teste_Final.py` apontando para o modelo definitivo.
- [ ] Destino do `main.tex` decidido.

### Estilo
- [ ] Abertura da introdução, "segurança ativa", "compra", "integridade".
- [ ] "Determinante", "decisiva", "merece registro".
- [ ] Legenda da Figura 22.

---

## 7. Atualização do contexto do revisor (`prompt.txt`)

Além das atualizações listadas no V1 (Δt de 1 ms, headline de 3,19 p.p., 2,47 ×
2,25, Validação 2 reexecutada), o contexto do revisor deve registrar:

- a correspondência MATLAB–Python está declarada como **conferência de código**,
  com as duas diferenças deliberadas (Δt e m13), e o V3 como **fora do escopo**;
- o **escopo está congelado**: a banca pode cobrar limitações e redação, não novos
  experimentos.

---

## Referências desta revisão

- `Revisor/Relatório de revisão do TCC_Manus_AI.md` · `Revisor/Relatório de revisão do TCC_2026-09-15.md` (V1) · `Revisor/prompt.txt`
- Correções de 15/09: `TCC_Final/04_DIARIO/2026-09-15_versao_definitiva_dos_resultados.md`, `…_validacao2_reexecutada.md`, `…_formulas_em_linha_como_texto.md`, `…_correspondencia_matlab_python.md`
- Números para a arguição oral: `TCC_Final/04_DIARIO/2026-09-15_sabatina_banca_perguntas_respostas_referencias.md`
- Fatos da B.5: `TCC_Final/04_DIARIO/2026-09-10_correcoes_simulador_e_grade_de_velocidades.md`, seção 2

> Este relatório não substitui a conferência das normas da UFRGS e da ABNT.
