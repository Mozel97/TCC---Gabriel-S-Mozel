# 06. Contexto e referências

Condensa os antigos `01_visao_geral_e_objetivos.md`, `09_referencias.md` e
`10_mapa_para_o_tcc.md`. O roteiro de redação do antigo `10` foi superado pelo texto final
(`01-Documentacao/LaTeX/`), e o processo de escrita está no diário, fase 5.

## 6.1 Problema e pergunta

Molas e amortecedores perdem desempenho de forma gradual. A troca, decidida por quilometragem
ou por inspeção subjetiva, ora descarta componentes ainda operacionais, ora mantém em serviço
conjuntos comprometidos. Os trabalhos de diagnóstico de suspensão usam em geral os sensores do
próprio veículo e classificam o estado do amortecedor em categorias discretas, enquanto em
operação a classe de via varia e não é conhecida de antemão.

**Pergunta de pesquisa:** é possível estimar o grau de degradação da suspensão de um veículo
em movimento a partir da vibração medida em um único ponto, no assento, sem conhecer a classe
de rugosidade da via?

**Objetivo geral:** estimar o grau de degradação da suspensão dianteira esquerda a partir de
um único acelerômetro no assento, sem conhecimento prévio da via.

**Objetivos específicos:**

1. implementar o modelo de 20 GL e verificar a sua conversão a partir do código de origem;
2. gerar o banco de simulações sobre perfis ISO 8608 e extrair os atributos candidatos;
3. treinar e comparar modelos de formulações distintas sobre os mesmos dados e a mesma
   partição;
4. avaliar a estimativa em condições ausentes do treinamento.

**Escopo:** trabalho numérico. A degradação é um defeito idealizado: perda conjunta de rigidez
e amortecimento de um canto.

## 6.2 Contribuições

- **Escala mel reescalada:** uma escala mel ajustada à banda veicular (0,5 a 50 Hz), sobre a
  qual um modelo linear estima a saúde que os descritores estatísticos não recuperam.
- **Delineamento de velocidades:** a constatação de que o desempenho medido sobre uma grade
  fixa de velocidades não se estende aos intervalos entre seus pontos (erro mais de 20 vezes maior),
  com a correção por velocidades contínuas.
- **Regressão:** a formulação por regressão, que responde a níveis de degradação não vistos.
- **Simulador e pacote:** a verificação do simulador contra a base MATLAB, com duas
  divergências corrigidas, e um pacote autocontido para diagnóstico
  (`02-Scripts/Python/6_diagnostico/pacote_banca/`).

## 6.3 Referências por tema

As 31 entradas do texto estão em `01-Documentacao/LaTeX/3-pos-texto/01-referencias.bib`. Os
PDFs disponíveis ficam em `01-Documentacao/Referencias/artigos/` (só na cópia local, por
direito autoral).

| Tema | Chaves no `.bib` |
|---|---|
| Modelo veicular e biodinâmico | `fedatto2019` (base do simulador), `liang2006`, `mastinu2014`, `pacejka2006`, `newmark1959` |
| Normas | `iso8608` (perfil de via), `iso2631` (vibração de corpo inteiro) |
| Monitoramento de condição | `jardine2006`, `surucu2023`; no grupo de pesquisa do orientador: `menegazzo2021`, `folz2021` (MFCC e Random Forest) |
| Diagnóstico de suspensão | `guba2006`, `beduk2013`, `zehelein2020`, `ott2024`, `ott2025` (perdas auxiliares, validado em veículo real), `baicoianu2022` (modelo substituto) |
| MFCC | `davis1980`, `stevens1937`, `abdul2022` |
| Modelos | `hoerl1970` (Ridge), `hastie2009`, `hochreiter1997` (LSTM), `leontaritis1985` (NARX), `raissi2019` e `karniadakis2021` (aprendizado informado pela física), `sheth2023` (perdas auxiliares) |
| Software | `pedregosa2011` (scikit-learn), `paszke2019` (PyTorch), `harris2020` (NumPy), `virtanen2020` (SciPy) |

Pendências de conferência bibliográfica (dados que não puderam ser checados na fonte):
volume e páginas de `abdul2022`, dados de defesa de `fedatto2019` e paginação de `liang2006`.
