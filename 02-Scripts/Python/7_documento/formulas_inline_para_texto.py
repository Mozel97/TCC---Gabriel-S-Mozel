"""Converte as formulas em linha ($...$) do relatorio HTML em texto HTML comum.

As formulas em linha sao desenhadas pelo MathJax como SVG e somem da extracao de
texto do PDF (busca, copia, leitores automaticos). Todas usam um subconjunto
pequeno de LaTeX, convertido aqui para Unicode com <i>, <sub> e <sup>.
As equacoes numeradas (\\[...\\]) nao sao tocadas.

Uso: python inline_para_texto.py            (simulacao: lista as conversoes)
     python inline_para_texto.py --aplicar  (grava o HTML)
"""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # 02-Scripts/Python
import caminhos as C
HTML = C.VERSOES / "2026-09-15_relatorio_85_paginas" / "TCC_artefato_revisado.html"

GREGO = {"alpha": "α", "beta": "β", "gamma": "γ", "zeta": "ζ", "kappa": "κ", "lambda": "λ",
         "omega": "ω", "phi": "φ", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "Delta": "Δ"}
SIMB = {"pm": "±", "times": "×", "cdot": "·", "leq": "≤", "in": "∈", "sim": "~", "approx": "≈",
        "downarrow": "↓", "rightarrow": "→"}
BIN = {"=", "±", "×", "·", "≤", "∈", "≈", "+", "−"}          # recebem espaco dos dois lados
FUNC = {"max": "max", "log": "log", "arg": "arg"}
NBSP = " "


class Conv:
    def __init__(self, src):
        self.s, self.i = src, 0

    def grupo(self):
        """Le um argumento: {...} ou um unico token."""
        self.pular()
        if self.i < len(self.s) and self.s[self.i] == "{":
            prof, j = 0, self.i
            while j < len(self.s):
                if self.s[j] == "{" and (j == 0 or self.s[j - 1] != "\\"):
                    prof += 1
                elif self.s[j] == "}" and self.s[j - 1] != "\\":
                    prof -= 1
                    if prof == 0:
                        break
                j += 1
            dentro = self.s[self.i + 1:j]
            self.i = j + 1
            return Conv(dentro).tokens()
        return self.um_token()

    def pular(self):
        while self.i < len(self.s) and self.s[self.i] == " ":
            self.i += 1

    def um_token(self):
        """Devolve lista de (tipo, html); tipo em {'var','num','op','txt','raw'}."""
        s, i = self.s, self.i
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+)", s[i:])
            if m:
                nome = m.group(1)
                self.i = i + len(m.group(0))
                if nome in GREGO:
                    g = GREGO[nome]
                    return [("var" if g != "Δ" else "txt", f"<i>{g}</i>" if g.islower() else g)]
                if nome in SIMB:
                    return [("op", SIMB[nome])]
                if nome in FUNC:
                    self.pular()
                    fim = self.i >= len(self.s)
                    return [("txt", FUNC[nome] + ("" if fim else " "))]
                if nome in ("text", "mathrm"):
                    return [("txt", self.plano(self.grupo()))]
                if nome == "mathcal":
                    arg = self.plano(self.grupo())
                    return [("var", {"L": "ℒ"}.get(arg, arg))]
                if nome == "sqrt":
                    arg = self.grupo()
                    return [("txt", "√" + self.junta(arg))]
                if nome == "hat":
                    arg = self.plano(self.grupo())
                    return [("var", f"<i>{arg}̂</i>")]
                raise ValueError(f"comando nao previsto: \\{nome}")
            nxt = s[i + 1]
            self.i = i + 2
            return [("txt", {",": NBSP, "{": "{", "}": "}", ";": " ", "!": ""}[nxt])]
        if c == "{":
            if s[i:i + 3] == "{,}":
                self.i = i + 3
                return [("num", ",")]
            return self.grupo()
        if c in "_^":
            self.i = i + 1
            arg = self.grupo()
            tag = "sub" if c == "_" else "sup"
            return [("txt", f"<{tag}>{self.junta(arg)}</{tag}>")]
        if c.isalpha():
            self.i = i + 1
            return [("var", f"<i>{c}</i>")]
        if c.isdigit():
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == "."):
                j += 1
            self.i = j
            return [("num", s[i:j])]
        self.i = i + 1
        if c == "," and i + 1 < len(s) and s[i + 1] == " ":
            return [("txt", ", ")]
        if c == "-":
            return [("op", "−")]
        if c in "=+":
            return [("op", c)]
        if c == " ":
            return []
        return [("txt", c)]

    def tokens(self):
        out = []
        while self.i < len(self.s):
            out += self.um_token()
        return out

    @staticmethod
    def plano(toks):
        return "".join(re.sub(r"</?i>", "", h) for _, h in toks)

    @staticmethod
    def junta(toks):
        partes = []
        for k, (tipo, h) in enumerate(toks):
            txt = re.sub(r"<[^>]+>", "", h)
            if tipo == "op" and txt in BIN:
                antes = k > 0 and toks[k - 1][0] != "op" and not re.sub(r"<[^>]+>", "", toks[k - 1][1]).endswith(("(", "["))
                depois = k + 1 < len(toks)
                partes.append(f" {txt} " if antes and depois else txt)
            else:
                partes.append(h)
        r = "".join(partes)
        r = re.sub(r"</i><i>", "", r)          # letras seguidas: um so italico
        return re.sub(r" {2,}", " ", r).strip()


def converte(f):
    return Conv(f).tokens() and Conv.junta(Conv(f).tokens())


def plano_alt(f):
    return re.sub(r"<[^>]+>", "", converte(f))


def main():
    s = HTML.read_text(encoding="utf-8")
    prot = [m.span() for m in re.finditer(r"<(script|style|pre|code)\b.*?</\1>", s, flags=re.S | re.I)]
    livres, pos = [], 0
    for a, b in prot:
        livres.append((pos, a))
        pos = b
    livres.append((pos, len(s)))

    vistos, n = Counter(), 0
    novo = []
    ult = 0
    for a, b in livres:
        novo.append(s[ult:a])
        seg = s[a:b]
        pedacos = []
        for p in re.split(r"(<[^>]*>)", seg):
            if p.startswith("<"):
                if "$" in p and p.startswith("<img"):
                    p = re.sub(r"\$([^$]+)\$", lambda m: plano_alt(m.group(1)), p)
                pedacos.append(p)
                continue

            def rep(m):
                nonlocal n
                n += 1
                vistos[m.group(1)] += 1
                return converte(m.group(1))
            pedacos.append(re.sub(r"\$([^$]+)\$", rep, p))
        novo.append("".join(pedacos))
        ult = b
    novo.append(s[ult:])
    saida = "".join(novo)

    for f in sorted(vistos, key=lambda x: (-vistos[x], x)):
        print(f"{vistos[f]:3d}  ${f}$   →   {converte(f)}")
    print(f"\n{n} ocorrencias, {len(vistos)} distintas; caracteres {len(s)} -> {len(saida)}")
    if "--aplicar" in sys.argv:
        HTML.write_text(saida, encoding="utf-8")
        print("gravado")


if __name__ == "__main__":
    main()
