---
tipo: apendice
apendice: A
fonte: 01-Documentacao/LaTeX/3-pos-texto/02-apendices.tex
script:
  - 02-Scripts/Python/2_atributos/mfcc_generico.py
  - 02-Scripts/Python/6_diagnostico/pacote_banca/
aliases:
  - Apêndice A
  - Normalização do espectro e pacote de software
  - Pacote da banca
tags:
  - tcc/apendice
---

> [!abstract] TCC, Apêndice A
> **Normalização do espectro e pacote de software**
> `3-pos-texto/02-apendices.tex`

## Normalização do espectro

- **O problema.** O espectro de potência de um segmento de $N$ amostras tem magnitude proporcional ao quadrado de $N$. Com quadro de duração fixa, $N$ é proporcional à taxa de amostragem, e os coeficientes cepstrais passariam a depender do hardware de aquisição, e não só do sinal.
- **A solução.** O espectro é escalado para densidade espectral de potência, em aceleração ao quadrado por hertz, com o fator de correção da janela de Hann. Assim, registros adquiridos a taxas distintas produzem descritores comparáveis, requisito de qualquer aplicação embarcada.
- **Uso.** A variante do sistema destinada a hardware desconhecido usa essa normalização junto com treinamento sob ruído, taxa e duração sorteados ([[5.8 Robustez e delineamento]]).

## Pacote de software

- O software do sistema final está organizado em pacote autocontido: o modelo treinado, o extrator de atributos, exemplos de simulação e um verificador que confronta as métricas obtidas com as relatadas no texto.
- A execução depende apenas de NumPy, pandas e SciPy ([[2020 - Harris - Array Programming with NumPy|Harris et al., 2020]]; [[2020 - Virtanen - SciPy 1.0|Virtanen et al., 2020]]).
- A predição não depende da biblioteca usada no treinamento ([[2011 - Pedregosa - Scikit-learn|Pedregosa et al., 2011]]), para continuar executável em ambientes distintos daquele em que os modelos foram ajustados.

## No repositório

```bash
cd 02-Scripts/Python/6_diagnostico/pacote_banca
python diagnosticar.py          # o caminho do CSV é definido no início do arquivo
python verificar.py             # confere o pacote contra os modelos e as métricas do texto
```

Para pastas inteiras e outros formatos (celular, intercâmbio, MATLAB): `python 02-Scripts/Python/6_diagnostico/exemplos/diagnosticar.py <arquivo ou pasta>`, e os seis exemplos com as saídas esperadas em `bash 02-Scripts/Shell/rodar_exemplos.sh`.

## Ligações

- Coeficientes cepstrais: [[3.5 MFCC]]
- Conclusão que cita o pacote: [[07-Conclusao]]

> [!warning] Apontamentos da banca
> Item 17: a banca pede tirar o pacote da Conclusão, por não ser resultado.
