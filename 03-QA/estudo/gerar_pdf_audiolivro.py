"""Gera o PDF do roteiro do audiolivro do TCC, para ler acompanhando o áudio.

Lê o roteiro (``2026-10-12_audiolivro_TCC.txt``), dividido em faixas por linhas
``[FAIXA NN | Título]``, monta um documento LaTeX com o mesmo texto e compila com
XeLaTeX (Times New Roman, como o TCC). O PDF sai ao lado do roteiro, com:

- índice das faixas com duração, início no MP3 completo e página;
- marcadores (bookmarks) por faixa;
- "Pontos para lembrar" em destaque e as perguntas da revisão formatadas.

Duração e início vêm dos marcadores de capítulo de
``audiolivro/TCC_Gabriel_Mozel_audiolivro.mp3`` e exigem ffmpeg (``imageio-ffmpeg``
ou o do sistema); sem ele, o índice sai sem essas colunas.

Uso:
    python gerar_pdf_audiolivro.py
"""

import argparse
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

PASTA = Path(__file__).resolve().parent
MARCADOR = re.compile(r"^\[FAIXA (\d+) \| (.+)\]\s*$")
TITULO_TCC = ("Análise de vibrações utilizando machine learning para detecção de "
              "degradação de suspensão veicular")


def ler_faixas(caminho):
    """Devolve [(numero, titulo, [paragrafos])] a partir dos marcadores de faixa."""
    faixas = []
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        m = MARCADOR.match(linha)
        if m:
            faixas.append((int(m.group(1)), m.group(2).strip(), [""]))
        elif faixas:
            pars = faixas[-1][2]
            if linha.strip():
                pars[-1] = (pars[-1] + " " + linha.strip()).strip()
            elif pars[-1]:
                pars.append("")
    return [(n, t, [p for p in ps if p]) for n, t, ps in faixas]


def tempos_dos_capitulos(mp3):
    """Lê (início, fim) em segundos de cada capítulo do MP3 completo, ou None."""
    try:
        import imageio_ffmpeg
        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not mp3.exists():
        return None
    saida = subprocess.run([ffmpeg, "-hide_banner", "-i", str(mp3)], capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"Chapter #\d+:\d+: start ([\d.]+), end ([\d.]+)", saida)]


ESCAPES = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
           "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}


def esc(texto):
    return "".join(ESCAPES.get(c, c) for c in texto)


def mmss(segundos):
    return f"{int(segundos // 60)}:{int(segundos % 60):02d}"


def minutos(segundos):
    return f"{segundos / 60:.1f}".replace(".", ",") + " min"


def nome_mp3(numero, titulo):
    base = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode()
    return f"{numero:02d}_{re.sub(r'[^A-Za-z0-9]+', '_', base).strip('_')}.mp3"


ORDINAIS = r"(Primeira|Segunda|Terceira|Quarta|Quinta|Sexta|Sétima)"


def corpo_da_faixa(paragrafos):
    """Converte os parágrafos de uma faixa em LaTeX, com o texto inalterado."""
    linhas, em_lista = [], False
    for par in paragrafos:
        if par.startswith("Agora, as perguntas") and em_lista:
            linhas.append(r"\end{itemize}")
            em_lista = False
        if em_lista:
            linhas.append(r"\item " + esc(par))
            continue
        m = re.match(r"^Pergunta: (.*?) Resposta: (.*)$", par)
        if re.match(r"^(Seção [^.]+\.|Apêndice [A-D]\.)", par) and len(par) < 110:
            linhas.append(r"\subtitulo{" + esc(par) + "}")
        elif par.startswith("Pontos para lembrar."):
            resto = par[len("Pontos para lembrar."):]
            linhas.append(r"\begin{lembrar}\textbf{Pontos para lembrar.}" + esc(resto) + r"\end{lembrar}")
        elif m:
            linhas.append(r"\begin{pergunta}\textbf{Pergunta:} " + esc(m.group(1)) +
                          r"\par\smallskip\textbf{Resposta:} " + esc(m.group(2)) + r"\end{pergunta}")
        elif re.match(ORDINAIS + ":", par):
            ordinal, resto = par.split(":", 1)
            linhas.append(r"\textbf{" + ordinal + ":}" + esc(resto))
        else:
            linhas.append(esc(par))
        if par.startswith("Primeiro, os números"):
            linhas.append(r"\begin{itemize}[leftmargin=1.4em, itemsep=1pt, topsep=2pt]")
            em_lista = True
    if em_lista:
        linhas.append(r"\end{itemize}")
    return "\n\n".join(linhas)


PREAMBULO = r"""\documentclass[11pt,a4paper]{article}
\usepackage[no-math]{fontspec}
\setmainfont{Times New Roman}
\usepackage[brazilian]{babel}
\usepackage[a4paper,top=2.6cm,bottom=2.4cm,left=2.8cm,right=2.8cm,headheight=14pt]{geometry}
\usepackage[protrusion=true,expansion=false]{microtype}
\usepackage{xcolor,setspace,booktabs,array,enumitem,fancyhdr,lastpage}
\usepackage{tcolorbox}
\tcbuselibrary{breakable}
\usepackage[hyphens]{url}
\expandafter\def\expandafter\UrlBreaks\expandafter{\UrlBreaks\do\_}
\usepackage[hidelinks,bookmarksopen=true]{hyperref}
\definecolor{destaque}{HTML}{1F5F8B}
\definecolor{fundo}{HTML}{E3EEF6}
\definecolor{fundoqa}{HTML}{F0EEE8}
\definecolor{cinza}{HTML}{5F5D57}
\hypersetup{pdftitle={Audiolivro de estudo do TCC: roteiro},
  pdfauthor={Gabriel Silva Mozel},
  pdfsubject={Roteiro do audiolivro de estudo do TCC},
  pdflang={pt-BR}}
\setstretch{1.2}
\frenchspacing
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.6em plus 0.15em}
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\small\color{cinza}Audiolivro de estudo do TCC}
\fancyhead[R]{\small\color{cinza}\rightmark}
\fancyfoot[C]{\small\color{cinza}\thepage\ de \pageref{LastPage}}
\fancypagestyle{capa}{\fancyhf{}\renewcommand{\headrulewidth}{0pt}%
  \fancyfoot[C]{\small\color{cinza}\thepage\ de \pageref{LastPage}}}
\newcommand{\faixa}[3]{\clearpage\phantomsection\pdfbookmark[0]{#1 · #2}{faixa#1}\label{faixa#1}%
  \markright{#2}{\color{destaque}\Large\bfseries #2\par}\vspace{0.15em}%
  {\raggedright\small\color{cinza}#3\par}\vspace{0.7em}}
\newcommand{\subtitulo}[1]{\par\vspace{0.5em}{\bfseries\color{destaque}#1\par}\nopagebreak}
\newtcolorbox{lembrar}{colback=fundo,colframe=destaque,boxrule=0pt,leftrule=3pt,arc=1pt,
  breakable,left=8pt,right=8pt,top=6pt,bottom=6pt,before skip=0.8em,after skip=0.8em}
\newtcolorbox{pergunta}{colback=fundoqa,colframe=fundoqa,boxrule=0pt,arc=1pt,breakable,
  left=8pt,right=8pt,top=5pt,bottom=5pt,before skip=0.5em,after skip=0.5em}
% Grava o texto original no PDF: sem isso, a Times New Roman faz o ';' sair como U+037E
% (ponto de interrogação grego) e o '·' como U+2219 ao copiar ou buscar no PDF
\XeTeXgenerateactualtext=1
\begin{document}
"""


def montar_latex(faixas, tempos):
    com_tempo = tempos is not None and len(tempos) == len(faixas)
    partes = [PREAMBULO, r"\thispagestyle{capa}",
              r"{\color{cinza}\small\bfseries AUDIOLIVRO DE ESTUDO\par}\vspace{0.5em}",
              r"{\LARGE\bfseries\raggedright " + esc(TITULO_TCC) + r"\par}\vspace{0.8em}",
              r"Gabriel Silva Mozel\\Orientador: professor Herbert Martins Gomes\\"
              r"Universidade Federal do Rio Grande do Sul, Engenharia Mecânica, outubro de 2026\par",
              r"\vspace{0.6em}\begin{lembrar}\textbf{Como usar.} Este é o roteiro do audiolivro: o mesmo "
              r"texto que a voz lê, faixa por faixa, para acompanhar a leitura enquanto ouve. Como foi "
              r"escrito para a síntese de voz, os números aparecem por extenso, e alguns valores "
              r"secundários estão arredondados; os valores exatos estão no TCC. O áudio está em "
              r"\path{audiolivro/}: o arquivo completo, com marcadores de capítulo, e as faixas "
              r"separadas em \path{audiolivro/faixas/}.\end{lembrar}",
              r"\vspace{0.4em}{\bfseries\color{destaque}Faixas\par}\smallskip"]
    if com_tempo:
        partes.append(r"\begin{tabular}{@{}l p{8.1cm} r r r@{}}\toprule "
                      r"Faixa & Conteúdo & Duração & Início & Página\\\midrule")
    else:
        partes.append(r"\begin{tabular}{@{}l p{10.8cm} r@{}}\toprule Faixa & Conteúdo & Página\\\midrule")
    for i, (numero, titulo, _) in enumerate(faixas):
        ref = f"faixa{numero:02d}"
        linha = f"{numero:02d} & \\hyperref[{ref}]{{{esc(titulo)}}}"
        if com_tempo:
            ini, fim = tempos[i]
            linha += f" & {minutos(fim - ini)} & {mmss(ini)}"
        partes.append(linha + f" & \\pageref{{{ref}}}\\\\")
    if com_tempo:
        partes.append(r"\midrule & Total & " + minutos(tempos[-1][1]) + r" & & \\")
    partes.append(r"\bottomrule\end{tabular}\par")
    if com_tempo:
        partes.append(r"{\small\color{cinza}Início: posição da faixa no arquivo completo "
                      r"(\path{TCC_Gabriel_Mozel_audiolivro.mp3}).\par}")
    for i, (numero, titulo, paragrafos) in enumerate(faixas):
        meta = f"Faixa {numero:02d} · arquivo \\path{{faixas/{nome_mp3(numero, titulo)}}}"
        if com_tempo:
            ini, fim = tempos[i]
            meta += f" · {minutos(fim - ini)} · começa em {mmss(ini)} no arquivo completo"
        partes.append(f"\\faixa{{{numero:02d}}}{{{esc(titulo)}}}{{{meta}}}")
        partes.append(corpo_da_faixa(paragrafos))
    partes.append(r"\end{document}")
    return "\n".join(partes) + "\n"


def achar_latexmk():
    exe = shutil.which("latexmk")
    if exe:
        return exe
    for candidato in sorted(Path.home().glob("texlive/*/bin/x86_64-linux/latexmk"), reverse=True):
        return str(candidato)
    raise SystemExit("latexmk não encontrado: ponha o TeX Live no PATH")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--texto", type=Path, default=PASTA / "2026-10-12_audiolivro_TCC.txt")
    ap.add_argument("--mp3", type=Path, default=PASTA / "audiolivro" / "TCC_Gabriel_Mozel_audiolivro.mp3")
    ap.add_argument("--saida", type=Path, help="PDF de saída (padrão: o nome do roteiro, com .pdf)")
    args = ap.parse_args()
    saida = args.saida or args.texto.with_suffix(".pdf")

    faixas = ler_faixas(args.texto)
    tempos = tempos_dos_capitulos(args.mp3)
    if tempos is not None and len(tempos) != len(faixas):
        print(f"aviso: {len(tempos)} capítulos no MP3 e {len(faixas)} faixas no texto; índice sem tempos")
    latexmk = achar_latexmk()
    with tempfile.TemporaryDirectory() as tmp:
        tex = Path(tmp) / "roteiro.tex"
        tex.write_text(montar_latex(faixas, tempos), encoding="utf-8")
        # xelatex precisa estar no PATH ao lado do latexmk
        env = {**os.environ, "PATH": str(Path(latexmk).parent) + os.pathsep + os.environ.get("PATH", "")}
        r = subprocess.run([latexmk, "-xelatex", "-interaction=nonstopmode", "-halt-on-error", tex.name],
                           cwd=tmp, capture_output=True, text=True, env=env)
        log = (Path(tmp) / "roteiro.log")
        if r.returncode != 0 or not (Path(tmp) / "roteiro.pdf").exists():
            print(log.read_text(errors="replace")[-3000:] if log.exists() else r.stdout[-3000:])
            raise SystemExit("falha ao compilar o PDF")
        avisos = log.read_text(errors="replace")
        print(f"avisos: {avisos.count('Overfull')} linhas estourando a margem, "
              f"{len(re.findall(r'Reference .* undefined', avisos))} referências indefinidas")
        shutil.copy(Path(tmp) / "roteiro.pdf", saida)
    print(f"PDF: {saida}")


if __name__ == "__main__":
    main()
