---
tipo: campanha
campanha: "ensaios complementares"
pasta: "simulados na hora, sem gravação do sinal"
uso: "campanha fatorial, varredura de velocidade, passo, confundidores e robustez"
doc: 01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md
aliases:
  - Campanha fatorial
  - Conjuntos simulados na hora
tags:
  - dados/campanha
---

> [!info] Fora da Tabela C.1
> Conjuntos que os scripts de avaliação simulam na hora, sem gravar o sinal. Não entram nas 14 400 simulações do banco principal nem na Tabela C.1. O item 12 de [[Apontamentos da banca]] aponta essa ausência no Capítulo 4.

## Os cinco conjuntos

| Conjunto | Tamanho | Script | Onde aparece no TCC |
|---|---|---|---|
| Campanha fatorial | 484 simulações: 11 velocidades × 11 níveis de saúde × 4 vias, fora das grades de treino | `4_avaliacao/Erro_por_Condicao.py` | Tabela 6, [[5.4 Comparacao entre modelos]] |
| Varredura de velocidade | 15 velocidades × vias B e C × saúde de 70 e 90 % (60 condições), quatro registros por ponto, perfis inéditos | `5_figuras/figuras_fundamentacao.py` | Figura 7, [[5.8 Robustez e delineamento]] |
| Sensibilidade ao passo | 10 casos × passos de 1 e 0,1 ms; vias B, C e D; 20 a 120 km/h | `4_avaliacao/Sensibilidade_Passo.py` | [[3.3 Integracao de Newmark]] |
| Confundidores e montagem do sensor | 12 a 18 registros por caso, vias B e C | `4_avaliacao/Sabatina_Confundidores.py` | [[6.2 Alcance do descritor]], [[6.6 Limitacoes]] |
| Robustez à aquisição | 6 registros por condição | `4_avaliacao/Robustez_Aquisicao.py` | [[5.8 Robustez e delineamento]] |

Os scripts ficam em `02-Scripts/Python/`, e as saídas, em `03-QA/metricas/` (`erro_por_condicao*.csv`, `varredura_velocidade.csv`, `sensibilidade_passo.csv`, `sabatina_*.csv`, `robustez_aquisicao.csv`).

## Outros conjuntos do repositório

| Conjunto | Pasta em `dados/` | Uso |
|---|---|---|
| Campanha genérica | `campanha_generica` | treino do modelo genérico, com ruído, taxa e duração sorteados ([[5.8 Robustez e delineamento]]) |
| Domínio do orientador | `campanha_herbertdom`, `campanha_herbertdom_vprof` | retreino na parametrização do orientador |
| Dados do orientador | `orientador/` (fora do git) | 840 + 200 simulações para testes externos, geradas por `02-Scripts/MATLAB/projeto_orientador/` |

Todas as campanhas: [[C - Campanhas de simulacao]].
