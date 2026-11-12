/* Gráficos SVG mínimos para o estudo da 6.1: linhas, halteres (dois estados por linha)
   e barras horizontais. Cores vêm das variáveis CSS; texto sempre em tinta, nunca na cor
   da série. Cada marca tem dica ao passar o mouse; cada gráfico tem tabela equivalente. */
(function () {
  const NS = "http://www.w3.org/2000/svg";
  const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
  const fmtBR = (v, d = 3) => (v == null || isNaN(v)) ? "–" : Number(v).toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
  window.fmtBR = fmtBR;

  let tip;
  function dica() {
    if (!tip) { tip = document.createElement("div"); tip.className = "tip"; tip.setAttribute("role", "status"); document.body.appendChild(tip); }
    return tip;
  }
  function mostrar(ev, html) {
    const t = dica(); t.innerHTML = html; t.style.display = "block";
    const w = t.offsetWidth, h = t.offsetHeight;
    let x = ev.clientX + 14, y = ev.clientY + 14;
    if (x + w > window.innerWidth - 8) x = ev.clientX - w - 14;
    if (y + h > window.innerHeight - 8) y = ev.clientY - h - 14;
    t.style.left = x + "px"; t.style.top = y + "px";
  }
  function esconder() { if (tip) tip.style.display = "none"; }

  function el(tag, attrs, pai) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (pai) pai.appendChild(e);
    return e;
  }
  function texto(pai, x, y, s, attrs = {}) {
    const t = el("text", Object.assign({ x, y, fill: "var(--text-secondary)", "font-size": 12 }, attrs), pai);
    t.textContent = s; return t;
  }
  function ticksLin(min, max, n = 5) {
    const passo0 = (max - min) / n, mag = Math.pow(10, Math.floor(Math.log10(passo0)));
    const passo = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((p) => p >= passo0);
    const out = []; for (let v = Math.ceil(min / passo) * passo; v <= max + 1e-9; v += passo) out.push(+v.toFixed(10));
    return out;
  }
  function legenda(cont, itens) {
    const L = document.createElement("div"); L.className = "legenda";
    itens.forEach((it) => {
      const s = document.createElement("span"); s.className = "leg-item";
      const k = document.createElement("i"); k.className = "chave " + (it.forma || "linha");
      k.style.setProperty("--c", it.cor); s.appendChild(k);
      s.appendChild(document.createTextNode(it.nome)); L.appendChild(s);
    });
    cont.appendChild(L);
  }

  /* ------------------------------------------------------------------ linhas */
  window.graficoLinhas = function (id, o) {
    const cont = document.getElementById(id); cont.innerHTML = "";
    if (o.series.length > 1) legenda(cont, o.series.map((s) => ({ nome: s.nome, cor: s.cor, forma: s.oco && s.marcas !== false ? "anel" : "linha" })));
    const W = Math.max(300, cont.clientWidth), H = o.altura || 300, m = { l: 56, r: 18, t: 14, b: 44 };
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": o.titulo || "" }, cont);
    const xs = o.series.flatMap((s) => s.pontos.map((p) => p.x));
    const ys = o.series.flatMap((s) => s.pontos.map((p) => p.y)).concat((o.refs || []).map((r) => r.y));
    const log = o.xLog;
    const fx0 = (v) => (log ? Math.log10(v) : v);
    const xmin = o.xMin ?? Math.min(...xs), xmax = o.xMax ?? Math.max(...xs);
    let ymin = o.yMin ?? Math.min(...ys), ymax = o.yMax ?? Math.max(...ys);
    if (o.yMin == null) ymin -= (ymax - ymin) * 0.08; if (o.yMax == null) ymax += (ymax - ymin) * 0.08;
    const X = (v) => m.l + (fx0(v) - fx0(xmin)) / (fx0(xmax) - fx0(xmin)) * (W - m.l - m.r);
    const Y = (v) => H - m.b - (v - ymin) / (ymax - ymin) * (H - m.t - m.b);
    (o.faixas || []).forEach((f) => {
      el("rect", { x: X(f.x0), y: m.t, width: X(f.x1) - X(f.x0), height: H - m.t - m.b, fill: "var(--band)" }, svg);
      texto(svg, X(f.x0) + 6, m.t + 14, f.rotulo, { "font-size": 11, fill: "var(--text-muted)" });
    });
    ticksLin(ymin, ymax, o.nTicksY || 5).forEach((v) => {
      el("line", { x1: m.l, x2: W - m.r, y1: Y(v), y2: Y(v), stroke: "var(--grid)", "stroke-width": 1 }, svg);
      texto(svg, m.l - 8, Y(v) + 4, (o.fmtY || ((x) => fmtBR(x, 1)))(v), { "text-anchor": "end", class: "num" });
    });
    const xt = o.ticksX || (log ? (() => { const a = []; for (let e = Math.ceil(Math.log10(xmin)); e <= Math.log10(xmax); e++) a.push(Math.pow(10, e)); return a; })() : ticksLin(xmin, xmax, 6));
    xt.forEach((v) => texto(svg, X(v), H - m.b + 18, (o.fmtX || ((x) => fmtBR(x, 0)))(v), { "text-anchor": "middle", class: "num" }));
    el("line", { x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b, stroke: "var(--axis)", "stroke-width": 1 }, svg);
    if (o.rotX) texto(svg, (m.l + W - m.r) / 2, H - 6, o.rotX, { "text-anchor": "middle", fill: "var(--text-secondary)" });
    if (o.rotY) texto(svg, 14, (m.t + H - m.b) / 2, o.rotY, { "text-anchor": "middle", transform: `rotate(-90 14 ${(m.t + H - m.b) / 2})` });
    (o.refs || []).forEach((r) => {
      el("line", { x1: m.l, x2: W - m.r, y1: Y(r.y), y2: Y(r.y), stroke: r.cor || "var(--text-muted)", "stroke-width": 1.5 }, svg);
      texto(svg, W - m.r - 4, Y(r.y) - 6, r.rotulo, { "text-anchor": "end", "font-size": 11, fill: "var(--text-secondary)" });
    });
    o.series.forEach((s) => {
      const d = s.pontos.map((p, i) => (i ? "L" : "M") + X(p.x).toFixed(1) + "," + Y(p.y).toFixed(1)).join("");
      el("path", { d, fill: "none", stroke: s.cor, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, svg);
      if (s.marcas !== false) s.pontos.forEach((p) => el("circle", { cx: X(p.x), cy: Y(p.y), r: 4, fill: s.oco ? "var(--surface)" : s.cor, stroke: s.oco ? s.cor : "var(--surface)", "stroke-width": 2 }, svg));
      if (s.rotuloFim) { const p = s.pontos[s.pontos.length - 1]; texto(svg, X(p.x) + 8, Y(p.y) + 4, s.rotuloFim, { "font-size": 11 }); }
    });
    (o.destaques || []).forEach((p) => {
      el("circle", { cx: X(p.x), cy: Y(p.y), r: 6, fill: p.cor, stroke: "var(--surface)", "stroke-width": 2 }, svg);
      texto(svg, X(p.x) + (p.dx ?? 10), Y(p.y) + (p.dy ?? -8), p.rotulo, { "font-size": 11, fill: "var(--text-primary)" });
    });
    // camada de cursor: linha vertical e dica com todas as séries no x mais próximo
    const cursor = el("line", { y1: m.t, y2: H - m.b, stroke: "var(--axis)", "stroke-width": 1, visibility: "hidden" }, svg);
    const area = el("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, fill: "transparent" }, svg);
    const ux = [...new Set(xs)].sort((a, b) => a - b);
    area.addEventListener("mousemove", (ev) => {
      const r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * (W / r.width);
      let best = ux[0]; ux.forEach((v) => { if (Math.abs(X(v) - px) < Math.abs(X(best) - px)) best = v; });
      cursor.setAttribute("x1", X(best)); cursor.setAttribute("x2", X(best)); cursor.setAttribute("visibility", "visible");
      const linhas = o.series.map((s) => { const p = s.pontos.find((q) => q.x === best); return p ? `<div><i class="chave ${s.oco && s.marcas !== false ? "anel" : "linha"}" style="--c:${s.cor}"></i>${s.nome}: <b>${(o.fmtTip || ((x) => fmtBR(x, 3)))(p.y)}</b></div>` : ""; }).join("");
      mostrar(ev, `<div class="tip-t">${o.rotX ? o.rotX.split(" (")[0] : "x"}: ${(o.fmtXTip || o.fmtX || ((x) => fmtBR(x, 0)))(best)}</div>${linhas}`);
    });
    area.addEventListener("mouseleave", () => { cursor.setAttribute("visibility", "hidden"); esconder(); });
  };

  /* ------------------------------------------------------------------ halteres */
  window.graficoHalteres = function (id, o) {
    const cont = document.getElementById(id); cont.innerHTML = "";
    legenda(cont, [{ nome: o.nomeA, cor: "var(--text-muted)", forma: "anel" }, { nome: o.nomeB, cor: "var(--ink-mark)", forma: "ponto" }]);
    const W = Math.max(300, cont.clientWidth), lh = 40, m = { l: Math.min(190, W * 0.36), r: 70, t: 10, b: 40 };
    const H = m.t + m.b + lh * o.linhas.length;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": o.titulo || "" }, cont);
    const [d0, d1] = o.dominio;
    const X = (v) => m.l + (v - d0) / (d1 - d0) * (W - m.l - m.r);
    ticksLin(d0, d1, 5).forEach((v) => {
      el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b, stroke: "var(--grid)", "stroke-width": 1 }, svg);
      texto(svg, X(v), H - m.b + 18, (o.fmt || ((x) => fmtBR(x, 1)))(v), { "text-anchor": "middle", class: "num" });
    });
    if (o.rotX) texto(svg, (m.l + W - m.r) / 2, H - 6, o.rotX, { "text-anchor": "middle" });
    o.linhas.forEach((r, i) => {
      const y = m.t + lh * i + lh / 2;
      texto(svg, m.l - 12, y + 4, r.rotulo, { "text-anchor": "end", fill: r.destaque ? "var(--text-primary)" : "var(--text-secondary)", "font-weight": r.destaque ? 600 : 400 });
      el("line", { x1: X(r.a), x2: X(r.b), y1: y, y2: y, stroke: "var(--axis)", "stroke-width": 2 }, svg);
      el("circle", { cx: X(r.a), cy: y, r: 5, fill: "var(--surface)", stroke: "var(--text-muted)", "stroke-width": 2 }, svg);
      el("circle", { cx: X(r.b), cy: y, r: 6, fill: "var(--ink-mark)", stroke: "var(--surface)", "stroke-width": 2 }, svg);
      const dx = r.b - r.a, lado = r.b >= r.a ? X(Math.max(r.a, r.b)) + 12 : X(Math.max(r.a, r.b)) + 12;
      texto(svg, lado, y + 4, (o.fmtDif || ((v) => (v >= 0 ? "+" : "−") + fmtBR(Math.abs(v), 3)))(dx), { "font-size": 11, class: "num" });
      const alvo = el("rect", { x: 0, y: y - lh / 2, width: W, height: lh, fill: "transparent" }, svg);
      alvo.addEventListener("mousemove", (ev) => mostrar(ev, `<div class="tip-t">${r.rotulo}</div><div>${o.nomeA}: <b>${(o.fmtTip || ((v) => fmtBR(v, 3)))(r.a)}</b></div><div>${o.nomeB}: <b>${(o.fmtTip || ((v) => fmtBR(v, 3)))(r.b)}</b></div>`));
      alvo.addEventListener("mouseleave", esconder);
    });
  };

  /* ------------------------------------------------------------------ barras horizontais */
  window.graficoBarras = function (id, o) {
    const cont = document.getElementById(id); cont.innerHTML = "";
    const W = Math.max(300, cont.clientWidth), lh = 36, m = { l: Math.min(210, W * 0.4), r: 64, t: 6, b: 40 };
    const H = m.t + m.b + lh * o.linhas.length;
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, role: "img", "aria-label": o.titulo || "" }, cont);
    const max = o.max ?? Math.max(...o.linhas.map((r) => r.valor)) * 1.05;
    const X = (v) => m.l + v / max * (W - m.l - m.r);
    ticksLin(0, max, 5).forEach((v) => {
      el("line", { x1: X(v), x2: X(v), y1: m.t, y2: H - m.b, stroke: "var(--grid)", "stroke-width": 1 }, svg);
      texto(svg, X(v), H - m.b + 18, (o.fmt || ((x) => fmtBR(x, 1)))(v), { "text-anchor": "middle", class: "num" });
    });
    el("line", { x1: m.l, x2: m.l, y1: m.t, y2: H - m.b, stroke: "var(--axis)", "stroke-width": 1 }, svg);
    if (o.rotX) texto(svg, (m.l + W - m.r) / 2, H - 6, o.rotX, { "text-anchor": "middle" });
    o.linhas.forEach((r, i) => {
      const y = m.t + lh * i + lh / 2, h = Math.min(20, lh - 12), w = Math.max(1, X(r.valor) - m.l);
      texto(svg, m.l - 12, y + 4, r.rotulo, { "text-anchor": "end", fill: r.destaque ? "var(--text-primary)" : "var(--text-secondary)", "font-weight": r.destaque ? 600 : 400 });
      const rx = Math.min(4, w / 2);
      el("path", { d: `M${m.l},${y - h / 2}h${w - rx}a${rx},${rx} 0 0 1 ${rx},${rx}v${h - 2 * rx}a${rx},${rx} 0 0 1 -${rx},${rx}h-${w - rx}z`, fill: r.destaque ? "var(--s1)" : "var(--muted-bar)" }, svg);
      texto(svg, X(r.valor) + 8, y + 4, (o.fmtVal || ((v) => fmtBR(v, 3)))(r.valor), { "font-size": 12, fill: "var(--text-primary)", class: "num" });
      const alvo = el("rect", { x: 0, y: y - lh / 2, width: W, height: lh, fill: "transparent" }, svg);
      alvo.addEventListener("mousemove", (ev) => mostrar(ev, `<div class="tip-t">${r.rotulo}</div><div>${o.nomeValor || "valor"}: <b>${(o.fmtVal || ((v) => fmtBR(v, 3)))(r.valor)}</b></div>${r.extra || ""}`));
      alvo.addEventListener("mouseleave", esconder);
    });
  };
})();
