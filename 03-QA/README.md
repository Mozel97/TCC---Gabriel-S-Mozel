# 03-QA: verificação e evidências

Tudo o que confere o trabalho ou sustenta um número do texto.

| Pasta | Conteúdo |
|---|---|
| `revisoes/` | Prompts do revisor do texto e os relatórios de revisão (15/09 a 02/10/2026) |
| `apresentacao/` | Slides da defesa (`.pptx` editável, com notas do apresentador), em revisão |
| `estudo/` | Material de estudo (12/10/2026): referências comentadas em HTML, comparação com Ott et al. (2026) e patch para citá-lo, roteiro de vídeo de 3 min e audiolivro do TCC; ver o `LEIA-ME.md` da pasta |
| `understand-anything/` | Plugin Understand-Anything e o grafo interativo do código (`02-Scripts`), em revisão; ver o `LEIA-ME.md` da pasta |
| `verificacao/` | `conferir_base.py`: simulador Python contra a base MATLAB `Carro_biod.m` |
| `metricas/` | JSON e CSV gerados pelos scripts de `02-Scripts/Python`; cada número citado no texto aponta para um deles (ver `01-Documentacao/Markdown/metodo/04_resultados.md`) |
| `metricas/orientador/` | Predições e relatórios sobre os dados do orientador |
| `logs/` | Logs de execução dos treinos (`<script>/<script>_<data>.log`) e das campanhas (`campanhas/`) |
| `figuras/` | Todas as figuras geradas para o relatório longo; as do LaTeX ficam em `01-Documentacao/LaTeX/0-figuras/` |

Para conferir que tudo se reproduz: `bash 02-Scripts/Shell/reproduzir.sh` (sem simular)
e, para a simulação, `02-Scripts/Python/2_atributos/gerar_dataset_mfcc.py 1000 0` com
`TCC_DADOS` apontando para uma pasta temporária, comparando o CSV com
`02-Scripts/Python/dados/mfcc/mfcc_seed1000.csv`.
