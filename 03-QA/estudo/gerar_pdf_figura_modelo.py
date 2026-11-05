"""Converte o desenho do modelo de 20 GL (SVG do Inkscape) no PDF vetorial da Figura 1.

O SVG foi salvo numa máquina com as fontes Symbol e Cambria Math. Nesta máquina não há
Inkscape nem a fonte Symbol, e os rótulos em Symbol (letras latinas na codificação
Adobe Symbol) sairiam como "q", "j" e "x" em vez de θ, φ e ξ. O script:

- troca o texto cuja fonte efetiva é Symbol pelo grego Unicode em Times New Roman;
- imprime a página A4 do SVG em PDF com o Chrome headless (texto e traços vetoriais);
- recorta o PDF ao desenho com o pdfcrop do TeX Live.

O SVG original não é alterado; o arquivo intermediário fica numa pasta temporária.

Uso (a partir da raiz do repositório):
    python3 03-QA/estudo/gerar_pdf_figura_modelo.py
"""

import argparse
import os
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
FIGURAS = RAIZ / "01-Documentacao" / "LaTeX" / "0-figuras"
SVG_PADRAO = FIGURAS / "Drawing vehicle 8 DOF + Driver 12 DOF.svg"
PDF_PADRAO = FIGURAS / "fig15_modelo_20gl_completo.pdf"
TEXLIVE_BIN = Path.home() / "texlive" / "2026" / "bin" / "x86_64-linux"

NS = "{http://www.w3.org/2000/svg}"
# Codificação Adobe Symbol -> grego. "j" é o phi de traço reto (U+03D5) no Symbol, mas a
# Times New Roman só tem U+03C6; usá-lo evita que o Chrome caia numa fonte sem serifa.
SYMBOL = dict(zip("abgdezhqiklmnxoprstufcywjvJ" "ABGDEZHQIKLMNXOPRSTUFCYW",
                  "αβγδεζηθικλμνξοπρστυφχψωφϖϑ" "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"))
PAGINA_HTML = """<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: 210mm 297mm; margin: 0 }} html, body {{ margin: 0; padding: 0 }}
img {{ display: block; width: 210mm; height: 297mm }}
</style></head><body><img src="{svg}"></body></html>
"""


def familia(el):
    m = re.search(r"font-family:([^;]+)", el.get("style", "") or "")
    return m.group(1) if m else el.get("font-family")


def trocar_symbol(origem, destino):
    """Grava em destino o SVG com os textos em Symbol convertidos; devolve as trocas."""
    for prefixo, uri in [("", "http://www.w3.org/2000/svg"),
                         ("xlink", "http://www.w3.org/1999/xlink"),
                         ("inkscape", "http://www.inkscape.org/namespaces/inkscape"),
                         ("sodipodi", "http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd")]:
        ET.register_namespace(prefixo, uri)
    arvore = ET.parse(origem)
    trocas = []

    def percorrer(el, herdada):
        fam = familia(el) or herdada
        if (el.tag in (NS + "text", NS + "tspan") and fam and fam.strip("'\" ") == "Symbol"
                and el.text and el.text.strip()):
            antigo = el.text
            el.text = "".join(SYMBOL.get(c, c) for c in antigo)
            estilo = el.get("style", "") or ""
            if "font-family" in estilo:
                estilo = re.sub(r"font-family:[^;]+", "font-family:'Times New Roman'", estilo)
            else:
                estilo += ";font-family:'Times New Roman'"
            el.set("style", estilo.lstrip(";"))
            trocas.append(f"{antigo}->{el.text}")
        for filho in el:
            percorrer(filho, fam)

    percorrer(arvore.getroot(), None)
    arvore.write(destino, encoding="utf-8", xml_declaration=True)
    return trocas


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--svg", type=Path, default=SVG_PADRAO)
    ap.add_argument("--saida", type=Path, default=PDF_PADRAO)
    ap.add_argument("--margem", default="3", help="margem do recorte em pt (pdfcrop)")
    args = ap.parse_args()

    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        raise SystemExit("Chrome/Chromium não encontrado.")
    env = dict(os.environ, PATH=f"{TEXLIVE_BIN}{os.pathsep}{os.environ.get('PATH', '')}")

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        trocas = trocar_symbol(args.svg, tmp / "modelo.svg")
        (tmp / "pagina.html").write_text(PAGINA_HTML.format(svg="modelo.svg"), encoding="utf-8")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
                        "--no-pdf-header-footer", f"--print-to-pdf={tmp / 'pagina.pdf'}",
                        (tmp / "pagina.html").as_uri()],
                       check=True, capture_output=True, timeout=120)
        subprocess.run(["pdfcrop", "--margins", args.margem, str(tmp / "pagina.pdf"),
                        str(args.saida)], check=True, capture_output=True, env=env)

    print(f"{len(trocas)} textos em Symbol convertidos: {', '.join(trocas)}")
    print(f"PDF gravado em {args.saida}")


if __name__ == "__main__":
    main()
