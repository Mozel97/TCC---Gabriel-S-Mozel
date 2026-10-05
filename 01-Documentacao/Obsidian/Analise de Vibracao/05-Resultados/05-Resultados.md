---
tipo: capitulo
capitulo: 5
fonte: 01-Documentacao/LaTeX/2-capitulos/05-resultados.tex
rotulo: sec:testes
doc: 01-Documentacao/Markdown/metodo/04_resultados.md
aliases:
  - Testes numéricos e comparação entre os modelos
  - Resultados
  - Capítulo 5
tags:
  - tcc/resultados
---

> [!abstract] TCC, Capítulo 5
> **Testes numéricos e comparação entre os modelos**
> `2-capitulos/05-resultados.tex` · Figuras 3 a 7 · Tabelas 3 a 8

## Seções

| Seção | Nota | Figuras e tabelas |
|---|---|---|
| 5.1 | [[5.1 Assinatura espectral]] | Figura 3 |
| 5.2 | [[5.2 Estagio 1 - classe de via]] | Tabela 3 |
| 5.3 | [[5.3 Efeito da representacao]] | Tabela 4 |
| 5.4 | [[5.4 Comparacao entre modelos]] | Tabelas 5 e 6 |
| 5.5 | [[5.5 Sistema final]] | Figuras 4 e 5, Tabela 7 |
| 5.6 | [[5.6 Linhas de base e validacao cruzada]] | Tabela 8 |
| 5.7 | [[5.7 Saude fora da grade]] | Figura 6 |
| 5.8 | [[5.8 Robustez e delineamento]] | Figura 7 |

## Qual delineamento de velocidade cada resultado usa

O último parágrafo da Seção 5.8 avisa:

- **Velocidades contínuas:** Tabelas 3, 7 e 8 e os erros da Seção 5.7.
- **Grade fixa de seis velocidades, igual para todos os modelos:** Tabelas 4 e 5 e a Figura 6.
- **As duas, de propósito:** a Tabela 6 compara variantes treinadas de um jeito e de outro.

## Cada número e o seu arquivo

Os arquivos ficam em `03-QA/metricas/`. A correspondência segue `metodo/04_resultados.md`, e os valores foram reproduzidos na reorganização de 03/10.

| Número no TCC | Valor | Seção | Arquivo |
|---|---|---|---|
| erro, $R^2$, Spearman e acerto exato do sistema final | 3,19 p.p.; 0,949; 0,979; 82,52 % | 5.5 | `so_assento_mfcc_vcont.json` |
| os mesmos da referência | 2,26 p.p.; 0,973; 0,985; 92,94 % | 5.5 | `regressao_mfcc_vcont.json` |
| acerto do Estágio 1 no teste | 100,00 % | 5.2 | `so_assento_mfcc_vcont.json` |
| estimativa média nos níveis de 100 e 50 % | 96,8 % e 49,0 % | 5.5 | `vies_por_nivel_vcont.csv` |
| linhas de base, permutação, validação cruzada | 18,66; 15,00; 15,08 ± 0,10; 3,21 ± 0,04; 3,29 ± 0,11 | 5.6 | `linhas_de_base.json` |
| acerto do Estágio 1 na validação cruzada | 99,91 ± 0,15 % | 5.2, 5.6 | `linhas_de_base.json` |
| comparação entre formulações (Tabela 5) | Ridge 0,51 p.p. após discretização | 5.4 | `comparacao_modelos.csv` |
| campanha fatorial (Tabela 6) | 2,54 a 23,70 p.p. | 5.4 | `erro_por_condicao_resumo.csv` |
| saúde fora da grade | 3,00 e 2,38 p.p. | 5.7 | `teste_fora_da_grade_vcont.csv` |
| formulações fora da grade (Figura 6) | 432 valores contra 6 | 5.7 | `teste_fora_da_grade.csv` |
| varredura de velocidade (Figura 7) | 3,24; 76,44; 3,69; 3,81 p.p. | 5.8 | `varredura_velocidade.csv` |
| reamostragem e ruído | 1,64; 8,7; 14,6; 2,4; 2,9 p.p. | 5.8 | `robustez_aquisicao.csv` |
| assinatura espectral (Figura 3) | valor eficaz −7,5 %, centroide −15,3 % | 5.1 | calculado por `5_figuras/Figuras_Espectro_MFCC.py` sobre a campanha B |

Números do Capítulo 3 e do Capítulo 6: modos em `modos_20gl.csv` e `analise_modal.csv` ([[3.4 Degradacao e assinatura espectral]]), passo em `sensibilidade_passo.csv` ([[3.3 Integracao de Newmark]]), cadeia completa em `validacao2_reexecucao_metricas.json` ([[6.4 Cadeia completa]]), alcance e confundidores em `sabatina_confundidores_resumo.csv` e `sabatina_extra_resumo.csv` ([[6.2 Alcance do descritor]]), contato do pneu em `sabatina_dlc.csv` ([[6.6 Limitacoes]]).

> [!warning] Apontamentos da banca
> Itens 19 (Figura 7 antes de ser citada), 32 (mais tabelas que gráficos), 33 (o capítulo não começa pelas linhas de base nem diz logo qual delineamento cada tabela usa), 34 (contradição na Seção 5.6), 39 (dois sentidos de "erro") e 43 (Tabela 7 e Figura 5 caem dentro da Seção 5.6). Ver [[Apontamentos da banca]].
