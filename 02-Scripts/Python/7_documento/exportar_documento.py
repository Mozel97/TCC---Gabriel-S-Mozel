"""
=============================================================================
EXPORTACAO DO RELATORIO EM PDF E DOCX
=============================================================================
Gera as duas versoes a partir do mesmo HTML publicado como artefato.

    PDF  — Google Chrome em modo headless, com folha de estilo de impressao
           em A4 e as margens da norma (3 cm superior e esquerda, 2 cm nas
           demais). Mantem as equacoes, as figuras e o layout.
    DOCX — pandoc. As equacoes em SVG do MathJax nao sobrevivem a conversao,
           entao sao substituidas pelo LaTeX de origem entre delimitadores,
           que o Word converte em equacao nativa ao abrir.

Nao ha LaTeX instalado nesta maquina, e nao ha privilegio para instalar. O PDF
sai do HTML, nao de uma compilacao .tex. Para o PDF pelo LaTeX e preciso
compilar `01-Documentacao/Versoes-anteriores/2026-09_latex_v1/main.tex` numa maquina com TeX Live, depois de portar as
alteracoes que hoje existem so no HTML.

Uso:  python exportar_documento.py [entrada.html] [pasta_saida]
=============================================================================
"""
import base64
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
ENTRADA = Path(sys.argv[1]) if len(sys.argv) > 1 else \
    C.VERSOES / "2026-09-15_relatorio_85_paginas" / "TCC_artefato_revisado.html"
SAIDA = Path(sys.argv[2]) if len(sys.argv) > 2 else C.VERSOES / "2026-09-15_relatorio_85_paginas"
NOME = "TCC_Gabriel_Mozel"

CHROME = shutil.which("google-chrome") or shutil.which("chromium")

# margens da norma: 3 cm superior e esquerda, 2 cm inferior e direita
CSS_IMPRESSAO = """
<style id="css-impressao">
@page { size: A4; margin: 3cm 2cm 2cm 3cm; }
@media print {
  body { background: #fff !important; color: #111 !important; font-size: 11pt; }
  .shell { display: block !important; max-width: none !important; padding: 0 !important; }
  nav, .versao, .estado, .aviso { display: none !important; }
  main { padding: 0 !important; }
  h2 { page-break-after: avoid; page-break-before: auto; }
  h3, h4 { page-break-after: avoid; }
  figure, table, .eq { page-break-inside: avoid; }
  .figura img { max-width: 100% !important; }
  .tab-wrap { overflow: visible !important; border: none !important; }
  table { font-size: 9pt; }
  .refs li, .lista div, .excluidos div { page-break-inside: avoid; }
  a { color: inherit !important; text-decoration: none !important; }
  .capa { page-break-after: always; }
  .pretexto { page-break-after: always; }
  section[id^="sec-"] { page-break-before: always; }
  section.apendice { page-break-before: always; }
}
</style>
"""


def preparar_para_pdf(html: str) -> str:
    """Força o tema claro e injeta a folha de impressão."""
    html = html.replace("<title>", '<meta name="color-scheme" content="light">\n<title>', 1)
    return CSS_IMPRESSAO + '<style>:root{color-scheme:light}</style>\n' + html


def gerar_pdf(html: str, destino: Path):
    if not CHROME:
        print("  [pulado] PDF — nenhum navegador encontrado")
        return None
    with tempfile.TemporaryDirectory() as tmp:
        fonte = Path(tmp) / "doc.html"
        fonte.write_text(preparar_para_pdf(html), encoding="utf-8")
        perfil = Path(tmp) / "perfil"
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
               f"--user-data-dir={perfil}",
               "--no-pdf-header-footer", "--print-to-pdf-no-header",
               "--virtual-time-budget=30000",
               f"--print-to-pdf={destino}", fonte.as_uri()]
        r = subprocess.run(cmd, capture_output=True, timeout=300)
        if not destino.exists():
            print("  [falhou] PDF:", r.stderr.decode()[-400:])
            return None
    return destino


def preparar_para_docx(html: str) -> str:
    """As equações do MathJax são SVG e não sobrevivem à conversão. O LaTeX de
    origem está no atributo `data-tex` ou no texto entre \\[ \\]; recupera-se
    ele e entrega-se ao pandoc como equação, que o Word abre nativamente."""
    # remove o blob do MathJax e o CSS, que só atrapalham a conversão
    html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.S)
    html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.S)
    # as equações ainda estão como \[ ... \] no HTML de origem
    html = re.sub(r'<div class="eq-m">\s*\\\[(.+?)\\\]\s*</div>',
                  lambda m: f"<p>$${m.group(1).strip()}$$</p>", html, flags=re.S)
    html = re.sub(r'<div class="eq-n">\((\d+)\)</div>',
                  lambda m: f"<p>({m.group(1)})</p>", html)
    # navegação e barras de estado não fazem sentido em documento.
    # Cada padrão remove o elemento inteiro, casando a tag de fechamento certa.
    html = re.sub(r"<nav\b.*?</nav>", "", html, flags=re.S)
    for cls in ("versao", "estado", "aviso"):
        html = re.sub(rf'<div[^>]*\bclass="[^"]*\b{cls}\b[^"]*"[^>]*>.*?</div>',
                      "", html, flags=re.S)
        html = re.sub(rf'<p[^>]*\bclass="[^"]*\b{cls}\b[^"]*"[^>]*>.*?</p>',
                      "", html, flags=re.S)
    return html


def gerar_docx(html: str, destino: Path):
    import pypandoc
    with tempfile.TemporaryDirectory() as tmp:
        fonte = Path(tmp) / "doc.html"
        fonte.write_text(preparar_para_docx(html), encoding="utf-8")
        # `tex_math_dollars` faz o pandoc ler $...$ e $$...$$ como matemática
        # e gravá-la como equação nativa do Word (OMML), não como texto.
        pypandoc.convert_file(
            str(fonte), "docx", format="html+tex_math_dollars",
            outputfile=str(destino),
            extra_args=["--standalone", "--wrap=none",
                        "-M", "lang=pt-BR",
                        "-M", "title=Detecção de Degradação de Suspensão Veicular por Vibração",
                        "-M", "author=Gabriel S. Mozel"])
    return destino if destino.exists() else None


def main():
    if not ENTRADA.exists():
        raise SystemExit(f"não encontrei {ENTRADA}")
    html = ENTRADA.read_text(encoding="utf-8")
    SAIDA.mkdir(parents=True, exist_ok=True)
    print(f"origem: {ENTRADA.name}  ({len(html)/1024/1024:.1f} MB)\n")

    pdf = gerar_pdf(html, SAIDA / f"{NOME}.pdf")
    if pdf:
        print(f"  PDF  -> {pdf}  ({pdf.stat().st_size/1024/1024:.1f} MB)")
    docx = gerar_docx(html, SAIDA / f"{NOME}.docx")
    if docx:
        print(f"  DOCX -> {docx}  ({docx.stat().st_size/1024/1024:.1f} MB)")


if __name__ == "__main__":
    main()
