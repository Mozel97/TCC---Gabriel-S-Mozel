"""
Gera uma pré-visualização HTML do TCC a partir das seções .tex.

Lê sections/*.tex e referencias.bib, resolve a numeração como o LaTeX faria
(seções, equações, figuras, tabelas, citações e referências cruzadas), embute
as figuras de images/ em base64 e escreve TCC_preview.html ao lado deste script.

    python3 gerar_preview.py

Não substitui a compilação do LaTeX: serve para conferir conteúdo, numeração e
referências sem precisar de uma distribuição TeX instalada. Se mathjax.js
existir nesta pasta, ele é embutido e o arquivo funciona offline; caso
contrário, o MathJax é carregado do CDN.
"""
import re, html, base64, pathlib

import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
# fontes da primeira versao em LaTeX (secoes, imagens e bib)
RAIZ = C.VERSOES / "2026-09_latex_v1"
SEC = ["00_INTRODUÇÃO", "01_FUNDAMENTAÇÃO", "02_METODOLOGIA",
       "03_CASO_DE_ESTUDO", "04_RESULTADOS", "05_CONCLUSAO"]

cont = {"eq": 0, "fig": 0, "tab": 0}
ATUAL = {"s": 0, "a": 0, "b": 0}
labels = {}          # label -> número exibido
ordem_cit = []       # chaves na ordem de primeira citação


# ---------------------------------------------------------------- bibliografia
def parse_bib():
    txt = (RAIZ / "referencias.bib").read_text(encoding="utf-8")
    ents = {}
    for m in re.finditer(r'@(\w+)\{([^,]+),(.*?)\n\}', txt, re.S):
        tipo, chave, corpo = m.group(1), m.group(2).strip(), m.group(3)
        campos = {}
        for f in re.finditer(r'(\w+)\s*=\s*\{(.*?)\}(?:,|\s*$)', corpo, re.S):
            campos[f.group(1).lower()] = " ".join(f.group(2).split())
        ents[chave] = (tipo, campos)
    return ents


ACENTOS = {r'\{\\"a\}': 'ä', r'\{\\"o\}': 'ö', r'\{\\"u\}': 'ü', r'\{\\"e\}': 'ë',
           r'\{\\\^a\}': 'â', r'\{\\\^e\}': 'ê', r'\{\\\^o\}': 'ô',
           r"\{\\'a\}": 'á', r"\{\\'e\}": 'é', r"\{\\'i\}": 'í', r"\{\\'o\}": 'ó',
           r'\{\\~a\}': 'ã', r'\{\\~o\}': 'õ', r'\{\\c s\}': 'ş',
           r'\{\\c c\}': 'ç', r'\{\\u a\}': 'ă', r'\{\\l\}': 'ł'}


def limpa_tex(s):
    for pat, ch in ACENTOS.items():
        s = re.sub(pat, ch, s)
    return s.replace("---", "—").replace("{", "").replace("}", "").replace("\\", "")


def fmt_autores(a):
    if not a:
        return ""
    partes = [p.strip() for p in limpa_tex(a).split(" and ")]
    saida = []
    for p in partes:
        if p == "others":
            saida.append("<em>et al.</em>"); continue
        if "," in p:
            sob, pre = p.split(",", 1)
            saida.append(f"{sob.strip().upper()}, {pre.strip()}")
        else:
            saida.append(p.upper())
    return "; ".join(saida)


def ref_html(tipo, c):
    aut = fmt_autores(c.get("author", "")) or limpa_tex(c.get("organization", ""))
    tit = limpa_tex(c.get("title", ""))
    p = [f"<strong>{html.escape(aut)}</strong>."] if aut else []
    p.append(f"{html.escape(tit)}.")
    if tipo == "inproceedings":
        p.append(f"In: <em>{html.escape(limpa_tex(c.get('booktitle','')))}</em>.")
    elif tipo == "article":
        p.append(f"<em>{html.escape(limpa_tex(c.get('journal','')))}</em>,")
        if c.get("volume"): p.append(f"v. {c['volume']},")
        if c.get("number"): p.append(f"n. {c['number']},")
    elif tipo == "mastersthesis":
        p.append(f"{html.escape(limpa_tex(c.get('type','Trabalho de Conclusão de Curso')))} —")
        p.append(f"{html.escape(limpa_tex(c.get('school','')))},")
    elif tipo == "book":
        if c.get("edition"): p.append(f"{c['edition']}. ed.")
        p.append(f"{html.escape(limpa_tex(c.get('publisher','')))},")
    if c.get("address"): p.append(f"{html.escape(limpa_tex(c['address']))},")
    if c.get("pages"): p.append(f"p. {c['pages'].replace('--','–')},")
    p.append(f"{c.get('year','')}.")
    if c.get("doi"): p.append(f'DOI: {html.escape(c["doi"])}.')
    if c.get("note"): p.append(f'<span class="nota">{html.escape(limpa_tex(c["note"]))}.</span>')
    return " ".join(p)


BIB = parse_bib()
# ABNT: lista ordenada alfabeticamente por autor
def chave_ord(k):
    _, c = BIB[k]
    a = c.get("author") or c.get("organization") or ""
    return (limpa_tex(a).split(",")[0].split(" and ")[0].upper(), c.get("year", ""))
BIB_ORD = sorted(BIB, key=chave_ord)
NUM_CIT = {k: i + 1 for i, k in enumerate(BIB_ORD)}


# ------------------------------------------------------------------ inline tex
def inline(s):
    s = re.sub(r'\\label\{[^}]*\}', '', s)
    # matemática inline preservada para o MathJax
    mats = []
    def guarda(m):
        mats.append(m.group(0)); return f"\x00{len(mats)-1}\x00"
    s = re.sub(r'\$[^$]*\$', guarda, s)

    s = html.escape(s)
    s = re.sub(r'\\textbf\{([^{}]*)\}', r'<strong>\1</strong>', s)
    s = re.sub(r'\\textit\{([^{}]*)\}', r'<em>\1</em>', s)
    s = re.sub(r'\\texttt\{([^{}]*)\}', r'<code>\1</code>', s)
    s = re.sub(r'\\emph\{([^{}]*)\}', r'<em>\1</em>', s)

    def cita(m):
        out = []
        for k in [x.strip() for x in m.group(1).split(",")]:
            if k in NUM_CIT:
                if k not in ordem_cit: ordem_cit.append(k)
                out.append(f'<a href="#ref-{k}" class="cit">{NUM_CIT[k]}</a>')
        return "[" + ", ".join(out) + "]"
    s = re.sub(r'\\cite\{([^}]*)\}', cita, s)
    s = re.sub(r'\\(?:eq)?ref\{([^}]*)\}',
               lambda m: f'<a href="#{m.group(1)}" class="xref">{labels.get(m.group(1),"?")}</a>', s)

    s = (s.replace("---", "—").replace("--", "–")
           .replace("\\%", "%").replace("\\_", "_").replace("\\&", "&amp;")
           .replace("\\textbackslash", "\\").replace("~", "\u00a0")
           .replace("\\,", "\u2009").replace("\\;", "\u2009"))
    s = re.sub(r'\\[a-zA-Z]+\s?', '', s)
    for i, m in enumerate(mats):
        s = s.replace(f"\x00{i}\x00", m)
    return s


# -------------------------------------------------------------------- tabelas
def conv_tabela(bloco):
    cap = re.search(r'\\caption\{(.*?)\}\s*\n', bloco, re.S)
    lab = re.search(r'\\label\{([^}]*)\}', bloco)
    m = re.search(r'\\begin\{(tabular|tabularx)\}(?:\{[^}]*\})?\{([^}]*)\}(.*?)\\end\{\1\}',
                  bloco, re.S)
    if not m: return ""
    corpo = m.group(3)
    linhas = []
    for ln in corpo.split("\\\\"):
        ln = re.sub(r'\\hline|\\toprule|\\midrule|\\bottomrule', '', ln).strip()
        if not ln: continue
        cels = [c.strip() for c in re.split(r'(?<!\\)&', ln)]
        linhas.append(cels)
    if not linhas: return ""
    def cel(c):
        mc = re.match(r'\\multicolumn\{(\d+)\}\{[^}]*\}\{(.*)\}$', c, re.S)
        return (int(mc.group(1)), mc.group(2)) if mc else (1, c)
    out = ['<div class="tab-wrap"><table>']
    cab, *resto = linhas
    out.append("<thead><tr>" + "".join(
        f'<th{f" colspan={n}" if n>1 else ""}>{inline(t)}</th>' for n, t in map(cel, cab)) + "</tr></thead><tbody>")
    for r in resto:
        out.append("<tr>" + "".join(
            f'<td{f" colspan={n}" if n>1 else ""}>{inline(t)}</td>' for n, t in map(cel, r)) + "</tr>")
    out.append("</tbody></table></div>")
    num = labels.get(lab.group(1)) if lab else None
    legenda = (f'<figcaption class="cap"><span class="cap-n">Tabela {num}</span> '
               f'{inline(cap.group(1))}</figcaption>') if cap else ""
    return f'<figure class="tabela" id="{lab.group(1) if lab else ""}">{legenda}{"".join(out)}</figure>'


def conv_figura(bloco):
    src = re.search(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}', bloco)
    cap = re.search(r'\\caption\{(.*?)\}\s*\n', bloco, re.S)
    lab = re.search(r'\\label\{([^}]*)\}', bloco)
    if not src: return ""
    p = RAIZ / "images" / src.group(1)
    if not p.exists(): return ""
    b64 = base64.b64encode(p.read_bytes()).decode()
    num = labels.get(lab.group(1)) if lab else None
    legenda = (f'<figcaption class="cap"><span class="cap-n">Figura {num}</span> '
               f'{inline(cap.group(1))}</figcaption>') if cap else ""
    return (f'<figure class="figura" id="{lab.group(1) if lab else ""}">'
            f'<img src="data:image/png;base64,{b64}" alt="{html.escape(cap.group(1)[:120] if cap else "")}">'
            f'{legenda}</figure>')


# ------------------------------------------------------- passe 1: numeração
def numerar():
    """Percorre as seções atribuindo números a seções, eqs., figuras e tabelas."""
    ns = 0
    for nome in SEC:
        txt = (RAIZ / "sections" / f"{nome}.tex").read_text(encoding="utf-8")
        ns += 1; nsub = nsubsub = 0
        pos = 0
        for m in re.finditer(
                r'\\(section|subsection|subsubsection)\{|'
                r'\\begin\{(equation)\}(.*?)\\end\{equation\}|'
                r'\\begin\{(table|figure)\}(.*?)\\end\{\4\}', txt, re.S):
            if m.group(1) == "subsection":
                nsub += 1; nsubsub = 0
            elif m.group(1) == "subsubsection":
                nsubsub += 1
            elif m.group(2):
                cont["eq"] += 1
                lb = re.search(r'\\label\{([^}]*)\}', m.group(3))
                if lb: labels[lb.group(1)] = str(cont["eq"])
            elif m.group(4):
                k = "tab" if m.group(4) == "table" else "fig"
                cont[k] += 1
                lb = re.search(r'\\label\{([^}]*)\}', m.group(5))
                if lb: labels[lb.group(1)] = str(cont[k])
        # rótulos de seção (\label logo após \section*)
        for m in re.finditer(r'\\(sub)*section\{[^}]*\}\s*\n\\label\{([^}]*)\}', txt):
            pass
    # rótulos de seção declarados em linha própria
    ns = 0
    for nome in SEC:
        txt = (RAIZ / "sections" / f"{nome}.tex").read_text(encoding="utf-8")
        ns += 1; a = b = 0
        for m in re.finditer(r'\\(section|subsection|subsubsection)\{([^}]*)\}\s*(?:\n\s*\\label\{([^}]*)\})?', txt):
            t = m.group(1)
            if t == "subsection": a += 1; b = 0; num = f"{ns}.{a}"
            elif t == "subsubsection": b += 1; num = f"{ns}.{a}.{b}"
            else: num = str(ns)
            if m.group(3): labels[m.group(3)] = num


# --------------------------------------------------------- passe 2: conversão
def converter():
    ce = cf = ct = 0
    corpo, toc = [], []
    ns = 0
    for nome in SEC:
        txt = (RAIZ / "sections" / f"{nome}.tex").read_text(encoding="utf-8")
        txt = re.sub(r'(?m)^\s*%.*$', '', txt)
        ns += 1
        ATUAL["s"], ATUAL["a"], ATUAL["b"] = ns, 0, 0
        sid = f"sec-{ns}"
        # remove o \section principal, que vira cabeçalho
        m0 = re.match(r'\s*\\section\{([^}]*)\}', txt)
        titulo = m0.group(1) if m0 else nome
        txt = txt[m0.end():] if m0 else txt
        corpo.append(f'<section id="{sid}"><h2><span class="num">{ns}</span>{inline(titulo)}</h2>')
        toc.append((1, ns, inline(titulo), sid))

        # fatia por floats e equações
        pat = re.compile(r'\\begin\{(table|figure|equation|itemize|enumerate)\}(.*?)\\end\{\1\}', re.S)
        i = 0
        buf = []
        def solta():
            if buf:
                corpo.append(paragrafos("".join(buf))); buf.clear()
        for m in pat.finditer(txt):
            buf.append(txt[i:m.start()]); i = m.end()
            solta()
            env, dentro = m.group(1), m.group(2)
            if env == "table":
                ct += 1; corpo.append(conv_tabela(dentro))
            elif env == "figure":
                cf += 1; corpo.append(conv_figura(dentro))
            elif env == "equation":
                ce += 1
                lb = re.search(r'\\label\{([^}]*)\}', dentro)
                mat = re.sub(r'\\label\{[^}]*\}', '', dentro).strip()
                corpo.append(f'<div class="eq" id="{lb.group(1) if lb else ""}">'
                             f'<div class="eq-m">\\[{mat}\\]</div>'
                             f'<div class="eq-n">({ce})</div></div>')
            else:
                tag = "ul" if env == "itemize" else "ol"
                itens = [x.strip() for x in re.split(r'\\item\s', dentro)[1:]]
                corpo.append(f'<{tag}>' + "".join(f'<li>{inline(x)}</li>' for x in itens) + f'</{tag}>')
        buf.append(txt[i:]); solta()
        corpo.append("</section>")
    return "\n".join(corpo), toc


def paragrafos(t):
    out, ns_atual = [], None
    for bloco in re.split(r'\n\s*\n', t):
        bloco = bloco.strip()
        if not bloco: continue
        m = re.match(r'\\(subsection|subsubsection)\{([^}]*)\}(.*)', bloco, re.S)
        if m:
            nivel = "h3" if m.group(1) == "subsection" else "h4"
            if m.group(1) == "subsection":
                ATUAL["a"] += 1; ATUAL["b"] = 0
                num = f'{ATUAL["s"]}.{ATUAL["a"]}'
            else:
                ATUAL["b"] += 1
                num = f'{ATUAL["s"]}.{ATUAL["a"]}.{ATUAL["b"]}'
            lb = re.search(r'\\label\{([^}]*)\}', m.group(3))
            sid = lb.group(1) if lb else f'sub-{num.replace(".","-")}'
            out.append(f'<{nivel} id="{sid}">'
                       f'{f"<span class=num>{num}</span>" if num else ""}{inline(m.group(2))}</{nivel}>')
            resto = re.sub(r'\\label\{[^}]*\}', '', m.group(3)).strip()
            if resto: out.append(f"<p>{inline(resto)}</p>")
            continue
        out.append(f"<p>{inline(bloco)}</p>")
    return "\n".join(out)


numerar()
CORPO, TOC = converter()

REFS = "\n".join(
    f'<li id="ref-{k}"><span class="rn">{NUM_CIT[k]}</span>'
    f'<span class="rt">{ref_html(*BIB[k])}</span></li>' for k in BIB_ORD)

NAV = "\n".join(f'<a href="#{sid}"><span class="n">{n}</span>{t}</a>' for _, n, t, sid in TOC)

CSS = """
:root{
  --paper:#fcfcfb; --surface:#ffffff; --ink:#191d21; --ink-2:#5a636b;
  --accent:#1c5ca8; --accent-soft:#eaf1f9; --rule:#e2e6ea; --mark:#b04a1c;
  --serif:"Source Serif 4",Georgia,"Times New Roman",serif;
  --sans:"IBM Plex Sans",system-ui,-apple-system,Segoe UI,sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,SFMono-Regular,Menlo,monospace;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --paper:#14171a; --surface:#1a1e22; --ink:#e6e9ec; --ink-2:#98a2ab;
  --accent:#7fb2e8; --accent-soft:#1d2a38; --rule:#2b3138; --mark:#e0906a;
}}
:root[data-theme="dark"]{
  --paper:#14171a; --surface:#1a1e22; --ink:#e6e9ec; --ink-2:#98a2ab;
  --accent:#7fb2e8; --accent-soft:#1d2a38; --rule:#2b3138; --mark:#e0906a;
}
*{box-sizing:border-box}
body{background:var(--paper);color:var(--ink);font-family:var(--serif);
  font-size:17px;line-height:1.65;margin:0;-webkit-font-smoothing:antialiased}
.shell{display:grid;grid-template-columns:220px minmax(0,1fr);gap:56px;
  max-width:1180px;margin:0 auto;padding:0 28px}
/* ---------- capa ---------- */
.capa{grid-column:1/-1;border-bottom:1px solid var(--rule);
  padding:64px 0 34px;margin-bottom:44px}
.selo{font-family:var(--mono);font-size:11px;letter-spacing:.14em;
  text-transform:uppercase;color:var(--ink-2);margin-bottom:20px}
.capa h1{font-family:var(--sans);font-weight:600;font-size:clamp(28px,4.4vw,42px);
  line-height:1.14;letter-spacing:-.02em;margin:0 0 18px;max-width:20ch;text-wrap:balance}
.capa .sub{font-size:19px;color:var(--ink-2);max-width:62ch;margin:0 0 28px}
.autoria{font-family:var(--sans);font-size:14px;color:var(--ink-2);
  display:flex;flex-wrap:wrap;gap:6px 22px}
.autoria b{color:var(--ink);font-weight:600}
/* barra de estado do documento */
.estado{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:0;
  border:1px solid var(--rule);border-radius:3px;background:var(--surface);
  margin:-18px 0 48px;overflow:hidden}
.estado div{flex:1 1 96px;padding:13px 16px;border-right:1px solid var(--rule)}
.estado div:last-child{border-right:0}
.estado .v{font-family:var(--mono);font-size:20px;font-weight:500;
  color:var(--accent);font-variant-numeric:tabular-nums}
.estado .k{font-family:var(--sans);font-size:10.5px;letter-spacing:.1em;
  text-transform:uppercase;color:var(--ink-2);margin-top:3px}
/* ---------- navegação ---------- */
nav{position:sticky;top:0;align-self:start;padding:8px 0 40px;
  max-height:100vh;overflow-y:auto}
nav .t{font-family:var(--sans);font-size:10.5px;letter-spacing:.12em;
  text-transform:uppercase;color:var(--ink-2);margin-bottom:12px}
nav a{display:flex;gap:10px;font-family:var(--sans);font-size:13.5px;
  color:var(--ink-2);text-decoration:none;padding:6px 0;line-height:1.35;
  border-top:1px solid var(--rule)}
nav a:hover{color:var(--accent)}
nav a .n{font-family:var(--mono);font-size:11.5px;color:var(--accent);
  padding-top:2px;flex:0 0 12px}
/* ---------- texto ---------- */
main{min-width:0;padding-bottom:80px}
section{margin-bottom:8px;scroll-margin-top:16px}
h2{font-family:var(--sans);font-weight:600;font-size:26px;letter-spacing:-.015em;
  margin:56px 0 18px;padding-top:26px;border-top:2px solid var(--ink);
  display:flex;gap:14px;text-wrap:balance}
section:first-of-type h2{margin-top:0}
h3{font-family:var(--sans);font-weight:600;font-size:18.5px;margin:38px 0 12px;
  display:flex;gap:12px;text-wrap:balance}
h4{font-family:var(--sans);font-weight:600;font-size:15.5px;color:var(--ink-2);
  margin:28px 0 10px;display:flex;gap:10px;text-wrap:balance}
h2 .num,h3 .num,h4 .num{font-family:var(--mono);color:var(--accent);
  font-weight:400;flex:0 0 auto}
p{margin:0 0 17px;max-width:68ch}
strong{font-weight:600}
code{font-family:var(--mono);font-size:.87em;background:var(--accent-soft);
  padding:.1em .34em;border-radius:2px;word-break:break-word}
ul,ol{max-width:68ch;padding-left:22px;margin:0 0 18px}
li{margin-bottom:9px}
a.cit{font-family:var(--mono);font-size:.72em;vertical-align:.35em;
  color:var(--accent);text-decoration:none;padding:0 .08em}
a.cit:hover{text-decoration:underline}
a.xref{color:var(--accent);text-decoration:none;border-bottom:1px dotted var(--accent)}
/* ---------- equações ---------- */
.eq{display:flex;align-items:center;gap:16px;margin:24px 0;padding:14px 16px;
  background:var(--surface);border-left:2px solid var(--accent);border-radius:0 3px 3px 0;
  overflow-x:auto}
.eq-m{flex:1;min-width:0;overflow-x:auto}
.eq-n{font-family:var(--mono);font-size:13px;color:var(--ink-2);flex:0 0 auto}
mjx-container{overflow-x:auto;overflow-y:hidden;max-width:100%}
/* ---------- figuras e tabelas ---------- */
figure{margin:34px 0}
.figura img{width:100%;height:auto;display:block;background:#fff;
  border:1px solid var(--rule);border-radius:3px;padding:8px}
.cap{font-family:var(--sans);font-size:13.5px;line-height:1.5;color:var(--ink-2);
  margin-top:11px;max-width:76ch}
.cap-n{font-weight:600;color:var(--ink);margin-right:7px}
.tabela .cap{margin:0 0 11px}
.tab-wrap{overflow-x:auto;border:1px solid var(--rule);border-radius:3px;
  background:var(--surface)}
table{border-collapse:collapse;width:100%;font-family:var(--sans);font-size:13.5px;
  font-variant-numeric:tabular-nums}
th{text-align:left;font-weight:600;padding:11px 14px;background:var(--accent-soft);
  border-bottom:1px solid var(--rule);white-space:nowrap}
td{padding:9px 14px;border-bottom:1px solid var(--rule);vertical-align:top}
tbody tr:last-child td{border-bottom:0}
td code{font-size:.85em}
/* ---------- referências ---------- */
.refs{margin-top:56px;padding-top:26px;border-top:2px solid var(--ink)}
.refs h2{border:0;padding:0;margin:0 0 22px}
.refs ol{list-style:none;padding:0;max-width:none}
.refs li{display:flex;gap:14px;padding:12px 0;border-top:1px solid var(--rule);
  font-size:14.5px;line-height:1.55;margin:0}
.refs .rn{font-family:var(--mono);font-size:12.5px;color:var(--accent);
  flex:0 0 24px;padding-top:3px}
.refs .rt{max-width:78ch}
.nota{color:var(--ink-2);font-style:italic}
.aviso{grid-column:1/-1;font-family:var(--sans);font-size:13px;color:var(--ink-2);
  background:var(--surface);border:1px solid var(--rule);border-left:2px solid var(--mark);
  border-radius:0 3px 3px 0;padding:13px 16px;margin:0 0 40px;max-width:none}
.aviso b{color:var(--mark)}
@media (max-width:880px){
  .shell{grid-template-columns:1fr;gap:0}
  nav{position:static;max-height:none;padding-bottom:28px;
    border-bottom:1px solid var(--rule);margin-bottom:30px}
  nav .lista{display:flex;flex-wrap:wrap;gap:0 18px}
  nav a{border-top:0;padding:4px 0}
  body{font-size:16px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

HTML = f"""<title>Degradação de Suspensão por Vibração</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap">
<style>{CSS}</style>
<script>
window.MathJax={{tex:{{inlineMath:[['$','$']],displayMath:[['\\\\[','\\\\]']]}},
  svg:{{fontCache:'global',scale:.98}},options:{{renderActions:{{addMenu:[]}}}}}};
</script>
<script id="MathJax-script" async src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.js"></script>

<div class="shell">
  <header class="capa">
    <div class="selo">UFRGS · Engenharia Mecânica · Trabalho de Conclusão de Curso</div>
    <h1>Detecção de Degradação de Suspensão Veicular por Vibração</h1>
    <p class="sub">Estimativa do grau de degradação da suspensão de um veículo em movimento
    a partir de acelerômetros disponíveis em campo, sem conhecimento prévio do perfil da via.</p>
    <div class="autoria">
      <span><b>Gabriel S. Mozel</b></span>
      <span>Modelo biodinâmico de 20 GL · ISO 8608 · MFCC · Regressão de Ridge</span>
    </div>
  </header>

  <div class="estado">
    <div><div class="v">{len(SEC)}</div><div class="k">Seções</div></div>
    <div><div class="v">{cont['eq']}</div><div class="k">Equações</div></div>
    <div><div class="v">{cont['fig']}</div><div class="k">Figuras</div></div>
    <div><div class="v">{cont['tab']}</div><div class="k">Tabelas</div></div>
    <div><div class="v">{len(BIB)}</div><div class="k">Referências</div></div>
    <div><div class="v">14 400</div><div class="k">Simulações</div></div>
  </div>

  <p class="aviso"><b>Pré-visualização.</b> Renderização em HTML das seções
  <code>.tex</code> em <code>2026-09_latex_v1/sections/</code>, gerada diretamente do fonte para
  conferência de conteúdo e numeração. A paginação, as fontes e o estilo ABNT
  definitivos são os do PDF compilado pelo LaTeX.</p>

  <nav>
    <div class="t">Sumário</div>
    <div class="lista">{NAV}
    <a href="#referencias"><span class="n">—</span>Referências</a></div>
  </nav>

  <main>
    {CORPO}
    <div class="refs" id="referencias">
      <h2>Referências Bibliográficas</h2>
      <ol>{REFS}</ol>
    </div>
  </main>
</div>
"""

CDN = ('<script id="MathJax-script" async '
       'src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.js"></script>')
mj = pathlib.Path(__file__).resolve().parent / "mathjax.js"
if mj.exists():
    HTML = HTML.replace(CDN, '<script id="MathJax-script">\n'
                        + mj.read_text(encoding="utf-8") + '\n</script>')
    print("MathJax embutido — o arquivo funciona offline")
else:
    print("mathjax.js ausente — MathJax virá do CDN (requer internet)")

HTML = ('<!doctype html>\n<html lang="pt-BR">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        '<style>:root{color-scheme:light dark}body{margin:0}img{max-width:100%}</style>\n'
        + HTML + '\n</body>\n</html>\n').replace(
        '<div class="shell">', '</head>\n<body>\n<div class="shell">', 1)

saida = RAIZ / "TCC_preview.html"
saida.write_text(HTML, encoding="utf-8")
print(f"gerado: {saida.name}  ({saida.stat().st_size/1048576:.2f} MB)")
print(f"seções {len(SEC)} | equações {cont['eq']} | figuras {cont['fig']} | "
      f"tabelas {cont['tab']} | refs {len(BIB)} | citadas {len(ordem_cit)}")
faltas = [k for k in ordem_cit if k not in NUM_CIT]
print("citações não resolvidas:", faltas or "nenhuma")
