"""Gera a versão em Word (.docx) do TCC a partir do LaTeX.

Nesta máquina não há pandoc, LibreOffice nem biblioteca de .docx, então o script faz o
caminho inteiro só com a biblioteca padrão do Python:

1. copia 01-Documentacao/LaTeX para uma pasta temporária, troca \\revisaotrue por
   \\revisaofalse (versão limpa: sem o texto riscado e sem o grifo amarelo) e roda o
   make4ht. Ele compila o documento com o próprio TeX e devolve um HTML com numeração,
   citações, referências e equações (em MathML) já resolvidas;
2. lê esse HTML e escreve o .docx diretamente (um .docx é um ZIP de arquivos XML),
   convertendo o MathML em equações nativas do Word (OMML), editáveis.

Sai igual ao PDF: texto, títulos numerados, figuras, tabelas, equações numeradas,
legendas, nomenclatura, referências e apêndices, em Times New Roman 12, espaçamento
simples, A4 com margens de 3 e 2 cm, páginas romanas no pré-texto e arábicas no texto.
Sai diferente: o sumário é um campo do Word (o Word pergunta se atualiza ao abrir), a
capa não tem os logotipos e as larguras das colunas das tabelas são estimadas.

Uso (a partir da raiz do repositório):
    python3 03-QA/estudo/gerar_word.py
Requer uma compilação recente do PDF (01-Documentacao/LaTeX/build/main.bbl, .gls, .acr,
.sls e .aux), de onde vêm as referências, a nomenclatura e o número de páginas.
"""

import argparse
import datetime
import html.parser
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata
import xml.dom.minidom
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parents[2]
LATEX = RAIZ / "01-Documentacao" / "LaTeX"
PASTA = Path(__file__).resolve().parent
TEXLIVE_BIN = Path.home() / "texlive" / "2026" / "bin" / "x86_64-linux"

LARGURA_CM = 16.0          # A4 menos as margens de 3 cm e 2 cm
LARGURA_PX = 455           # largura em pixels que o make4ht atribui a \textwidth nas imagens
EMU_CM = 360000            # unidades de desenho do Word por centímetro
TW_CM = 567                # twips por centímetro
LARGURA_TW = round(LARGURA_CM * TW_CM)

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"')
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


# =============================================================================
# 1. LaTeX -> HTML com o make4ht
# =============================================================================
def gerar_html(pasta):
    """Copia o LaTeX para `pasta`, passa para a versão limpa e roda o make4ht."""
    for nome in ("main.tex", "dados.tex", "0-figuras", "1-pre-texto", "2-capitulos",
                 "3-pos-texto", "config"):
        origem = LATEX / nome
        if origem.is_dir():
            shutil.copytree(origem, pasta / nome)
        else:
            shutil.copy2(origem, pasta / nome)
    for ext in ("bbl", "gls", "acr", "sls"):              # referências e nomenclatura prontas
        shutil.copy2(LATEX / "build" / f"main.{ext}", pasta)
    main = pasta / "main.tex"
    texto = re.sub(r"(\\newif\\ifrevisao\s*)\\revisaotrue", r"\1\\revisaofalse",
                   main.read_text(encoding="utf-8"))
    if not re.search(r"\\newif\\ifrevisao\s*\\revisaofalse", texto):
        sys.exit("main.tex: não encontrei a linha \\newif\\ifrevisao")
    main.write_text(texto, encoding="utf-8")
    ambiente = dict(os.environ, PATH=f"{TEXLIVE_BIN}{os.pathsep}{os.environ['PATH']}")
    print("make4ht: compilando o HTML (1 a 3 min)...")
    r = subprocess.run(["make4ht", "-x", "-u", "main.tex", "mathml"], cwd=pasta,
                       env=ambiente, capture_output=True, text=True)
    if not (pasta / "main.html").exists():
        sys.exit("make4ht falhou:\n" + r.stdout[-3000:] + r.stderr[-3000:])


def ultima_pagina():
    """Última página do PDF, que o make4ht não sabe calcular (a referência diz 'N p.')."""
    aux = (LATEX / "build" / "main.aux").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\\newlabel\{LastPage\}\{\{[^}]*\}\{(\d+)\}", aux)
    return m.group(1) if m else None


# =============================================================================
# 2. Leitura do HTML numa árvore simples
# =============================================================================
VAZIOS = {"img", "br", "col", "meta", "link", "hr", "input", "mspace"}
BLOCOS = {"p", "div", "table", "figure", "figcaption", "ol", "ul", "dl", "section",
          "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "center"}


class No:
    def __init__(self, tag, attrs):
        self.tag, self.attrs, self.filhos = tag, dict(attrs), []

    @property
    def classe(self):
        return self.attrs.get("class") or ""


class Leitor(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.raiz = No("raiz", {})
        self.pilha = [self.raiz]

    def handle_starttag(self, tag, attrs):
        no = No(tag, attrs)
        self.pilha[-1].filhos.append(no)
        if tag not in VAZIOS:
            self.pilha.append(no)

    def handle_startendtag(self, tag, attrs):
        self.pilha[-1].filhos.append(No(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.pilha) - 1, 0, -1):     # fecha até a abertura correspondente
            if self.pilha[i].tag == tag:
                del self.pilha[i:]
                return

    def handle_data(self, data):
        self.pilha[-1].filhos.append(data)


def elementos(no):
    return [f for f in no.filhos if isinstance(f, No)]


def texto(no):
    if isinstance(no, str):
        return no
    return "".join(texto(f) for f in no.filhos)


def descendentes(no, tag):
    for f in elementos(no):
        if f.tag == tag:
            yield f
        yield from descendentes(f, tag)


def tem_conteudo(no):
    return bool(texto(no).strip()) or any(True for _ in descendentes(no, "img")) \
        or any(True for _ in descendentes(no, "math"))


# =============================================================================
# 3. MathML -> OMML (equações nativas do Word)
# =============================================================================
NARY = set("∑∏∐∫∬∭∮⋃⋂⋁⋀")
ACENTOS = {"¨": "\u0308", "˙": "\u0307", "^": "\u0302", "ˆ": "\u0302", "~": "\u0303",
           "˜": "\u0303", "→": "\u20d7", "´": "\u0301", "`": "\u0300", "ˇ": "\u030c",
           "˘": "\u0306", "\u0302": "\u0302", "\u0303": "\u0303", "\u0307": "\u0307",
           "\u0308": "\u0308"}
BARRAS = {"¯", "‾", "―", "_", "\u0305"}
INVISIVEIS = re.compile("[\u2061\u2062\u2063\u2064\u200b\ufe00-\ufe0f]")
VARIANTE = {"normal": "p", "bold": "b", "bold-italic": "bi", "italic": None}
ABRE, FECHA = "([{⟨|‖", ")]}⟩|‖"


def limpar(s):
    return INVISIVEIS.sub("", s).strip()


def alfanumerico(ch):
    """Letra matemática Unicode (𝑐, 𝐱, 𝜷...) -> (letra comum, estilo OMML)."""
    if ch == "ℎ":
        return "h", "i"
    try:
        nome = unicodedata.name(ch)
    except ValueError:
        return ch, None
    m = re.match(r"MATHEMATICAL (BOLD ITALIC|BOLD|ITALIC|SANS-SERIF BOLD ITALIC|"
                 r"SANS-SERIF BOLD|SANS-SERIF ITALIC|SANS-SERIF) (SMALL|CAPITAL) (\w+)$", nome)
    if not m:
        return ch, None
    variante, caixa, letra = m.groups()
    try:
        if len(letra) == 1:
            base = unicodedata.lookup(f"LATIN {caixa} LETTER {letra}")
        else:
            base = unicodedata.lookup(f"GREEK {caixa} LETTER {letra}")
    except KeyError:
        return ch, None
    estilo = {"ITALIC": "i", "BOLD": "b", "BOLD ITALIC": "bi"}.get(variante, "p")
    return base, estilo


class Omml:
    """Converte uma árvore MathML do make4ht em OMML."""

    def __init__(self, tamanho=None):
        self.tamanho = tamanho                      # meio-pontos, para equações em tabelas

    def r(self, t, sty=None, normal=False):
        if not t:
            return ""
        mpr = "<m:rPr><m:nor/></m:rPr>" if normal else \
            (f'<m:rPr><m:sty m:val="{sty}"/></m:rPr>' if sty else "")
        fonte = "Times New Roman" if normal else "Cambria Math"
        tam = f'<w:sz w:val="{self.tamanho}"/><w:szCs w:val="{self.tamanho}"/>' if self.tamanho else ""
        return (f'<m:r>{mpr}<w:rPr><w:rFonts w:ascii="{fonte}" w:hAnsi="{fonte}"/>{tam}</w:rPr>'
                f'<m:t xml:space="preserve">{escape(t)}</m:t></m:r>')

    def token(self, no):
        bruto = INVISIVEIS.sub("", texto(no))
        s = bruto.strip()
        if not s:
            return ""
        if no.tag == "mtext":
            return self.r(re.sub(r"\s+", " ", bruto), normal=True)
        if no.tag == "mn":
            return self.r(s, sty="p")
        if no.tag == "mo":
            return self.r(s)
        # mi: separa os trechos por estilo (itálico, negrito...) e devolve letras comuns
        grupos = []
        for ch in s:
            base, estilo = alfanumerico(ch)
            if grupos and grupos[-1][1] == estilo:
                grupos[-1][0] += base
            else:
                grupos.append([base, estilo])
        variante = no.attrs.get("mathvariant")
        saida = ""
        for base, estilo in grupos:
            if variante in VARIANTE:
                sty = VARIANTE[variante]
            elif "loglike" in no.classe or "qopname" in no.classe:
                sty = "p"
            elif estilo == "i":
                sty = None                                  # itálico é o padrão do Word
            elif estilo:
                sty = estilo
            else:                                           # 'nom', 'roda': texto reto
                sty = "p" if len(s) > 1 and base.isascii() else None
            saida += self.r(base, sty=sty)
        return saida

    def base_nary(self, no):
        if not isinstance(no, No):
            return None
        if no.tag in ("mo", "mtext"):                     # dentro de frações o ∑ vem em mtext
            s = limpar(texto(no))
            return s if s in NARY else None
        if no.tag in ("munderover", "munder", "mover", "msubsup", "msub", "msup"):
            f = elementos(no)
            if f:
                b = f[0]
                if b.tag == "mrow" and len(elementos(b)) == 1:
                    b = elementos(b)[0]
                if b.tag in ("mo", "mtext") and limpar(texto(b)) in NARY:
                    return limpar(texto(b))
        return None

    def nary(self, no, resto):
        simbolo = self.base_nary(no)
        f = elementos(no)
        sub = sup = None
        if no.tag in ("munderover", "msubsup") and len(f) >= 3:
            sub, sup = f[1], f[2]
        elif no.tag in ("munder", "msub") and len(f) >= 2:
            sub = f[1]
        elif no.tag in ("mover", "msup") and len(f) >= 2:
            sup = f[1]
        local = "subSup" if simbolo in "∫∬∭∮" else "undOvr"
        pr = (f'<m:naryPr><m:chr m:val="{simbolo}"/><m:limLoc m:val="{local}"/>'
              + ('<m:subHide m:val="1"/>' if sub is None else "")
              + ('<m:supHide m:val="1"/>' if sup is None else "") + "</m:naryPr>")
        return (f"<m:nary>{pr}<m:sub>{self.conv(sub) if sub is not None else ''}</m:sub>"
                f"<m:sup>{self.conv(sup) if sup is not None else ''}</m:sup>"
                f"<m:e>{self.seq(resto)}</m:e></m:nary>")

    def delimitador(self, no, conjunto):
        if not (isinstance(no, No) and no.tag == "mo"):
            return None
        if no.attrs.get("stretchy") != "true" and no.attrs.get("fence") != "true":
            return None
        s = limpar(texto(no))
        return s if s and s in conjunto else None

    def seq(self, nos):
        itens = [n for n in nos if isinstance(n, No) or limpar(n)]
        if len(itens) >= 2:
            a, f = self.delimitador(itens[0], ABRE), self.delimitador(itens[-1], FECHA)
            if a and f:
                return (f'<m:d><m:dPr><m:begChr m:val="{escape(a)}"/><m:endChr m:val="{escape(f)}"/>'
                        f"</m:dPr><m:e>{self.seq(itens[1:-1])}</m:e></m:d>")
        saida = []
        for i, n in enumerate(itens):
            if self.base_nary(n):                          # o somatório abrange o que vem depois
                saida.append(self.nary(n, itens[i + 1:]))
                break
            saida.append(self.conv(n))
        return "".join(saida)

    def conv(self, no):
        if isinstance(no, str):
            return self.r(limpar(no))
        t, f = no.tag, elementos(no)
        if t in ("mi", "mn", "mo", "mtext", "ms"):
            return self.token(no)
        if t == "mspace":
            m = re.match(r"([\d.]+)em", no.attrs.get("width", ""))
            em = float(m.group(1)) if m else 0.25
            return self.r("\u2003" * round(em) if em >= 1 else "\u2009", normal=True)
        if t == "msub" and len(f) >= 2:
            return f"<m:sSub><m:e>{self.conv(f[0])}</m:e><m:sub>{self.conv(f[1])}</m:sub></m:sSub>"
        if t == "msup" and len(f) >= 2:
            return f"<m:sSup><m:e>{self.conv(f[0])}</m:e><m:sup>{self.conv(f[1])}</m:sup></m:sSup>"
        if t == "msubsup" and len(f) >= 3:
            return (f"<m:sSubSup><m:e>{self.conv(f[0])}</m:e><m:sub>{self.conv(f[1])}</m:sub>"
                    f"<m:sup>{self.conv(f[2])}</m:sup></m:sSubSup>")
        if t == "mfrac" and len(f) >= 2:
            return f"<m:f><m:num>{self.conv(f[0])}</m:num><m:den>{self.conv(f[1])}</m:den></m:f>"
        if t == "msqrt":
            return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{self.seq(no.filhos)}</m:e></m:rad>'
        if t == "mroot" and len(f) >= 2:
            return f"<m:rad><m:deg>{self.conv(f[1])}</m:deg><m:e>{self.conv(f[0])}</m:e></m:rad>"
        if t == "mover" and len(f) >= 2:
            marca = limpar(texto(f[1]))
            if marca in BARRAS:
                return f'<m:bar><m:barPr><m:pos m:val="top"/></m:barPr><m:e>{self.conv(f[0])}</m:e></m:bar>'
            if no.attrs.get("accent") == "true" or f[1].attrs.get("accent") == "true" or marca in ACENTOS:
                return (f'<m:acc><m:accPr><m:chr m:val="{escape(ACENTOS.get(marca, marca))}"/></m:accPr>'
                        f"<m:e>{self.conv(f[0])}</m:e></m:acc>")
            return f"<m:limUpp><m:e>{self.conv(f[0])}</m:e><m:lim>{self.conv(f[1])}</m:lim></m:limUpp>"
        if t == "munder" and len(f) >= 2:
            return f"<m:limLow><m:e>{self.conv(f[0])}</m:e><m:lim>{self.conv(f[1])}</m:lim></m:limLow>"
        if t == "munderover" and len(f) >= 3:
            baixo = f"<m:limLow><m:e>{self.conv(f[0])}</m:e><m:lim>{self.conv(f[1])}</m:lim></m:limLow>"
            return f"<m:limUpp><m:e>{baixo}</m:e><m:lim>{self.conv(f[2])}</m:lim></m:limUpp>"
        if t == "mtable":
            linhas = "".join(
                "<m:mr>" + "".join(f"<m:e>{self.seq(td.filhos)}</m:e>" for td in elementos(tr)
                                   if td.tag == "mtd") + "</m:mr>"
                for tr in f if tr.tag in ("mtr", "mlabeledtr"))
            return f"<m:m>{linhas}</m:m>"
        return self.seq(no.filhos)                         # math, mrow, mstyle, mpadded...


# =============================================================================
# 4. Escrita do .docx
# =============================================================================
def ppr(estilo=None, keep=False, quebra=False, num=None, antes=None, depois=None,
        recuo1=None, recuo_esq=None, jc=None, sect=None):
    """Propriedades de parágrafo, na ordem exigida pelo esquema do Word."""
    x = []
    if estilo:
        x.append(f'<w:pStyle w:val="{estilo}"/>')
    if keep:
        x.append("<w:keepNext/>")
    if quebra:
        x.append("<w:pageBreakBefore/>")
    if num is not None:
        x.append(f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num}"/></w:numPr>')
    if antes is not None or depois is not None:
        x.append("<w:spacing" + (f' w:before="{antes}"' if antes is not None else "")
                 + (f' w:after="{depois}"' if depois is not None else "") + "/>")
    if recuo1 is not None or recuo_esq is not None:
        x.append("<w:ind" + (f' w:left="{recuo_esq}"' if recuo_esq is not None else "")
                 + (f' w:firstLine="{recuo1}"' if recuo1 is not None else "") + "/>")
    if jc:
        x.append(f'<w:jc w:val="{jc}"/>')
    if sect:
        x.append(sect)
    return "<w:pPr>" + "".join(x) + "</w:pPr>" if x else ""


def run(t, fmt=None):
    fmt = fmt or {}
    rpr = []
    if fmt.get("b"):
        rpr.append("<w:b/><w:bCs/>")
    if fmt.get("i"):
        rpr.append("<w:i/><w:iCs/>")
    if fmt.get("sz"):
        rpr.append(f'<w:sz w:val="{fmt["sz"]}"/><w:szCs w:val="{fmt["sz"]}"/>')
    if fmt.get("va"):
        rpr.append(f'<w:vertAlign w:val="{fmt["va"]}"/>')
    r = "<w:rPr>" + "".join(rpr) + "</w:rPr>" if rpr else ""
    return f'<w:r>{r}<w:t xml:space="preserve">{escape(t)}</w:t></w:r>'


def campo(instrucao, provisorio):
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:instrText xml:space="preserve"> {instrucao} </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            f"{run(provisorio)}"
            '<w:r><w:fldChar w:fldCharType="end"/></w:r>')


ITALICO = re.compile(r"lmri|lmsl|italic|lmssi")
LEGENDA = re.compile(r"^(Figura|Tabela|Quadro|Gráfico)\s+([A-Z]?\.?\d+):\s*")


class Documento:
    def __init__(self, base, paginas):
        self.base = base                     # pasta do HTML, para achar as imagens
        self.paginas = paginas
        self.pilha = [[]]                    # destino do XML (o corpo ou uma célula)
        self.midias = []                     # (nome, bytes)
        self.numeracoes = []                 # abstractNumId de cada lista
        self.ids = 0
        self.pre = True                      # ainda no pré-texto
        self.quebrar_proximo = False
        self.vazios = 0
        self.ultimo_tabela = False

    # ---- saída --------------------------------------------------------------
    def emitir(self, xml, tabela=False):
        if tabela and self.ultimo_tabela:    # duas tabelas coladas viram uma no Word
            self.pilha[-1].append('<w:p><w:pPr><w:spacing w:before="0" w:after="0" '
                                  'w:line="120" w:lineRule="exact"/></w:pPr></w:p>')
        self.pilha[-1].append(xml)
        self.ultimo_tabela = tabela

    def novo_id(self):
        self.ids += 1
        return self.ids

    # ---- inline -------------------------------------------------------------
    def coletar(self, nos, fmt, itens):
        for n in nos:
            if isinstance(n, str):
                itens.append(("t", n, fmt))
                continue
            t, c = n.tag, n.classe
            if t == "math":
                itens.append(("m", n, fmt))
                continue
            if t == "br":
                itens.append(("br",))
                continue
            if t == "img":
                itens.append(("img", n))
                continue
            f = dict(fmt)
            if t in ("i", "em", "cite", "var") or ITALICO.search(c):
                f["i"] = True
            if t in ("strong", "b") or "lmbx" in c:
                f["b"] = True
            if t == "sup" or "textsuperscript" in c:
                f["va"] = "superscript"
            if t == "sub" or "textsubscript" in c:
                f["va"] = "subscript"
            tam = re.search(r"lm[a-z]+-(\d+)(?:x-x-(\d+))?", c)
            if tam:
                f["sz"] = round(int(tam.group(1)) * int(tam.group(2) or 100) / 100 * 2)
            self.coletar(n.filhos, f, itens)
        return itens

    @staticmethod
    def normalizar(itens):
        saida, espaco = [], True                       # início do parágrafo conta como espaço
        for it in itens:
            if it[0] == "t":
                s = re.sub(r"[ \t\r\n\f\v]+", " ", it[1])
                if espaco:
                    s = s.lstrip(" ")
                if saida and saida[-1][0] == "m" and re.match(r" [,.;:)\]]", s):
                    s = s[1:]                          # "x , y" -> "x, y" depois de fórmula
                if not s:
                    continue
                espaco = s.endswith(" ")
                saida.append(("t", s, it[2]))
            elif it[0] == "br":
                if saida and saida[-1][0] == "t":
                    saida[-1] = ("t", saida[-1][1].rstrip(" "), saida[-1][2])
                saida.append(it)
                espaco = True
            else:
                if it[0] == "m" and saida and saida[-1][0] == "t" and saida[-1][1].endswith("( "):
                    saida[-1] = ("t", saida[-1][1][:-1], saida[-1][2])
                saida.append(it)
                espaco = False
        while saida and (saida[-1][0] == "br" or (saida[-1][0] == "t" and not saida[-1][1].strip())):
            saida.pop()
        if saida and saida[-1][0] == "t":
            saida[-1] = ("t", saida[-1][1].rstrip(" "), saida[-1][2])
        return [it for it in saida if it[0] != "t" or it[1]]

    def imagem(self, no):
        caminho = self.base / no.attrs.get("src", "")
        if not caminho.exists() or caminho.suffix.lower() != ".png":
            print(f"  aviso: imagem ignorada: {caminho.name}")
            return ""
        dados = caminho.read_bytes()
        w_px, h_px = struct.unpack(">II", dados[16:24])
        if no.attrs.get("width"):
            largura = min(LARGURA_CM, int(no.attrs["width"]) / LARGURA_PX * LARGURA_CM)
        elif "ficha" in caminho.name:
            largura = 14.0
        else:
            largura = min(LARGURA_CM, w_px / 150 * 2.54)
        altura = largura * h_px / w_px
        if altura > 22.0:
            largura, altura = largura * 22.0 / altura, 22.0
        self.midias.append((f"imagem{len(self.midias) + 1}.png", dados))
        rid, n = f"rIdImg{len(self.midias)}", self.novo_id()
        cx, cy = round(largura * EMU_CM), round(altura * EMU_CM)
        return ('<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
                f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{n}" name="Imagem {n}"/>'
                '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
                '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
                f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{n}" name="{escape(caminho.name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
                f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
                f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
                "</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>")

    def paragrafo(self, nos, ctx, vazio=False):
        itens = self.normalizar(self.coletar(nos, {"sz": ctx.get("sz")}, []))
        if not itens:
            if vazio and self.vazios < 2:
                self.vazios += 1
                self.emitir(f"<w:p>{ppr(estilo=ctx.get('estilo'))}</w:p>")
            return
        self.vazios = 0
        plano = "".join(it[1] if it[0] == "t" else "§" for it in itens).strip()
        so_imagem = all(it[0] == "img" for it in itens)
        p = dict(estilo=ctx.get("estilo"), jc=ctx.get("jc"), num=ctx.get("num"),
                 recuo1=ctx.get("recuo1"), keep=ctx.get("keep", False))
        if ctx.get("legenda"):
            m = LEGENDA.match(plano)
            if m:
                primeiro = next(i for i, it in enumerate(itens) if it[0] == "t")
                t, fmt = itens[primeiro][1], itens[primeiro][2]
                itens[primeiro] = ("t", LEGENDA.sub(r"\1 \2 – ", t, count=1), fmt)
                p["estilo"] = "Caption"
            else:
                p["estilo"], p["jc"] = "LegendaNota", None
        if ctx.get("minipage"):
            p["recuo_esq"], p["jc"] = round(8 * TW_CM), "both"
        if so_imagem:
            p.update(jc="center", recuo1=None, keep=True)
        if not ctx.get("tabela"):                      # gatilhos de página do pré-texto
            if self.quebrar_proximo:
                p["quebra"], self.quebrar_proximo = True, False
            if plano.startswith("Silva Mozel, Gabriel."):
                p["quebra"] = True
            elif plano in ("RESUMO", "ABSTRACT"):
                p["estilo"], p["jc"], p["recuo1"] = "TituloPreTextual", None, None
            elif plano == "NOMENCLATURA":
                p.update(estilo="TituloPreTextual", jc=None, recuo1=None, quebra=True)
            elif plano.startswith(("PALAVRAS-CHAVE", "KEYWORDS")):
                p["antes"] = 240
            if so_imagem and any("ficha" in it[1].attrs.get("src", "") for it in itens):
                p["quebra"], self.quebrar_proximo = True, True
        omml = Omml(ctx.get("sz"))
        corpo = []
        for it in itens:
            if it[0] == "t":
                corpo.append(run(it[1], it[2]))
            elif it[0] == "br":
                corpo.append("<w:r><w:br/></w:r>")
            elif it[0] == "img":
                corpo.append(self.imagem(it[1]))
            else:
                omml.tamanho = it[2].get("sz") or ctx.get("sz")
                conteudo = omml.conv(it[1])
                if conteudo:
                    corpo.append(f"<m:oMath>{conteudo}</m:oMath>")
        self.emitir(f"<w:p>{ppr(**p)}{''.join(corpo)}</w:p>")

    # ---- blocos -------------------------------------------------------------
    def blocos(self, no, ctx):
        pendentes = []
        for f in no.filhos:
            if isinstance(f, No) and f.tag in BLOCOS:
                self.paragrafo(pendentes, ctx)
                pendentes = []
                self.bloco(f, ctx)
            else:
                pendentes.append(f)
        self.paragrafo(pendentes, ctx)

    def bloco(self, no, ctx):
        t, c = no.tag, no.classe
        if t in ("h3", "h4"):
            self.titulo(no)
        elif t == "p":
            novo = dict(ctx)
            if not ctx.get("tabela"):
                novo["recuo1"] = TW_CM if "indent" in c.split() else None
            if not tem_conteudo(no):
                self.paragrafo([], novo, vazio=self.pre and not ctx.get("tabela"))
            else:
                self.blocos(no, novo)
        elif t == "div" and "tableofcontents" in c:
            self.emitir(f'<w:p>{ppr(estilo="TOC1")}'
                        + campo('TOC \\o "1-2" \\h \\z \\u',
                                "Clique com o botão direito aqui e escolha Atualizar campo "
                                "para gerar o sumário.") + "</w:p>")
        elif t == "div" and "center" in c.split():
            self.blocos(no, dict(ctx, jc="center"))
        elif t == "div" and "minipage" in c:
            if texto(no).strip().startswith("Monografia"):
                self.blocos(no, dict(ctx, minipage=True))
            else:
                self.blocos(no, dict(ctx, jc="center"))
        elif t == "figure":
            filhos = elementos(no)
            for i, f in enumerate(filhos):           # legenda antes de tabela fica presa a ela
                antes_de_tabela = f.tag == "figcaption" and any(
                    g.tag == "table" or any(True for _ in descendentes(g, "table"))
                    for g in filhos[i + 1:i + 2])
                if f.tag == "figcaption":
                    self.paragrafo(f.filhos, dict(ctx, legenda=True, jc="center",
                                                  keep=antes_de_tabela))
                else:
                    self.bloco(f, dict(ctx, jc="center")) if f.tag in BLOCOS \
                        else self.paragrafo([f], dict(ctx, jc="center"))
        elif t == "figcaption":
            self.paragrafo(no.filhos, dict(ctx, legenda=True, jc="center"))
        elif t == "table":
            self.tabela(no, ctx)
        elif t in ("ol", "ul"):
            self.numeracoes.append(0 if t == "ol" else 1)
            num = len(self.numeracoes)
            for li in elementos(no):
                if li.tag == "li":
                    self.paragrafo(li.filhos, dict(ctx, num=num, estilo="Lista", recuo1=None))
        elif t == "dl":
            for dd in elementos(no):
                if dd.tag == "dd":
                    self.paragrafo(dd.filhos, dict(ctx, estilo="Bibliografia", recuo1=None))
        else:
            self.blocos(no, ctx)

    def titulo(self, no):
        marca, resto = "", []
        for f in no.filhos:
            if isinstance(f, No) and "titlemark" in f.classe:
                marca = texto(f).strip()
            else:
                resto.append(f)
        nome = re.sub(r"\s+", " ", "".join(texto(f) for f in resto)).strip()
        c = no.classe
        if "likesectionHead" in c:
            if nome.lower() == "sumário":
                self.emitir(f'<w:p>{ppr(estilo="TituloSumario", quebra=True)}{run("SUMÁRIO")}</w:p>')
            else:
                self.emitir(f'<w:p>{ppr(estilo="Heading1", quebra=True)}{run(nome.upper())}</w:p>')
            return
        if no.tag == "h3" and self.pre:                # fim do pré-texto: nova seção, página 1
            self.pre = False
            self.emitir(f"<w:p>{ppr(sect=SECAO_PRE)}</w:p>")
        if re.fullmatch(r"[A-Z]", marca):
            self.emitir(f'<w:p>{ppr(estilo="Heading1")}{run(f"APÊNDICE {marca} – {nome.upper()}")}</w:p>')
        elif no.tag == "h3":
            self.emitir(f'<w:p>{ppr(estilo="Heading1")}{run(f"{marca}. {nome.upper()}")}</w:p>')
        else:
            self.emitir(f'<w:p>{ppr(estilo="Heading2")}{run(f"{marca}. {nome.upper()}")}</w:p>')

    # ---- tabelas ------------------------------------------------------------
    @staticmethod
    def linhas(no):
        saida = []

        def visita(n):
            for f in elementos(n):
                if f.tag == "tr":
                    saida.append(f)
                elif f.tag != "table":
                    visita(f)
        visita(no)
        return saida

    def celula(self, td, ctx, largura, span, cabecalho):
        alin = re.search(r"text-align:\s*(left|center|right)", td.attrs.get("style", ""))
        self.pilha.append([])
        ultimo = self.ultimo_tabela
        self.ultimo_tabela = False
        self.blocos(td, dict(ctx, tabela=True, estilo="TextoTabela", recuo1=None,
                             jc=alin.group(1) if alin else "left"))
        conteudo = "".join(self.pilha.pop()) or f'<w:p>{ppr(estilo="TextoTabela")}</w:p>'
        self.ultimo_tabela = ultimo
        borda = ('<w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                 "</w:tcBorders>") if cabecalho else ""
        return (f'<w:tc><w:tcPr><w:tcW w:w="{largura}" w:type="dxa"/>'
                + (f'<w:gridSpan w:val="{span}"/>' if span > 1 else "")
                + f'{borda}<w:vAlign w:val="center"/></w:tcPr>{conteudo}</w:tc>')

    def tabela(self, no, ctx):
        if "equation" in no.classe:
            return self.equacao(no)
        linhas = []
        for tr in self.linhas(no):
            celulas = [td for td in elementos(tr) if td.tag in ("td", "th")]
            if any(tem_conteudo(td) for td in celulas):
                linhas.append(celulas)
        if not linhas:
            return
        span = lambda td: max(1, int(td.attrs.get("colspan") or 1))
        ncol = max(sum(span(td) for td in l) for l in linhas)
        nomenclatura = "longtable" in no.classe
        if nomenclatura and ncol == 3:
            larguras = [2.5, 9.5, 4.0]
        else:                                          # largura pela quantidade de texto
            soma, cont = [0] * ncol, [0] * ncol
            for l in linhas:
                col = 0
                for td in l:
                    if span(td) == 1 and col < ncol:
                        soma[col] += len(re.sub(r"\s+", " ", texto(td)).strip())
                        cont[col] += 1
                    col += span(td)
            pesos = [max(soma[i] / cont[i] if cont[i] else 4, 4) ** 0.6 for i in range(ncol)]
            larguras = [LARGURA_CM * p / sum(pesos) for p in pesos]
        tw = [round(x * TW_CM) for x in larguras]
        ctx = dict(ctx, sz=None if nomenclatura else 20)
        xml = []
        for i, l in enumerate(linhas):
            cabecalho = i == 0 and not nomenclatura
            celulas, col = [], 0
            for td in l:
                s = min(span(td), ncol - col)
                celulas.append(self.celula(td, ctx, sum(tw[col:col + s]), s, cabecalho))
                col += s
            if col < ncol:
                celulas.append(f'<w:tc><w:tcPr><w:tcW w:w="{sum(tw[col:])}" w:type="dxa"/>'
                               + (f'<w:gridSpan w:val="{ncol - col}"/>' if ncol - col > 1 else "")
                               + f'</w:tcPr><w:p>{ppr(estilo="TextoTabela")}</w:p></w:tc>')
            trpr = "<w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if cabecalho else "") + "</w:trPr>"
            xml.append(f"<w:tr>{trpr}{''.join(celulas)}</w:tr>")
        bordas = "" if nomenclatura else (
            '<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
            '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tblBorders>')
        grade = "".join(f'<w:gridCol w:w="{w}"/>' for w in tw)
        self.emitir(f'<w:tbl><w:tblPr><w:tblW w:w="{sum(tw)}" w:type="dxa"/><w:jc w:val="center"/>'
                    f'{bordas}<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="57" w:type="dxa"/>'
                    '<w:right w:w="57" w:type="dxa"/></w:tblCellMar><w:tblLook w:val="0000"/></w:tblPr>'
                    f"<w:tblGrid>{grade}</w:tblGrid>{''.join(xml)}</w:tbl>", tabela=True)

    def equacao(self, no):
        numero = ""
        for td in descendentes(no, "td"):
            if "eq-no" in td.classe:
                numero = re.sub(r"\s+", "", texto(td))
        omml = Omml()
        formulas = "".join(
            f'<w:p>{ppr(estilo="Equacao")}<m:oMathPara><m:oMathParaPr><m:jc m:val="left"/>'
            f"</m:oMathParaPr><m:oMath>{omml.conv(m)}</m:oMath></m:oMathPara></w:p>"
            for m in descendentes(no, "math")) or f'<w:p>{ppr(estilo="Equacao")}</w:p>'
        semborda = '<w:tcBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/><w:right w:val="nil"/></w:tcBorders>'
        larguras = [LARGURA_TW - 850, 850] if numero else [LARGURA_TW]
        celulas = (f'<w:tc><w:tcPr><w:tcW w:w="{larguras[0]}" w:type="dxa"/>{semborda}'
                   f'<w:vAlign w:val="center"/></w:tcPr>{formulas}</w:tc>')
        if numero:
            celulas += (f'<w:tc><w:tcPr><w:tcW w:w="{larguras[1]}" w:type="dxa"/>{semborda}'
                        f'<w:vAlign w:val="center"/></w:tcPr><w:p>{ppr(estilo="Equacao", jc="right")}'
                        f"{run(numero)}</w:p></w:tc>")
        grade = "".join(f'<w:gridCol w:w="{w}"/>' for w in larguras)
        self.emitir(f'<w:tbl><w:tblPr><w:tblW w:w="{LARGURA_TW}" w:type="dxa"/>'
                    '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="0" w:type="dxa"/>'
                    '<w:right w:w="0" w:type="dxa"/></w:tblCellMar><w:tblLook w:val="0000"/></w:tblPr>'
                    f"<w:tblGrid>{grade}</w:tblGrid><w:tr>{celulas}</w:tr></w:tbl>", tabela=True)


# Seções: pré-texto em romanos no rodapé (sem número na capa); texto em arábicos no
# cabeçalho à direita, recomeçando em 1, como no PDF.
MARGENS = ('<w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1701" w:right="1134" '
           'w:bottom="1134" w:left="1701" w:header="850" w:footer="567" w:gutter="0"/>')
SECAO_PRE = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdRodape1"/>'
             f'{MARGENS}<w:pgNumType w:fmt="lowerRoman" w:start="1"/><w:titlePg/></w:sectPr>')
SECAO_TEXTO = ('<w:sectPr><w:headerReference w:type="default" r:id="rIdCabecalho1"/>'
               '<w:footerReference w:type="default" r:id="rIdRodape2"/><w:type w:val="nextPage"/>'
               f'{MARGENS}<w:pgNumType w:fmt="decimal" w:start="1"/></w:sectPr>')


def estilo(tipo, ident, nome, ppr_="", rpr="", base="Normal", extra=""):
    return (f'<w:style w:type="{tipo}" w:styleId="{ident}"><w:name w:val="{nome}"/>'
            + (f'<w:basedOn w:val="{base}"/>' if base else "") + extra
            + (f"<w:pPr>{ppr_}</w:pPr>" if ppr_ else "") + (f"<w:rPr>{rpr}</w:rPr>" if rpr else "")
            + "</w:style>")


ESTILOS = (
    XML + f'<w:styles {NS}><w:docDefaults><w:rPrDefault><w:rPr>'
    '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
    '<w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="pt-BR" w:eastAsia="pt-BR" w:bidi="ar-SA"/>'
    '</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/>'
    "</w:pPr></w:pPrDefault></w:docDefaults>"
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
    '<w:pPr><w:jc w:val="both"/></w:pPr></w:style>'
    + estilo("paragraph", "Heading1", "heading 1",
             '<w:keepNext/><w:keepLines/><w:spacing w:before="240" w:after="240"/><w:jc w:val="left"/><w:outlineLvl w:val="0"/>',
             "<w:b/><w:bCs/>", extra='<w:next w:val="Normal"/><w:qFormat/>')
    + estilo("paragraph", "Heading2", "heading 2",
             '<w:keepNext/><w:keepLines/><w:spacing w:before="240" w:after="240"/><w:jc w:val="left"/><w:outlineLvl w:val="1"/>',
             extra='<w:next w:val="Normal"/><w:qFormat/>')
    + estilo("paragraph", "TituloPreTextual", "Título pré-textual",
             '<w:keepNext/><w:spacing w:before="0" w:after="240"/><w:jc w:val="left"/><w:outlineLvl w:val="0"/>',
             extra='<w:next w:val="Normal"/>')
    + estilo("paragraph", "TituloSumario", "Título do sumário",
             '<w:keepNext/><w:spacing w:before="0" w:after="240"/><w:jc w:val="left"/>')
    + estilo("paragraph", "Caption", "caption",
             '<w:spacing w:before="120" w:after="120"/><w:jc w:val="center"/>',
             '<w:sz w:val="20"/><w:szCs w:val="20"/>', extra="<w:qFormat/>")
    + estilo("paragraph", "LegendaNota", "Nota da tabela",
             '<w:spacing w:before="60" w:after="120"/><w:jc w:val="both"/>',
             '<w:sz w:val="20"/><w:szCs w:val="20"/>')
    + estilo("paragraph", "TextoTabela", "Texto da tabela", '<w:jc w:val="left"/>',
             '<w:sz w:val="20"/><w:szCs w:val="20"/>')
    + estilo("paragraph", "Equacao", "Equação", '<w:spacing w:before="120" w:after="120"/><w:jc w:val="left"/>')
    + estilo("paragraph", "Bibliografia", "Referência bibliográfica",
             '<w:spacing w:after="240"/><w:jc w:val="left"/>')
    + estilo("paragraph", "Lista", "Lista numerada")
    + estilo("paragraph", "TOC1", "toc 1",
             f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{LARGURA_TW}"/></w:tabs>'
             '<w:spacing w:after="40"/><w:jc w:val="left"/>', extra='<w:next w:val="Normal"/>')
    + estilo("paragraph", "TOC2", "toc 2",
             f'<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="{LARGURA_TW}"/></w:tabs>'
             '<w:spacing w:after="40"/><w:ind w:left="284"/><w:jc w:val="left"/>', extra='<w:next w:val="Normal"/>')
    + '<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/>'
    "<w:uiPriority w:val=\"99\"/><w:semiHidden/><w:unhideWhenUsed/><w:tblPr>"
    '<w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/>'
    '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>'
    "</w:styles>")

CONFIGURACOES = (
    XML + f'<w:settings {NS}><w:defaultTabStop w:val="709"/>'
    '<w:characterSpacingControl w:val="doNotCompress"/><w:updateFields w:val="true"/>'
    '<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>'
    '<m:mathPr><m:mathFont m:val="Cambria Math"/><m:dispDef/><m:lMargin m:val="0"/><m:rMargin m:val="0"/>'
    '<m:defJc m:val="left"/><m:wrapIndent m:val="1440"/><m:intLim m:val="subSup"/><m:naryLim m:val="undOvr"/></m:mathPr>'
    '<w:decimalSymbol w:val=","/><w:listSeparator w:val=";"/></w:settings>')


def numeracao(listas):
    nivel = ('<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="{txt}"/>'
             '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr></w:lvl>')
    abstratos = "".join(
        f'<w:abstractNum w:abstractNumId="{i}"><w:multiLevelType w:val="singleLevel"/>'
        + nivel.format(fmt=fmt, txt=txt) + "</w:abstractNum>"
        for i, (fmt, txt) in enumerate([("decimal", "%1."), ("bullet", "•")]))
    nums = "".join(f'<w:num w:numId="{i + 1}"><w:abstractNumId w:val="{a}"/>'
                   '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'
                   for i, a in enumerate(listas))
    return XML + f"<w:numbering {NS}>{abstratos}{nums}</w:numbering>"


def pagina(tag, jc, provisorio):
    return (XML + f'<w:{tag} {NS}><w:p>{ppr(jc=jc)}'
            + (campo("PAGE", provisorio) if provisorio else "") + f"</w:p></w:{tag}>")


def montar_docx(doc, titulo, saida):
    corpo = "".join(doc.pilha[0])
    documento = XML + f"<w:document {NS}><w:body>{corpo}{SECAO_TEXTO}</w:body></w:document>"
    rels = ['<Relationship Id="rIdEstilos" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>',
            '<Relationship Id="rIdNumeracao" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>',
            '<Relationship Id="rIdConfig" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>',
            '<Relationship Id="rIdCabecalho1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>',
            '<Relationship Id="rIdRodape1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>',
            '<Relationship Id="rIdRodape2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer2.xml"/>']
    rels += [f'<Relationship Id="rIdImg{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{nome}"/>'
             for i, (nome, _) in enumerate(doc.midias)]
    tipo = "application/vnd.openxmlformats-officedocument.wordprocessingml"
    partes = {
        "[Content_Types].xml": XML + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
        f'<Override PartName="/word/document.xml" ContentType="{tipo}.document.main+xml"/>'
        f'<Override PartName="/word/styles.xml" ContentType="{tipo}.styles+xml"/>'
        f'<Override PartName="/word/numbering.xml" ContentType="{tipo}.numbering+xml"/>'
        f'<Override PartName="/word/settings.xml" ContentType="{tipo}.settings+xml"/>'
        f'<Override PartName="/word/header1.xml" ContentType="{tipo}.header+xml"/>'
        f'<Override PartName="/word/footer1.xml" ContentType="{tipo}.footer+xml"/>'
        f'<Override PartName="/word/footer2.xml" ContentType="{tipo}.footer+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
        "</Types>",
        "_rels/.rels": XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
        "</Relationships>",
        "docProps/core.xml": XML + '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        f"<dc:title>{escape(titulo)}</dc:title><dc:creator>Gabriel Silva Mozel</dc:creator><dc:language>pt-BR</dc:language>"
        f'<dcterms:created xsi:type="dcterms:W3CDTF">{datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ}</dcterms:created>'
        "</cp:coreProperties>",
        "docProps/app.xml": XML + '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        "<Application>gerar_word.py (TCC Gabriel S. Mozel)</Application></Properties>",
        "word/document.xml": documento,
        "word/styles.xml": ESTILOS,
        "word/numbering.xml": numeracao(doc.numeracoes),
        "word/settings.xml": CONFIGURACOES,
        "word/header1.xml": pagina("hdr", "right", "1"),
        "word/footer1.xml": pagina("ftr", "center", "i"),
        "word/footer2.xml": pagina("ftr", "center", ""),
        "word/_rels/document.xml.rels": XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(rels) + "</Relationships>",
    }
    for nome, conteudo in partes.items():            # todo XML tem de estar bem formado
        try:
            xml.dom.minidom.parseString(conteudo.encode("utf-8"))
        except Exception as erro:
            sys.exit(f"XML inválido em {nome}: {erro}")
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, conteudo in partes.items():
            z.writestr(nome, conteudo)
        for nome, dados in doc.midias:
            z.writestr(f"word/media/{nome}", dados)
    return documento


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--saida", type=Path,
                    default=PASTA / f"{datetime.date.today():%Y-%m-%d}_TCC_Gabriel_Mozel.docx")
    ap.add_argument("--html", type=Path, help="pasta onde o make4ht já rodou (pula a etapa 1)")
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        pasta = args.html or Path(tmp)
        if not args.html:
            gerar_html(pasta)
        fonte = (pasta / "main.html").read_text(encoding="utf-8")
        paginas = ultima_pagina()
        if paginas:                                   # "2026. 71 p." -> número real do PDF
            fonte = re.sub(r"(\d{4}\. )\d+( p\.)", rf"\g<1>{paginas}\2", fonte)
        leitor = Leitor()
        leitor.feed(fonte)
        corpo = next(descendentes(leitor.raiz, "body"), leitor.raiz)
        titulo = texto(next(descendentes(leitor.raiz, "title"), No("title", {}))).strip()
        doc = Documento(pasta, paginas)
        doc.blocos(corpo, {})
        documento = montar_docx(doc, titulo, args.saida)

    print(f"{args.saida}")
    print(f"  {documento.count('<w:p>') + documento.count('<w:p '):5d} parágrafos   "
          f"{documento.count('<w:tbl>'):3d} tabelas (inclui as das equações numeradas)   "
          f"{len(doc.midias):2d} imagens   {documento.count('<m:oMath>'):3d} fórmulas")


if __name__ == "__main__":
    main()
