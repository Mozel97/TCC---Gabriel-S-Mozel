---
tipo: capitulo
capitulo: 4
fonte: 01-Documentacao/LaTeX/2-capitulos/04-metodologia.tex
aliases:
  - Metodologia
  - Capítulo 4
tags:
  - tcc/metodologia
---

> [!abstract] TCC, Capítulo 4
> **Metodologia**
> `2-capitulos/04-metodologia.tex`

A metodologia segue um fluxo único, da verificação do modelo às métricas de avaliação.

```mermaid
flowchart LR
    A["Simulador de 20 GL<br/>conferido contra o MATLAB"] --> B["Campanhas<br/>14 400 simulações"]
    B --> C["Atributos<br/>20 cepstrais por sensor"]
    C --> D["Partição por realização<br/>18 / 6 / 6"]
    D --> E["Estágio 1<br/>classe de via"]
    E --> F["Estágio 2<br/>saúde"]
    F --> G["Métricas<br/>erro, R², Spearman"]
```

## Seções

| Seção | Nota | O que traz |
|---|---|---|
| 4.1 | [[4.1 Verificacao do simulador]] | conversão do MATLAB para Python, a divergência corrigida e as diferenças deliberadas |
| 4.2 | [[4.2 Geracao dos dados e delineamento]] | as campanhas e o delineamento pareado |
| 4.3 | [[4.3 Atributos, particao e validacao]] | descritores, partição por realização, linhas de base, permutação e validação cruzada |
| 4.4 | [[4.4 Cascata e metricas]] | os dois estágios, as duas configurações de sensores e as métricas |

## No repositório

- Reprodução passo a passo: `01-Documentacao/Markdown/metodo/05_reproducao.md`
- Dados e campanhas: `01-Documentacao/Markdown/metodo/02_dados_e_campanhas.md` e [[C - Campanhas de simulacao]]
- Reprodução rápida, sem simular: `bash 02-Scripts/Shell/reproduzir.sh`

> [!warning] Apontamentos da banca
> Itens 12 (ensaios descritos só nos resultados e nas discussões, como a campanha fatorial de 484 simulações), 35 (campanhas mal explicadas) e 36 (hiperparâmetros fora do texto). Os ensaios que o texto não descreve no Capítulo 4 estão em [[Ensaios complementares]].
