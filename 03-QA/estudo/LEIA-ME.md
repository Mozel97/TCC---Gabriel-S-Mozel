# 03-QA/estudo: material de estudo e divulgação do TCC

Gerado em 12/10/2026 a partir de `01-Documentacao/LaTeX/TCC_Gabriel_Mozel.pdf` (versão de
12/10/2026, 28 páginas). Nada fora desta pasta foi alterado.

| Arquivo | O que é |
|---|---|
| `2026-10-12_referencias_TCC.html` | As 31 referências, com resumo de cada obra, uso no TCC e seções onde aparecem. Abre no navegador, sem internet. Dá para ordenar pela lista ABNT ou pela ordem de citação, filtrar por tema e buscar |
| `2026-10-12_comparacao_Ott2026.html` | Resumo de Ott et al. (2026), comparação lado a lado com o TCC, fronteira do conhecimento, respostas para a banca e recomendação sobre citar o artigo |
| `2026-10-12_patch_citar_ott2026.diff` | Alterações propostas para citar Ott et al. (2026): uma entrada no `.bib`, uma frase na §2.2, uma linha na Tabela 1 e ajustes na Introdução, na §2.3 e na §6.5. Testadas numa cópia: compilam e cabem nas 15 + 5 páginas. **Não aplicadas**; para aplicar, rode `git apply` com o caminho deste arquivo a partir da raiz do repositório |
| `2026-10-12_roteiro_video_3min.md` | Roteiro falado de cerca de 3 min (437 palavras), com tempos e sugestão de figura para cada bloco |
| `2026-10-12_audiolivro_TCC.txt` | Texto do audiolivro: o TCC inteiro adaptado para escuta, em 11 faixas, mais uma faixa de revisão para a defesa |
| `2026-10-12_audiolivro_TCC.pdf` | O mesmo roteiro em PDF (26 páginas), para ler acompanhando o áudio: índice das faixas com duração, início no MP3 completo e página; marcadores por faixa |
| `gerar_pdf_audiolivro.py` | Refaz o PDF a partir do `.txt` com XeLaTeX e Times New Roman: `python3 03-QA/estudo/gerar_pdf_audiolivro.py`. Os tempos das faixas exigem o `imageio-ffmpeg` no `PYTHONPATH` (ver abaixo) |
| `2026-10-12_patch_ponto_e_virgula.diff` | Uma linha em `config/configuracoes.cls` para que o `;` do PDF do TCC seja copiável e pesquisável. Hoje os 122 pontos e vírgulas saem como U+037E (ponto de interrogação grego). Testado: o layout não muda. **Não aplicado** |
| `gerar_audiolivro.py` | Converte o `.txt` em MP3 com voz neural offline (Piper, voz `pt_BR-faber-medium`) |
| `audiolivro/TCC_Gabriel_Mozel_audiolivro.mp3` | O audiolivro completo (62 min), num arquivo só, com marcadores de capítulo |
| `audiolivro/faixas/*.mp3` | As mesmas 11 faixas em arquivos separados, com etiquetas de álbum |
| `audiolivro/audiolivro.m3u` | Lista de reprodução das faixas |
| `gerar_pdf_figura_modelo.py` | Refaz `0-figuras/fig15_modelo_20gl_completo.pdf` (Figura 1) a partir do SVG do Inkscape: converte os rótulos em fonte Symbol (θ, φ, ξ), que nesta máquina sairiam como letras latinas, imprime em PDF vetorial com o Chrome e recorta com o `pdfcrop`. Rode `python3 03-QA/estudo/gerar_pdf_figura_modelo.py` a partir da raiz depois de editar o SVG |
| `2026-10-14_email_convite_banca.html` | E-mail de convite para a banca (Prof. Daniel), seguindo as sugestões do DEMEC: orientador, resumo no corpo e tabela de períodos de 01 a 04/12. Abrir no navegador, copiar tudo e colar no Gmail; assunto no título da página |
| `2026-11-09_TCC_Gabriel_Mozel.docx` | O TCC em Word, versão limpa (sem riscado nem grifo), gerado do LaTeX de 09/11/2026: títulos numerados, equações nativas do Word (editáveis), figuras, tabelas, legendas, nomenclatura, referências e apêndices. Ao abrir, aceite "atualizar campos" para montar o sumário. Não tem os logotipos da capa, e as larguras das colunas das tabelas são estimadas |
| `2026-11-10_prompt_revisao_pre_orientador.md` | Instruções da revisão do TCC antes do envio ao orientador |
| `2026-11-10_revisao_pre_orientador.md` | Relatório da revisão, por ora só das Discussões e da Conclusão: 4 bloqueadores, 11 importantes e 13 menores, cada um com evidência e correção em LaTeX, mais a lista do que foi conferido |
| `2026-11-10_patch_revisao_discussao_conclusao.diff` | As correções do relatório nos capítulos 6 e 7, com `\apagado{}` (riscado) e a nova macro `\verde{}` (grifo verde). Testado numa cópia: compila e leva o corpo de 16 para 15 páginas, sem folga. **Não aplicado**; para aplicar, rode `git apply` com o caminho deste arquivo a partir da raiz do repositório |
| `2026-11-10_revisao_discussao_conclusao_marcada.pdf` | Prévia de 4 páginas dos capítulos 6 e 7 com o patch aplicado: riscado é o que sai, verde é o que entra |
| `gerar_word.py` | Refaz o .docx a partir do LaTeX atual, só com a biblioteca padrão do Python e o `make4ht` do TeX Live: `python3 03-QA/estudo/gerar_word.py` (cerca de 2 min). Precisa de uma compilação recente do PDF, de onde vêm as referências e a nomenclatura. O arquivo sai com a data do dia no nome |

## Audiolivro

### Faixas

| Faixa | Conteúdo | Duração |
|---|---|---|
| 00 | Abertura | 1,3 min |
| 01 | Resumo | 1,9 min |
| 02 a 08 | Capítulos 1 a 7, cada um com "pontos para lembrar" no fim | 3,0 / 4,9 / 11,2 / 5,4 / 11,4 / 8,3 / 3,4 min |
| 09 | Apêndices A a D | 5,0 min |
| 10 | Revisão para a defesa: números de cor e 10 perguntas prováveis com respostas tiradas do texto | 6,5 min |

### Qualidade da voz

A voz `pt_BR-faber-medium` foi escolhida por comparação. O mesmo trecho foi sintetizado pelas
três vozes brasileiras da Piper e transcrito de volta com o reconhecedor de fala Whisper. A taxa
de erro de palavras foi de 13 % para faber, 15 % para cadu e 24 % para jeff. Trechos do
audiolivro transcritos assim devolveram todos os números conferidos exatamente (3,186; 0,949;
82,5 %; 2,264 e outros).

Limites conhecidos: o "r" depois de consoante sai fraco ("trabalho" soa próximo de "tabalho",
"grade" de "gade"), e nomes em inglês como Spearman e Random Forest saem com sotaque. Falar mais
devagar quase não muda isso.

### Como o texto foi escrito para a voz

A síntese lê mal alguns formatos. Por isso o `.txt` segue estas regras, e qualquer edição deve
segui-las também:

- **Números decimais por extenso.** "3,186" seria lido "três vírgula um oito seis". O texto
  diz "três vírgula cento e oitenta e seis".
- **Unidades por extenso:** "quilômetros por hora", "hertz", "por cento", "pontos percentuais".
  "km/h" seria lido como letras.
- **Sem símbolos:** nada de R², §, travessão ou barra. Inteiros simples e anos podem ficar em
  algarismos.
- **Equações e tabelas** descritas em palavras. Números secundários foram arredondados; os
  resultados principais estão exatos.
- **Marcadores de faixa:** cada linha `[FAIXA NN | Título]` inicia uma faixa. Se usar outro
  programa de leitura (o do celular, por exemplo), apague essas linhas antes.

### Regerar o áudio depois de editar o texto

A Piper não está no `requirements.txt` do projeto e não precisa entrar lá. Para instalar
fora do `.venv`:

```bash
python3 -m pip install --target ~/.local/lib/piper-tts piper-tts imageio-ffmpeg
export PYTHONPATH=~/.local/lib/piper-tts
python3 -m piper.download_voices --data-dir ~/.local/share/piper pt_BR-faber-medium
python3 03-QA/estudo/gerar_audiolivro.py --voz ~/.local/share/piper/pt_BR-faber-medium.onnx
```

- `--ritmo 1.15` deixa a fala mais lenta (o padrão é 1,05); `--ritmo 0.95`, mais rápida.
- `--faixas 6 10` gera só as faixas 6 e 10 (útil para testar uma edição).
- O livro inteiro leva uns 5 min para ser gerado num notebook comum, sem GPU.
- A síntese é local: o texto não é enviado a nenhum serviço.

### Tamanho e git

Os MP3 somam 43 MB (48 kbit/s, mono): 21 MB do arquivo completo e 21 MB das faixas. Antes de dar commit, decida se o áudio entra
no repositório ou se fica só o `.txt` e o script, que permitem regerá-lo.
