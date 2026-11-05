# Diário de melhoria: as equações do TCC e suas referências

- **Data:** 13/10/2026.
- **Revisado:** fontes `.tex` de `01-Documentacao/LaTeX` (fundamentação no commit de 05/10/2026). Número e página de cada equação tirados do `.aux` da última compilação. Páginas do TCC pela numeração impressa.
- **Pergunta:** cada equação e cada relação matemática usada no texto tem referência? De onde vem? Dá para referenciar no Rao?
- **Referência principal:** RAO, S. S. *Vibrações mecânicas*. 4. ed. São Paulo: Pearson Prentice Hall, 2008. Exemplar local (449 p., escaneado com OCR):
  `~/Downloads/TCC - Gabriel Silva Mozel-20260826T020825Z-1-001/TCC - Gabriel Silva Mozel/Docs/RAO_Vibracoes_Mecanicas.pdf`.
  - As páginas do Rao citadas aqui são as **impressas no livro**. Para achar no PDF, some 22 nos capítulos 1 a 6 e 21 nos capítulos 10 e 11.
  - Conferi cada equação e cada página do Rao citadas aqui na imagem da própria página, não só no texto do OCR.
- **Limite do Rao:** a edição brasileira impressa traz só os capítulos 1 a 11. Os capítulos 12 a 14 do original (elementos finitos, vibração não linear e **vibração aleatória**) ficaram num material online protegido por senha (aviso no prefácio, p. 16 do PDF). Por isso o Rao impresso não cobre a densidade espectral do perfil de via nem a síntese de perfis aleatórios.
- **Nada no texto principal foi alterado.**

---

## 1. Visão geral

O TCC tem 6 equações numeradas, todas na Fundamentação (Seção 3). Há ainda relações usadas no meio do texto, sem número, que também precisam de fonte.

**Situação hoje:** das 6 equações, só a Equação 2 (ISO 8608) tem citação. Nenhuma das Seções 3.4 e 3.5 cita nada. O Rao serve de fonte para as Equações 1, 4 e 5 e para quatro relações do texto.

| # | Equação ou relação | Onde | Citação hoje | Origem | Referência sugerida | Prioridade |
|---|---|---|---|---|---|---|
| Eq. 1 | $[M]\{\ddot q\} + [C]\{\dot q\} + [K]\{q\} = \{F\}$ | 3.1, p. 4 | nenhuma | equação clássica de sistemas com vários GL | Rao, Eq. (6.119), p. 233 | Alta |
| — | $[C]$ não proporcional: sem desacoplamento modal, modos complexos | 3.1, p. 4 | nenhuma | amortecimento não proporcional | Rao, Eq. (6.120), p. 233, e observação 2, p. 234 | Alta |
| Eq. 2 | $G_d(n) = G_d(n_0)\,(n/n_0)^{-w}$ | 3.2, p. 4 | ISO 8608 ✓ | norma | está certa; o Rao não cobre | — |
| — | $f = v\,n$ | 3.2, p. 4 | nenhuma | cinemática da excitação de base | Rao, Exemplo 3.3, p. 112 | Média |
| — | Newmark de aceleração média, estável para qualquer passo | 3.3, p. 4 | Newmark (1959) ✓ | método numérico | acrescentar Rao, Seção 11.10, p. 388 | Baixa |
| — | 20 pontos por período; 4,214 pontos e período 16 % mais longo a 237 Hz | 3.3, p. 4 | nenhuma | cálculo do autor | o Rao não traz o erro de período (ver 2.4) | Baixa |
| Eq. 3 | $k_1 = k_{1,\mathrm{nom}}\,s/100$ e $c_1 = c_{1,\mathrm{nom}}\,s/100$ | 3.4, p. 4 | nenhuma | definição do autor, declarada como hipótese | não precisa; opcional Ott et al. (2025) | Baixa |
| Eq. 4 | $[K]\{\varphi\} = \omega^2[M]\{\varphi\}$ | 3.4, p. 5 | nenhuma | problema de autovalor clássico | Rao, Eq. (6.61), p. 221 | Alta |
| — | frequência varia com $\sqrt{s}$: queda de 29 % no oscilador isolado | 3.4, p. 5 | nenhuma | oscilador de 1 GL | Rao, Eq. (2.14), p. 54 | Média |
| Eq. 5 | $f_{\mathrm{roda}} \approx \frac{1}{2\pi}\sqrt{(k_1+k_t)/m_1}$ | 3.4, p. 5 | nenhuma | **dedução do autor** (diário de 14–15/09) | Rao, Eqs. (1.10), p. 12, e (2.14), p. 54; $f=\omega/2\pi$, p. 25 | **Alta** |
| — | $\zeta$ da Tabela 2 | 3.4, p. 5 | nenhuma | autovalores complexos | Rao, Eqs. (2.66) a (2.68), p. 66–67, e p. 234 | Média |
| Eq. 6 | $c_q = \sum_m \log(E_m+\varepsilon)\cos[\pi q(2m-1)/2M]$ | 3.5, p. 6 | **nenhuma na seção** | Davis e Mermelstein (1980) | `davis1980`, já na bibliografia; o Rao não cobre | **Alta** |
| — | escala mel | 3.5, p. 6 | nenhuma na seção | Stevens, Volkmann e Newman (1937) | `stevens1937`, já na bibliografia | Média |
| — | regressão logística multinomial | 3.6, p. 6 | nenhuma | aprendizado estatístico | `hastie2009`, já na bibliografia | Baixa |
| — | espectro ∝ $N^2$; normalização para densidade espectral | Ap. A, p. 18 | nenhuma | processamento de sinais | Rao, Eq. (10.59), p. 360 | Baixa |
| — | amplitude $\sqrt{2\,G_d\,\Delta n}$ de cada harmônica | Ap. D, p. 19 | Fedatto (2019), para o gerador | representação espectral de processos aleatórios | o Rao impresso não cobre (ver 2.9) | Baixa |

**Prioridade:**
- **Alta:** equação sem fonte e que a banca pode questionar.
- **Média:** relação usada no argumento, fácil de referenciar.
- **Baixa:** melhora o texto, mas a falta não compromete.

---

## 2. Detalhe por item

### 2.1 Equação 1: equação de movimento (Seção 3.1, p. 4)

- **Hoje:** o parágrafo de abertura da Seção 3.1 cita Mastinu e Plöchl (2014) para o modelo de massas concentradas. A equação em si não tem fonte.
- **De onde vem:** equações de Lagrange com a função de dissipação de Rayleigh, ou segunda lei de Newton aplicada a cada massa.
- **No Rao:** Seção 6.15, **Eq. (6.119), p. 233**: $[m]\ddot{\vec x} + [c]\dot{\vec x} + [k]\vec x = \vec F$. É a Equação 1 do TCC, com $[m],[c],[k]$ minúsculos e $\vec x$ no lugar de $\{q\}$. A versão sem amortecimento está na Seção 6.8, Eq. (6.53), p. 220.
- **Frase seguinte do TCC:** "[C] … não é proporcional a [M] e [K]: o sistema não admite desacoplamento modal clássico, e seus modos são complexos". O Rao dá as duas partes:
  - **Eq. (6.120), p. 233:** amortecimento proporcional, $[c] = \alpha[m] + \beta[k]$, o caso que desacopla.
  - **Observação 2, p. 234:** "No caso geral de amortecimento, a matriz de amortecimento não pode ser diagonalizada simultaneamente com as matrizes de massa e rigidez. Nesse caso, os autovalores do sistema são ou reais e negativos ou complexos com partes reais negativas. Os autovalores complexos existem como pares conjugados: os autovetores também consistem em pares complexos conjugados." O livro acrescenta que a solução usual passa as $n$ equações de 2ª ordem para $2n$ de 1ª ordem, como faz `Analise_Modal.py`.
- **Sugestão (LaTeX):** `A equação de movimento \cite{rao2008} é` e, no fim da frase do amortecimento, `… e seus modos são complexos \cite{rao2008}.` Se quiser uma só citação, basta a segunda.

### 2.2 Equação 2: densidade espectral do perfil (Seção 3.2, p. 4)

- **Hoje:** cita a ISO 8608. Está certo, e nada precisa mudar.
- **No Rao:** o Rao impresso não tem o capítulo de vibração aleatória. A Seção 10.8.4 (p. 359–360) define a densidade espectral de um sinal, Eq. (10.58), mas não trata de perfil de via. A norma é a fonte certa.

### 2.3 $f = v\,n$ (Seção 3.2, p. 4)

- **Hoje:** sem fonte.
- **No Rao:** **Exemplo 3.3, p. 112**, "Veículo em movimento em uma estrada irregular": "A frequência ω de excitação de base pode ser determinada dividindo a velocidade do veículo v km/h pelo comprimento de um ciclo de irregularidade da estrada", com $\omega = 2\pi f = 2\pi\,(v \times 1000/3600)\,(1/6)$. É o mesmo $f = v/\lambda = v\,n$.
- **Sugestão:** `… temporal, $f = v\,n$ \cite{rao2008}, e atua …`

### 2.4 Integração de Newmark (Seção 3.3, p. 4)

- **Hoje:** cita Newmark (1959). Basta.
- **No Rao:** **Seção 11.10, p. 388**, Eqs. (11.93) a (11.98).
  - O texto diz que, com $\beta = \tfrac12$ e $\alpha = \tfrac14$, a aceleração é constante entre $t_i$ e $t_{i+1}$ (aceleração média).
  - O método é "incondicionalmente estável" dentro da faixa de parâmetros dada no fim da página.
  - Também avisa que $\beta \ne \tfrac12$ introduz amortecimento numérico espúrio. Com $\beta = \tfrac12$ não há amortecimento numérico, o que confirma que o erro do TCC é só de período, e não de amplitude.
- **Cuidado com a notação:** o Rao chama de $\alpha$ e $\beta$ o que Newmark (1959) e a maioria dos livros chamam de $\beta$ e $\gamma$. Na aceleração média, Rao: $\alpha = \tfrac14$, $\beta = \tfrac12$. Na notação usual: $\beta = \tfrac14$, $\gamma = \tfrac12$. O TCC não escreve os parâmetros, então não há conflito. Vale saber se a banca perguntar.
- **Erro de período (20 pontos, 4,214 pontos, 16 %):** o Rao não traz essa análise. Os números vêm de
  $$\frac{T_{\text{num}}}{T} = \frac{\omega\Delta t/2}{\arctan(\omega\Delta t/2)},$$
  que dá 1,008 a 50 Hz e 1,164 a 237,3 Hz (refeito em 13/10, confere). Há três opções:
  1. Deixar como está. O número é verificável e o efeito foi medido diretamente, com 0,54 p.p. no máximo.
  2. Dar a fórmula em nota de rodapé.
  3. Citar um livro com a análise de erro de período do método trapezoidal. Bathe (*Finite Element Procedures*) e Chopra (*Dynamics of Structures*) a trazem, mas **não há exemplar local e não conferi seção nem página**.
  - **Recomendação:** opção 1.
- **Observação lateral:** 1000/237 = 4,219, e não 4,214. O 4,214 usa a frequência sem arredondar (237,3 Hz). "Cerca de 4,2 pontos" evita a dúvida.
- **Sugestão (opcional):** `método de Newmark \cite{newmark1959,rao2008}`.

### 2.5 Equação 3: modelo de degradação (Seção 3.4, p. 4)

- **Hoje:** sem fonte. É uma **definição do autor**, e o texto já a apresenta como hipótese de modelagem ("Trata-se de hipótese de modelagem, e não de descrição geral"). Não exige referência.
- **Reforço opcional:** Ott et al. (2025), já citado na Seção 3.6, simulam a degradação do amortecedor da mesma forma: "Suspension damper degradation was simulated by scaling the damping characteristics to 0.5 and 0.6 of their original values" (p. 3 do PDF local). O TCC reduz pelo mesmo fator também a rigidez da mola. Essa extensão é sua, e convém deixar isso claro.
- **Sugestão (opcional):** `… reduzidos pelo mesmo fator, como \citeonline{ott2025} fazem com o amortecedor,`. Atenção: aumenta a linha.
- O Rao não se aplica.

### 2.6 Equação 4: problema de autovalores (Seção 3.4, p. 5)

- **Hoje:** sem fonte.
- **No Rao:** **Seção 6.9, Eq. (6.61), p. 221**: $\big[[k] - \omega^2[m]\big]\vec X = \vec 0$. É a Equação 4 do TCC reescrita. Na mesma página:
  - Eq. (6.63) é a equação característica.
  - O texto diz que $\omega$ é a frequência natural e $\vec X$ a forma modal.
  - Com $[k]$ e $[m]$ simétricas e positivas definidas, as raízes são reais e positivas.
- **"29 % para um oscilador isolado":** vem de $\omega_n = \sqrt{k/m}$, **Eq. (2.14), p. 54** (Seção 2.2.4). Com $k$ multiplicado por 0,5, $\omega_n$ cai para $\sqrt{0{,}5} = 0{,}707$, ou seja, 29 %.
- **Sugestão:** `obtida do problema de autovalores \cite{rao2008}`. Cobre também a frase do oscilador isolado.

### 2.7 Equação 5: salto da roda (Seção 3.4, p. 5)

- **Hoje:** sem fonte. O diário mostra que você deduziu a equação para conferir a análise modal:
  - `01-Documentacao/Markdown/diario/04_14-15-09_revisao_validacoes_e_resultados_definitivos.md`, linhas 508–509: "O salto da roda varia 8 % e não os 29 % de √d porque o pneu não degrada: `f ≈ √((d·k1 + kt)/m1)/2π` dá 9,26 e 8,52 Hz — confere."
- **De onde vem:** de três resultados do Rao e de uma hipótese.
  1. Frequência natural de 1 GL: $\omega_n = \sqrt{k/m}$, **Eq. (2.14), p. 54**.
  2. Frequência em hertz: $f = \omega/2\pi$, **Seção 1.10.5, p. 25** ("frequência linear $f = \omega/2\pi$").
  3. Molas em paralelo: $k_{eq} = k_1 + k_2$, **Seção 1.7.1, Eq. (1.10), p. 12**.
  4. **A hipótese, que falta no texto:** na frequência da roda (cerca de 9 Hz), a carroceria (2160 kg, modos de 1 a 2 Hz) fica praticamente imóvel. A roda fica então presa entre dois pontos fixos, a carroceria pela mola $k_1$ e o chão pelo pneu $k_t$, e as duas molas atuam em paralelo.
- **Conferência (13/10):** com `DoE_Simulacoes.py` ($k_{1,\mathrm{nom}} = 87\,500$ N/m, $k_t = 200\,000$ N/m, $m_1 = 85$ kg):
  - saúde de 100 %: 9,256 Hz, contra 9,297 Hz do modelo completo;
  - saúde de 50 %: 8,523 Hz, contra 8,541 Hz.
  - Os números do texto conferem, e a aproximação erra menos de 0,5 %.
- **O que o Rao não tem:** a fórmula pronta do salto da roda. O mais próximo é o Problema 5.8 (p. 199), um modelo de 1/4 de veículo com roda e pneu, mas é exercício, não resultado. Livros de dinâmica veicular trazem a fórmula pronta (Gillespie, *Fundamentals of Vehicle Dynamics*, 1992, capítulo de conforto), mas **não há exemplar local e não conferi a página**. O Mastinu e Plöchl (2014), já na bibliografia, também não tem cópia local.
- **Sugestão:** explicitar a hipótese e citar o Rao para os três ingredientes:
  ```latex
  No salto da roda degradada, a massa não suspensa apoia-se também no pneu, que não
  se degrada; com a carroceria praticamente imóvel nessa frequência, a mola e o pneu
  atuam em paralelo \cite{rao2008}:
  ```
- **Por que é a de maior prioridade:** é a única equação do texto que é uma aproximação, e a aproximação depende de uma hipótese que o texto não diz. A banca pode perguntar de onde vem $k_1 + k_t$.

### 2.8 $\zeta$ da Tabela 2 (Seção 3.4, p. 5)

- **Hoje:** a nota da tabela diz que $\zeta$ vem "dos modos complexos do sistema", sem fonte nem definição.
- **Como o código calcula:** em `02-Scripts/Python/4_avaliacao/Analise_Modal.py`, linha 70, $\zeta = -\mathrm{Re}(\lambda)/|\lambda|$, com $\lambda$ o autovalor complexo do sistema em espaço de estados.
- **No Rao:**
  - $\zeta = c/c_c$, **Eq. (2.66), p. 66**.
  - As raízes de 1 GL são $s_{1,2} = (-\zeta \pm \sqrt{\zeta^2 - 1})\,\omega_n$, **Eq. (2.68), p. 67**. No caso subamortecido, $s = (-\zeta \pm i\sqrt{1-\zeta^2})\,\omega_n$, logo $|s| = \omega_n$ e $\zeta = -\mathrm{Re}(s)/|s|$. Essa é a definição do código.
  - Para vários GL com amortecimento geral, os autovalores aparecem em pares complexos conjugados (**p. 234**). Aplicar a mesma relação a cada par é a extensão usual.
- **Sugestão (opcional, se couber):** na nota da tabela, `… e, para $\zeta = -\mathrm{Re}(\lambda)/|\lambda|$, dos autovalores complexos $\lambda$ do sistema \cite{rao2008}.`

### 2.9 Equação 6: MFCC (Seção 3.5, p. 6)

- **Hoje:** a Seção 3.5 **não cita nada**. Davis e Mermelstein (1980) e Stevens (1937) estão na bibliografia, mas só são citados na Revisão bibliográfica (Seção 2.3, linhas 34–35 de `02-revisao-bibliografica.tex`).
- **De onde vem:** Davis e Mermelstein (1980) definem os coeficientes como $\mathrm{MFCC}_i = \sum_{k=1}^{20} X_k \cos[i(k - \tfrac12)\pi/20]$, com $X_k$ a log-energia do filtro $k$. A Equação 6 é essa fórmula com $M$ filtros: $\cos[\pi q(2m-1)/2M] = \cos[q(m - \tfrac12)\pi/M]$. **Fonte direta, custo zero:** a entrada já existe.
- **Escala mel:** a frase "a escala mel padrão é quase linear abaixo de 1 kHz" fica bem com `stevens1937`. O código usa $2595\log_{10}(1 + f/700)$ (`02-Scripts/Python/6_diagnostico/pacote_banca/mfcc.py`, linha 44). Essa forma analítica costuma ser atribuída a O'Shaughnessy (1987, *Speech Communication*), que não está na bibliografia nem foi conferido. Citar Stevens é suficiente para a escala.
- **O Rao não se aplica.**
- **Sugestões:**
  - `… toma-se o logaritmo e aplica-se a transformada discreta do cosseno \cite{davis1980},`
  - `Como a escala mel padrão \cite{stevens1937} é quase linear …`
- **Inconsistência encontrada (não é de referência):** o código usa a DCT-II **ortonormal** (`dct(..., type=2, norm="ortho")`, `mfcc.py`, linha 77). Ela multiplica a soma por $\sqrt{1/M}$ em $q = 0$ e por $\sqrt{2/M}$ nos demais.
  - A Equação 6 não tem esse fator, e os valores da Figura 2(c, d) estão na escala do código.
  - O modelo não muda, porque os atributos são padronizados.
  - Para fechar a conta, basta escrever "a menos de um fator de normalização" depois da equação ou incluir o fator $w_q$ na fórmula.

### 2.10 Regressão logística multinomial (Seção 3.6, p. 6)

- **Hoje:** Ridge cita Hoerl e Kennard (1970) e Random Forest cita Hastie et al. (2009). A regressão logística, que é o Estágio 1 do sistema final, não cita nada.
- **Sugestão:** `A regressão logística multinomial \cite{hastie2009}, …`. Hastie et al. (2009) tratam o modelo no capítulo de métodos lineares de classificação, e a entrada já existe.
- Não é equação, mas é o único método do sistema final sem fonte.

### 2.11 Apêndice A: normalização do espectro (p. 18)

- **Hoje:** sem fonte, nem para "magnitude proporcional ao quadrado de $N$" nem para "escalado para densidade espectral … com fator de correção da janela de Hann".
- **No Rao:** **Seção 10.8.4, Eq. (10.59), p. 360**: a densidade espectral digital é $S(\Delta\omega) = |x(\omega)|^2/(N\,\Delta t)$. A divisão por $N\,\Delta t$ é justamente o que remove a dependência da taxa de amostragem. A correção da janela de Hann não está no Rao.
- **Sugestão (opcional):** `… o espectro é escalado para densidade espectral de potência \cite{rao2008}, …`

### 2.12 Apêndice D: amplitude das harmônicas (p. 19)

- **Hoje:** o texto explica a diferença entre $\sqrt{G_d\,\Delta n}$ (gerador herdado de Fedatto, 2019) e $\sqrt{2\,G_d\,\Delta n}$ (o correto). O valor correto não tem fonte.
- **De onde vem:** do método de representação espectral. A variância de uma harmônica de amplitude $A$ é $A^2/2$, e ela deve igualar $G_d\,\Delta n$. Logo $A = \sqrt{2\,G_d\,\Delta n}$.
- **No Rao:** não está no livro impresso (vibração aleatória é o capítulo 14, só online). A Eq. (10.55), p. 359, define o valor eficaz, mas não chega à síntese.
- **Fonte usual:** Shinozuka e Deodatis (1991), "Simulation of stochastic processes by spectral representation", *Applied Mechanics Reviews*. **Não conferi; sem exemplar local.**
- **Recomendação:** deixar como está. A dedução cabe numa linha, e o apêndice já mede o efeito (razão de 0,498 a 0,501).

---

## 3. Entrada para a bibliografia

Segue o estilo do `01-referencias.bib`, com acentos escapados como nas entradas de Fedatto e Folz:

```bibtex
@book{rao2008,
  author    = {Rao, Singiresu S.},
  title     = {Vibra{\c c}{\~o}es mec{\^a}nicas},
  edition   = {4},
  address   = {S{\~a}o Paulo},
  publisher = {Pearson Prentice Hall},
  year      = {2008}
}
```

- **Ano:** a ficha catalográfica do exemplar traz "São Paulo: Pearson Prentice Hall, 2008", e o copyright diz 2009. Pela ABNT vale o ano da publicação, 2008.
- **Tradução:** se o modelo do DEMEC pedir o tradutor, acrescentar `note = {Tradu{\c c}{\~a}o de Arlete Simille Marques}`.
- **Páginas na citação:** `\cite[p.~233]{rao2008}` dá "(RAO, 2008, p. 233)". O TCC não usa página em nenhuma citação hoje. Para manter o padrão, use `\cite{rao2008}` simples. As páginas ficam neste diário para você responder à banca.

---

## 4. Resumo do que fazer

Ordem sugerida: primeiro o que custa menos e resolve mais.

1. **Equação 6:** `\cite{davis1980}` na DCT e `\cite{stevens1937}` na escala mel. As entradas já existem. (2.9)
2. **Equação 5:** meia frase com a hipótese da carroceria imóvel e `\cite{rao2008}`. (2.7)
3. **Equações 1 e 4:** `\cite{rao2008}` na equação de movimento ou na frase dos modos complexos, e no problema de autovalores. (2.1, 2.6)
4. **$f = v\,n$:** `\cite{rao2008}`. (2.3)
5. **Regressão logística:** `\cite{hastie2009}`. (2.10)
6. **Opcionais:** Newmark com o Rao (2.4), nota da Tabela 2 com a definição de $\zeta$ (2.8), Ott et al. (2025) na Equação 3 (2.5), Apêndice A (2.11).
7. **Consistência, sem relação com referência:** fator de normalização da DCT na Equação 6 (2.9) e "4,214" (2.4).

**Custo em páginas:** os itens 1 a 5 acrescentam 5 citações curtas ao corpo e uma entrada à bibliografia. O corpo está no limite de 15 páginas (o patch do Ott 2026 já leva à página 15/15). Antes de aplicar, é preciso compilar e contar as páginas. Esse passo **ainda não foi feito**; o próximo passo é preparar o `.diff` em `03-QA/estudo`, testado numa cópia.
