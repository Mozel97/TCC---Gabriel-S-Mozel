"""Monta estudo_6-1.html (arquivo único, sem internet) a partir de resultados.json e graficos.js."""
import json
from pathlib import Path

AQUI = Path(__file__).resolve().parent
R = json.load(open(AQUI / "resultados.json", encoding="utf-8"))


def sem_nan(x):
    """NaN não é JSON válido no navegador: vira null."""
    if isinstance(x, float) and x != x:
        return None
    if isinstance(x, dict):
        return {k: sem_nan(v) for k, v in x.items()}
    if isinstance(x, list):
        return [sem_nan(v) for v in x]
    return x


R = sem_nan(R)
JS = (AQUI / "graficos.js").read_text(encoding="utf-8")

HTML = r"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Estudo da Seção 6.1</title>
<style>
:root {
  color-scheme: light;
  --page: #f9f9f7; --surface: #fcfcfb; --text-primary: #0b0b0b; --text-secondary: #52514e;
  --text-muted: #898781; --grid: #e1e0d9; --axis: #c3c2b7; --border: rgba(11,11,11,.10);
  --s1: #2a78d6; --s2: #eb6834; --s3: #1baf7a; --s4: #eda100; --s5: #e87ba4;
  --q1: #86b6ef; --q2: #2a78d6; --q3: #104281;
  --ink-mark: #0b0b0b; --muted-bar: #c3c2b7; --band: rgba(42,120,214,.08);
  --good: #0ca30c; --warning: #fab219; --critical: #d03b3b;
}
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) {
    color-scheme: dark;
    --page: #0d0d0d; --surface: #1a1a19; --text-primary: #f0efec; --text-secondary: #c3c2b7;
    --text-muted: #898781; --grid: #2c2c2a; --axis: #383835; --border: rgba(255,255,255,.10);
    --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --s5: #d55181;
    --q1: #86b6ef; --q2: #3987e5; --q3: #184f95;
    --ink-mark: #f0efec; --muted-bar: #52514e; --band: rgba(57,135,229,.12);
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --page: #0d0d0d; --surface: #1a1a19; --text-primary: #f0efec; --text-secondary: #c3c2b7;
  --text-muted: #898781; --grid: #2c2c2a; --axis: #383835; --border: rgba(255,255,255,.10);
  --s1: #3987e5; --s2: #d95926; --s3: #199e70; --s4: #c98500; --s5: #d55181;
  --q1: #86b6ef; --q2: #3987e5; --q3: #184f95;
  --ink-mark: #f0efec; --muted-bar: #52514e; --band: rgba(57,135,229,.12);
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--text-primary);
  font: 16px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 980px; margin: 0 auto; padding: 32px 16px 64px; }
h1 { font-size: 28px; line-height: 1.2; margin: 0 0 6px; }
h2 { font-size: 21px; margin: 48px 0 8px; }
h3 { font-size: 17px; margin: 28px 0 6px; }
p { margin: 8px 0; max-width: 72ch; }
.sub { color: var(--text-secondary); margin: 0 0 20px; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; margin: 14px 0; }
.citacao { border-left: 3px solid var(--axis); padding: 4px 0 4px 14px; color: var(--text-secondary); font-style: italic; margin: 10px 0; }
.grafico { width: 100%; min-height: 60px; }
.legenda { display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13px; color: var(--text-secondary); margin: 0 0 6px; }
.leg-item { display: inline-flex; align-items: center; gap: 6px; }
.chave { display: inline-block; flex: none; }
.chave.linha { width: 18px; height: 2px; background: var(--c); border-radius: 1px; }
.chave.ponto { width: 10px; height: 10px; border-radius: 50%; background: var(--c); }
.chave.anel { width: 10px; height: 10px; border-radius: 50%; border: 2px solid var(--c); background: transparent; }
.tip-t .chave, .tip .chave { margin-right: 6px; vertical-align: middle; }
.titulo-g { font-weight: 600; font-size: 15px; margin: 4px 0 2px; }
.nota-g { color: var(--text-secondary); font-size: 13px; margin: 2px 0 10px; }
table { border-collapse: collapse; width: 100%; font-size: 14px; margin: 10px 0; }
th, td { text-align: left; padding: 6px 10px; border-bottom: 1px solid var(--grid); vertical-align: top; }
th { color: var(--text-secondary); font-weight: 600; }
td.n, th.n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
tr.dest td { font-weight: 600; }
.tabela-wrap { overflow-x: auto; }
details { margin: 8px 0; }
summary { cursor: pointer; color: var(--text-secondary); font-size: 14px; }
.num { font-variant-numeric: tabular-nums; }
.selo { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; font-weight: 600; white-space: nowrap; }
.selo i { width: 18px; height: 18px; border-radius: 50%; display: inline-grid; place-items: center; font-style: normal; font-size: 12px; color: #fff; }
.selo.ok i { background: var(--good); } .selo.parcial i { background: var(--warning); color: #0b0b0b; } .selo.nao i { background: var(--critical); }
.veredito { display: grid; grid-template-columns: auto 1fr; gap: 10px 14px; align-items: start; }
.proposta { background: var(--band); border-radius: 8px; padding: 10px 14px; margin: 8px 0; }
.risc { text-decoration: line-through; color: var(--text-muted); }
.tip { position: fixed; display: none; pointer-events: none; z-index: 10; background: var(--surface); color: var(--text-primary);
  border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-size: 13px; box-shadow: 0 4px 16px rgba(0,0,0,.12); }
.tip-t { font-weight: 600; margin-bottom: 4px; }
code { font-size: 13px; }
@media (max-width: 600px) { h1 { font-size: 23px; } .veredito { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<main>
<h1>Por que a regressão de Ridge vence: testes da Seção 6.1</h1>
<p class="sub">Campanha C<sub>CV</sub>, a mesma partição da Tabela 4 (2.592 simulações de treino, 864 de validação e 864 de teste, com perfis de via do teste ausentes do treino), os mesmos 26 atributos e a mesma discretização em seis faixas. Cada afirmação do texto foi transformada em um teste.</p>

<div class="card">
  <div class="titulo-g">Resumo: o que cada teste mostrou</div>
  <div class="tabela-wrap"><table id="tab-resumo"></table></div>
</div>

<h2>0. Reprodução da Tabela 4</h2>
<p>Antes de testar as explicações, os cinco modelos foram reajustados com o protocolo do TCC (<code>comparacao_so_assento.py</code>). Os números batem com a Tabela 4 em todas as casas.</p>
<div class="tabela-wrap"><table id="tab-r0"></table></div>

<h2>1. A representação: o deslocamento é monotônico e linear</h2>
<div class="citacao">“A degradação desloca a energia do espectro de forma monotônica com a integridade da suspensão (Figura 3b e c), e os coeficientes cepstrais convertem esse deslocamento em variações graduais, que uma combinação linear consegue acompanhar.”</div>

<h3>1a. Cada coeficiente muda em uma só direção, e quase em linha reta</h3>
<p>Os seis níveis de um mesmo perfil (semente, classe e velocidade) usam a mesma via, então a diferença entre eles é só a degradação. Em cada um dos <b id="n-grupos"></b> perfis foi medida a correlação de postos (Spearman) entre a integridade e cada atributo.</p>
<div class="card">
  <div class="titulo-g">Mudança média de quatro atributos, em relação à suspensão íntegra</div>
  <div class="nota-g">Diferença pareada (mesmo perfil) dividida pelo desvio-padrão do atributo. Os quatro atributos de maior |ρ| mediano.</div>
  <div class="grafico" id="g-a1"></div>
</div>
<div class="tabela-wrap"><table id="tab-a1"></table></div>
<p id="txt-a1"></p>

<h3>1b. Formas mais flexíveis não melhoram</h3>
<p>Os mesmos 26 atributos alimentam modelos cada vez mais flexíveis. Os hiperparâmetros de cada um foram escolhidos no conjunto de validação, e o teste só foi usado no fim.</p>
<div class="card">
  <div class="titulo-g">Erro no teste após a discretização (p.p., métrica da Tabela 4)</div>
  <div class="grafico" id="g-a2"></div>
</div>
<div class="tabela-wrap"><table id="tab-a2"></table></div>
<p id="txt-a2"></p>
<div class="card">
  <div class="titulo-g">Ridge linear: estimativa média por nível, no teste</div>
  <div class="grafico" id="g-cal"></div>
</div>

<h2>2. Estacionariedade: o resumo do registro basta</h2>
<div class="citacao">“Como a excitação é estacionária em cada simulação, a média e o desvio dos coeficientes ao longo do registro já resumem o sinal.”</div>
<p>Foram simuladas <b id="n-a3"></b> viagens novas (4 classes, 4 perfis e 6 níveis, a 60 km/h) e guardados os coeficientes de cada um dos <b id="q-a3"></b> quadros de 5 s. Se o sinal fosse não estacionário, a primeira metade do registro diferiria da segunda.</p>
<div class="card">
  <div class="titulo-g">c0 quadro a quadro, classe B, mesmo perfil, três níveis</div>
  <div class="nota-g">O valor oscila de um quadro para outro, mas sem tendência. A separação entre os níveis aparece na média.</div>
  <div class="grafico" id="g-a3"></div>
</div>
<div class="tabela-wrap"><table id="tab-a3"></table></div>
<p id="txt-a3"></p>
<h3>2b. Média ou desvio: onde está a informação</h3>
<div class="tabela-wrap"><table id="tab-a4"></table></div>
<p id="txt-a4"></p>

<h2>3. Sobreajuste: o flexível decora o treino</h2>
<div class="citacao">“Modelos mais flexíveis podem ajustar melhor o treino, mas, com 108 registros por combinação de classe de via e nível de integridade, parte do que ajustam é a variação aleatória de cada perfil de via, que não se repete no teste.”</div>

<h3>3a. Treino contra teste</h3>
<div class="card">
  <div class="titulo-g">F1 macro no treino e no teste</div>
  <div class="grafico" id="g-b1"></div>
</div>
<p id="txt-b1"></p>

<h3>3b. Curva de aprendizado</h3>
<p>Mesmo teste (6 realizações), treino com 3 a 18 realizações sorteadas, 5 sorteios por tamanho.</p>
<div class="card">
  <div class="titulo-g">Erro no teste (p.p.) conforme o número de realizações de treino</div>
  <div class="grafico" id="g-b2"></div>
</div>
<details><summary>Tabela da curva de aprendizado</summary><div class="tabela-wrap"><table id="tab-b2"></table></div></details>
<p id="txt-b2"></p>

<h3>3c. O que o flexível aprende do perfil</h3>
<p>Se um modelo usa a variação própria de cada perfil, ele melhora quando o mesmo perfil aparece no treino e no teste. Para medir isso, a partição por realização foi comparada com uma partição aleatória por simulação, com os mesmos tamanhos e 5 sorteios cada.</p>
<div class="card">
  <div class="titulo-g">Erro no teste (p.p.): partição aleatória contra por realização</div>
  <div class="grafico" id="g-b3"></div>
</div>
<p id="txt-b3"></p>

<h3>3d. A PINN e o limite do treino</h3>
<div class="citacao">“A PINN cai de 0,765 para 0,597 e não alcança, nem no treino, o F1 de 0,832 do Ridge, pois, com poucos dados, a rede não chega a encontrar a relação que o modelo linear obtém diretamente.”</div>
<p>A PINN da Tabela 4 é treinada por 400 épocas fixas, sem ajuste. Aqui ela foi treinada com o mesmo código, a mesma semente e o mesmo otimizador, e avaliada de 50 a 3.200 épocas.</p>
<div class="card">
  <div class="titulo-g">F1 macro da PINN conforme o número de épocas</div>
  <div class="grafico" id="g-b4"></div>
</div>
<div class="tabela-wrap"><table id="tab-b4"></table></div>
<p id="txt-b4"></p>

<h2>4. A penalização não é o que importa</h2>
<div class="citacao">“A vantagem vem da forma linear, e não da penalização, já que a validação cruzada escolheu o menor valor da grade, α = 0,01, e um valor ainda menor altera o erro em 0,001 ponto percentual.”</div>
<div class="card">
  <div class="titulo-g">Raiz do erro quadrático médio (p.p.) conforme α</div>
  <div class="nota-g">“Deixa um de fora” é a validação cruzada interna do RidgeCV, no treino. A faixa sombreada é a grade usada no TCC.</div>
  <div class="grafico" id="g-c1"></div>
</div>
<div class="tabela-wrap"><table id="tab-c1"></table></div>
<p id="txt-c1"></p>

<h2>5. Ajustes sugeridos para o texto da 6.1</h2>
<div id="propostas"></div>

<h2>6. Como reproduzir</h2>
<p>Tudo está nesta pasta: <code>analise.py</code> gera <code>resultados.json</code> em cerca de 4 min (<code>python analise.py</code>, ou <code>python analise.py B4</code> para refazer só uma etapa), e <code>montar_html.py</code> gera esta página. Nada no TCC é alterado. As simulações novas da seção 2 usam o simulador e o extrator do sistema final (<code>pipeline_final/</code>).</p>
</main>

<script id="dados" type="application/json">__DADOS__</script>
<script>__GRAFICOS__</script>
<script>
const R = JSON.parse(document.getElementById("dados").textContent);
const f = (v, d = 3) => fmtBR(v, d);
const COR = { "Ridge": "var(--s1)", "RF regressão": "var(--s2)", "RF classificação": "var(--s3)", "Logística": "var(--s4)", "PINN": "var(--s5)" };
const NOME = { "Ridge": "Ridge (regressão)", "RF regressão": "Random Forest (regressão)", "RF classificação": "Random Forest (classificação)", "Logística": "Regressão logística", "PINN": "PINN (classificação)" };
function tabela(id, cab, linhas, num) {
  const t = document.getElementById(id);
  t.innerHTML = "<thead><tr>" + cab.map((c, i) => `<th class="${num.includes(i) ? "n" : ""}">${c}</th>`).join("") + "</tr></thead><tbody>" +
    linhas.map((l) => `<tr class="${l.dest ? "dest" : ""}">` + l.c.map((c, i) => `<td class="${num.includes(i) ? "n" : ""}">${c}</td>`).join("") + "</tr>").join("") + "</tbody>";
}
const SELO = { ok: '<span class="selo ok"><i>✓</i>Confirmada</span>', parcial: '<span class="selo parcial"><i>!</i>Em parte</span>', nao: '<span class="selo nao"><i>✕</i>Não se sustenta</span>' };

function desenhar() {
  // ---------------- resumo
  const b4 = R.B4, pinn400 = b4.find((r) => r.epocas === 400), pinnMax = b4[b4.length - 1];
  const rid = R.R0.reproducao.find((r) => r.modelo === "Ridge");
  const b3 = (m, p) => R.B3.find((r) => r.modelo === m && r.particao === p);
  const a4 = R.A4;
  tabela("tab-resumo", ["Afirmação da 6.1", "Resultado", "Evidência"], [
    { c: ["A degradação muda os coeficientes de forma monotônica e gradual", SELO.ok, `c0 médio é monotônico em ${f(100 * R.A1.tabela[0].frac_monotonico, 1)} % dos ${R.A1.n_grupos} perfis; as curvas médias são quase retas (R² ≥ ${f(Math.min(...Object.values(R.A1.curvas).map((c) => c.r2_linear)), 2)})`] },
    { c: ["Uma combinação linear consegue acompanhar", SELO.ok, `polinomial de grau 2 empata (EAM contínuo ${f(R.A2.modelos[1].mae_cont)} contra ${f(R.A2.modelos[0].mae_cont)} p.p.) com 14 vezes mais parâmetros; kernel, MLP e RF ficam piores`] },
    { c: ["A média e o desvio ao longo do registro resumem o sinal", SELO.ok, `sem deriva entre as metades do registro; a informação está nas médias (só médias: ${f(a4[1].mae_cont)} p.p.; só desvios: ${f(a4[2].mae_cont)} p.p.)`] },
    { c: ["Modelos flexíveis ajustam o treino e caem no teste", SELO.ok, `RF classificação: F1 1,000 → 0,605; o Ridge estabiliza com 6 a 9 realizações de treino, os flexíveis ainda melhoram com 18`] },
    { c: ["Parte do que ajustam é a variação de cada perfil", SELO.parcial, `RF regressão melhora ${f(b3("RF regressão", "por realização").erro - b3("RF regressão", "aleatória").erro, 2)} p.p. quando o perfil aparece no treino; o RF classificação não`] },
    { c: ["A PINN não alcança, nem no treino, o F1 do Ridge", SELO.nao, `é efeito das 400 épocas: com ${pinnMax.epocas.toLocaleString("pt-BR")} épocas o F1 de treino chega a ${f(pinnMax.f1_treino)}, mas o de teste fica em ${f(pinnMax.f1_teste)}, abaixo dos ${f(rid.f1)} do Ridge`] },
    { c: ["A vantagem vem da forma linear, e não da penalização", SELO.ok, `de α = 10⁻⁶ a 10⁻² o erro de teste não muda; mínimos quadrados sem penalização dão o mesmo ${f(R.C1.ols.mae_cont)} p.p.`] },
  ], []);

  // ---------------- R0
  const tcc = {}; R.R0.tcc.forEach((r) => (tcc[r.modelo] = r));
  const mapa = { "Ridge": "Ridge (regressão)", "RF regressão": "Random Forest (regressão)", "RF classificação": "Random Forest (classificação)", "Logística": "Regressão logística", "PINN": "PINN (classificação ordinal)" };
  tabela("tab-r0", ["Modelo", "Erro (p.p.) TCC", "Erro reproduzido", "F1 teste TCC", "F1 reproduzido", "F1 treino TCC", "F1 treino reproduzido"],
    R.R0.reproducao.map((r) => { const t = tcc[mapa[r.modelo]]; return { dest: r.modelo === "Ridge", c: [NOME[r.modelo], f(t.erro_pp), f(r.erro_pp), f(t.f1), f(r.f1), f(t.f1_treino), f(r.f1_treino)] }; }), [1, 2, 3, 4, 5, 6]);

  // ---------------- A1
  document.getElementById("n-grupos").textContent = R.A1.n_grupos;
  const cA1 = ["var(--s1)", "var(--s2)", "var(--s3)", "var(--s4)"];
  graficoLinhas("g-a1", {
    titulo: "Mudança pareada dos atributos", altura: 300, rotX: "Integridade da suspensão (%)", rotY: "Mudança (desvios-padrão)",
    xMin: 50, xMax: 100, ticksX: [50, 60, 70, 80, 90, 100], fmtY: (v) => f(v, 2), fmtTip: (v) => f(v, 3),
    series: Object.entries(R.A1.curvas).map(([k, c], i) => ({ nome: k, cor: cA1[i], pontos: c.niveis.map((x, j) => ({ x, y: c.delta[j] })) })),
  });
  tabela("tab-a1", ["Atributo", "ρ mediano", "Perfis monotônicos", "Perfis com |ρ| ≥ 0,9", "Efeito 100 → 50 % / dispersão entre perfis"],
    R.A1.tabela.map((r) => ({ c: [r.atributo, f(r.rho_mediana, 2), f(100 * r.frac_monotonico, 1) + " %", f(100 * r.frac_rho09, 1) + " %", f(r.efeito_sobre_ruido, 2)] })), [1, 2, 3, 4]);
  const medias = R.A1.tabela.filter((r) => r.atributo.includes("média") && Math.abs(r.rho_mediana) > 0.999).length;
  document.getElementById("txt-a1").innerHTML = `<b>Leitura.</b> ${medias} das 10 médias têm ρ mediano igual a ±1, ou seja, mudam sempre na mesma direção com a degradação. A mudança média é quase uma reta (R² entre ${f(Math.min(...Object.values(R.A1.curvas).map((c) => c.r2_linear)), 3)} e ${f(Math.max(...Object.values(R.A1.curvas).map((c) => c.r2_linear)), 4)}). Isso é exatamente o que uma combinação linear consegue seguir. Dois detalhes reforçam o resto do texto. Os desvios ao longo do registro não têm direção (ρ perto de 0). E o efeito de 100 % a 50 % em cada atributo é só 0,2 a 0,3 vezes a dispersão entre perfis, então nenhum atributo sozinho estima a integridade: é preciso combinar vários, e é isso que a regressão faz.`;

  // ---------------- A2
  const a2 = R.A2.modelos;
  graficoBarras("g-a2", { titulo: "Erro por forma de modelo", rotX: "Erro após discretização (p.p.)", nomeValor: "erro", fmt: (v) => f(v, 0), fmtVal: (v) => f(v, 3),
    linhas: a2.map((r) => ({ rotulo: r.modelo, valor: r.erro_pp, destaque: r.modelo === "Ridge linear", extra: `<div>EAM contínuo: <b>${r.mae_cont != null ? f(r.mae_cont) : "–"}</b> p.p.</div><div>F1 treino → teste: <b>${f(r.f1_treino)} → ${f(r.f1)}</b></div>` })) });
  tabela("tab-a2", ["Modelo", "Erro discretizado (p.p.)", "F1 teste", "F1 treino", "EAM contínuo (p.p.)", "RMSE contínuo (p.p.)", "Parâmetros / ajuste"],
    a2.map((r) => ({ dest: r.modelo === "Ridge linear", c: [r.modelo, f(r.erro_pp), f(r.f1), f(r.f1_treino), f(r.mae_cont), f(r.rmse_cont),
      r.n_param ? `${r.n_param} coeficientes` + (r.alfa ? `, α = ${f(r.alfa, 3)}` : "") : r.gamma ? `α = ${f(r.alfa, 2)}, γ = ${f(r.gamma, 3)}` : r.camadas ? `camadas ${r.camadas}` : "400 árvores"] })), [1, 2, 3, 4, 5]);
  const pol = a2[1];
  document.getElementById("txt-a2").innerHTML = `<b>Leitura.</b> O polinomial de grau 2, com todos os produtos entre pares de atributos (${pol.n_param} coeficientes contra 27), é o único que se aproxima do linear. Ele tem o mesmo EAM contínuo (${f(pol.mae_cont)} p.p.) e erro discretizado ${f(a2[0].erro_pp - pol.erro_pp, 3)} p.p. menor, mas RMSE maior (${f(pol.rmse_cont)} contra ${f(a2[0].rmse_cont)}) e F1 de treino de ${f(pol.f1_treino)}, sinal de que já decora o treino. O kernel RBF, a rede neural (MLP) e o Random Forest erram mais. Os termos não lineares, portanto, não acrescentam informação: a relação que existe é a linear.`;
  const cal = R.A2.calibracao_ridge;
  graficoLinhas("g-cal", { titulo: "Calibração do Ridge", altura: 260, rotX: "Integridade real (%)", rotY: "Estimativa média (%)", xMin: 50, xMax: 100, yMin: 45, yMax: 105, ticksX: [50, 60, 70, 80, 90, 100],
    fmtY: (v) => f(v, 0), fmtTip: (v) => f(v, 1),
    series: [{ nome: "Ideal (estimativa = real)", cor: "var(--text-muted)", marcas: false, pontos: [{ x: 50, y: 50 }, { x: 100, y: 100 }] },
             { nome: "Ridge, média no teste", cor: "var(--s1)", pontos: cal.map((c) => ({ x: c.nivel, y: c.media })) }] });

  // ---------------- A3
  document.getElementById("n-a3").textContent = R.A3.n_registros;
  document.getElementById("q-a3").textContent = R.A3.n_quadros;
  const tr = R.A3.trajetoria_c0;
  graficoLinhas("g-a3", { titulo: "c0 por quadro", altura: 280, rotX: "Centro do quadro (s)", rotY: "c0", xMin: 2.5, xMax: 27.5, ticksX: [5, 10, 15, 20, 25],
    fmtX: (v) => f(v, 0), fmtXTip: (v) => f(v, 1), fmtY: (v) => f(v, 1), fmtTip: (v) => f(v, 2),
    series: [["100", "var(--q1)"], ["70", "var(--q2)"], ["50", "var(--q3)"]].map(([k, c]) => ({ nome: `Integridade ${k} %`, cor: c, pontos: tr.t.map((x, i) => ({ x, y: tr.series[k][i] })) })) });
  tabela("tab-a3", ["Coeficiente", "Deriva entre metades", "Passo entre níveis vizinhos", "Deriva / passo"],
    R.A3.tabela.map((r) => ({ c: [r.coef, f(r.deriva_mediana), f(r.passo_nivel_mediano), f(r.razao, 2)] })), [1, 2, 3]);
  document.getElementById("txt-a3").innerHTML = `<b>Leitura.</b> “Deriva” é a diferença entre a média dos 5 primeiros e a dos 5 últimos quadros do mesmo registro; “passo” é a diferença entre as médias de dois níveis vizinhos (10 p.p.) no mesmo perfil. Nos coeficientes que mais carregam a degradação (c0, c4, c5 e c6) a deriva é de 16 % a 32 % do passo de um nível: o registro não muda ao longo do tempo, e a média de todos os quadros reduz a oscilação quadro a quadro. Em c2 e c3 a razão passa de 1, mas esses são justamente os coeficientes que quase não variam com a integridade (seção 1a).`;
  tabela("tab-a4", ["Atributos no Ridge (com v, v² e classe)", "EAM contínuo (p.p.)", "Erro discretizado (p.p.)", "F1 teste"],
    a4.map((r, i) => ({ dest: i === 0, c: [r.atributos, f(r.mae_cont), f(r.erro_pp), f(r.f1)] })), [1, 2, 3]);
  document.getElementById("txt-a4").innerHTML = `<b>Leitura.</b> Só as médias já dão ${f(a4[1].mae_cont)} p.p.; os desvios acrescentam ${f(a4[1].mae_cont - a4[0].mae_cont, 3)} p.p. de melhora. Só os desvios não estimam nada (F1 ${f(a4[2].f1)}, abaixo do acaso de 0,167). A frase da 6.1 está correta, mas quem resume o sinal é, sobretudo, a média.`;

  // ---------------- B1
  const rep = R.R0.reproducao;
  graficoHalteres("g-b1", { titulo: "F1 treino e teste", nomeA: "Treino", nomeB: "Teste", dominio: [0.5, 1.0], fmt: (v) => f(v, 1), rotX: "F1 macro",
    linhas: rep.map((r) => ({ rotulo: NOME[r.modelo], a: r.f1_treino, b: r.f1, destaque: r.modelo === "Ridge" })) });
  document.getElementById("txt-b1").innerHTML = `<b>Leitura.</b> O Random Forest classificador acerta todo o treino (F1 1,000) e cai para ${f(rep[2].f1)} no teste; o de regressão vai de ${f(rep[1].f1_treino)} a ${f(rep[1].f1)}. O Ridge perde só ${f(rep[0].f1_treino - rep[0].f1)}. A distância entre os dois pontos de cada linha é o sobreajuste da Tabela 4.`;

  // ---------------- B2
  const ms = ["Ridge", "RF regressão", "RF classificação", "Logística"];
  graficoLinhas("g-b2", { titulo: "Curva de aprendizado", altura: 320, rotX: "Realizações de via no treino", rotY: "Erro no teste (p.p.)", xMin: 3, xMax: 18, ticksX: [3, 6, 9, 12, 15, 18], yMin: 0,
    fmtY: (v) => f(v, 0), fmtTip: (v) => f(v, 2) + " p.p.",
    series: ms.map((m) => ({ nome: NOME[m], cor: COR[m], pontos: R.B2.filter((r) => r.modelo === m).map((r) => ({ x: r.k, y: r.erro_teste })) })) });
  const ks = [3, 6, 9, 12, 15, 18], g2 = (m, k) => R.B2.find((r) => r.modelo === m && r.k === k);
  tabela("tab-b2", ["Modelo"].concat(ks.map((k) => k + " real.")), ms.map((m) => ({ c: [NOME[m]].concat(ks.map((k) => f(g2(m, k).erro_teste, 2) + (k < 18 ? ` ± ${f(g2(m, k).dp, 2)}` : ""))) })), [1, 2, 3, 4, 5, 6]);
  document.getElementById("txt-b2").innerHTML = `<b>Leitura.</b> O Ridge cai de ${f(g2("Ridge", 3).erro_teste, 2)} para ${f(g2("Ridge", 6).erro_teste, 2)} p.p. com 6 realizações e praticamente para aí (${f(g2("Ridge", 18).erro_teste, 2)} com 18): tem pouco a aprender além da tendência. Os flexíveis continuam melhorando até o fim (RF classificação de ${f(g2("RF classificação", 3).erro_teste, 2)} para ${f(g2("RF classificação", 18).erro_teste, 2)}), sinal de que precisariam de mais dados. Com as 18 realizações disponíveis, o RF tem erro de treino zero e de teste acima de 5 p.p. Isso confirma “com poucos dados”.`;

  // ---------------- B3
  graficoHalteres("g-b3", { titulo: "Partição aleatória contra por realização", nomeA: "Aleatória (perfil nos dois lados)", nomeB: "Por realização (perfil inédito)", dominio: [0, 7], fmt: (v) => f(v, 0), rotX: "Erro no teste (p.p.)",
    fmtTip: (v) => f(v, 2) + " p.p.", fmtDif: (v) => (v >= 0 ? "+" : "−") + f(Math.abs(v), 2),
    linhas: ms.map((m) => ({ rotulo: NOME[m], a: b3(m, "aleatória").erro, b: b3(m, "por realização").erro, destaque: m === "Ridge" })) });
  const dRF = b3("RF regressão", "por realização").erro - b3("RF regressão", "aleatória").erro, dR = b3("Ridge", "por realização").erro - b3("Ridge", "aleatória").erro;
  document.getElementById("txt-b3").innerHTML = `<b>Leitura.</b> O número à direita é quanto o erro sobe quando o perfil do teste é inédito. O Random Forest de regressão é o que mais depende do perfil: perde ${f(dRF, 2)} p.p. (${f(100 * dRF / b3("RF regressão", "aleatória").erro, 0)} %), contra ${f(dR, 2)} p.p. do Ridge. O Random Forest classificador e a logística não melhoram com o perfil compartilhado, então o seu erro vem de outra causa, a falta de dados (seção 3b). A afirmação vale para o RF de regressão, não para todos os flexíveis.`;

  // ---------------- B4
  graficoLinhas("g-b4", { titulo: "PINN por épocas", altura: 300, xLog: true, rotX: "Épocas de treino", rotY: "F1 macro", xMin: 50, xMax: 3200, yMin: 0, yMax: 1.05,
    ticksX: [50, 100, 200, 400, 800, 1600, 3200], fmtX: (v) => f(v, 0), fmtY: (v) => f(v, 2), fmtTip: (v) => f(v, 3),
    refs: [{ y: rid.f1, rotulo: `Ridge, teste: ${f(rid.f1)} (treino ${f(rid.f1_treino)})`, cor: "var(--s1)" }],
    destaques: [{ x: 400, y: pinn400.f1_treino, cor: "var(--text-primary)", rotulo: "Tabela 4: 400 épocas", dx: 10, dy: 20 }],
    series: [{ nome: "PINN, treino", cor: "var(--text-muted)", oco: true, pontos: b4.map((r) => ({ x: r.epocas, y: r.f1_treino })) },
             { nome: "PINN, teste", cor: "var(--s5)", pontos: b4.map((r) => ({ x: r.epocas, y: r.f1_teste })) }] });
  tabela("tab-b4", ["Épocas", "F1 treino", "F1 teste", "Erro no teste (p.p.)"], b4.map((r) => ({ dest: r.epocas === 400, c: [r.epocas.toLocaleString("pt-BR"), f(r.f1_treino), f(r.f1_teste), f(r.erro_teste)] })), [0, 1, 2, 3]);
  const passa = b4.find((r) => r.f1_treino > rid.f1_treino);
  document.getElementById("txt-b4").innerHTML = `<b>Leitura.</b> Com ${passa.epocas.toLocaleString("pt-BR")} épocas a PINN já passa o F1 de treino do Ridge (${f(passa.f1_treino)} contra ${f(rid.f1_treino)}), e com ${pinnMax.epocas.toLocaleString("pt-BR")} chega a ${f(pinnMax.f1_treino)}. A rede, portanto, <i>consegue</i> ajustar o treino; os 0,765 da Tabela 4 são um limite do treinamento curto, não da quantidade de dados. No teste ela melhora até ${f(pinnMax.f1_teste)} (erro de ${f(pinnMax.erro_teste, 2)} p.p.) e continua abaixo do Ridge (${f(rid.f1)}, ${f(rid.erro_pp, 2)} p.p.), com sobreajuste de ${f(pinnMax.f1_treino - pinnMax.f1_teste, 2)}. A conclusão (Ridge melhor) se mantém e fica mais forte; o motivo escrito no texto é que precisa mudar.`;

  // ---------------- C1
  const v = R.C1.varredura;
  graficoLinhas("g-c1", { titulo: "Varredura de alfa", altura: 300, xLog: true, rotX: "α (penalização)", rotY: "RMSE (p.p.)", xMin: 1e-6, xMax: 1e4, yMin: 0,
    fmtX: (x) => (x >= 1 ? f(x, 0) : "10" + String(Math.round(Math.log10(x))).replace("-", "⁻").replace(/\d/g, (d) => "⁰¹²³⁴⁵⁶⁷⁸⁹"[d])), fmtXTip: (x) => x.toExponential(1).replace(".", ","), fmtY: (x) => f(x, 0), fmtTip: (x) => f(x, 3) + " p.p.",
    faixas: [{ x0: R.C1.grade[0], x1: R.C1.grade[1], rotulo: "grade do TCC" }],
    destaques: [{ x: 0.01, y: v.find((r) => Math.abs(r.alfa - 0.01) < 1e-9).rmse_cont, cor: "var(--s1)", rotulo: "α = 0,01 (escolhido)" }],
    series: [{ nome: "Validação cruzada “deixa um de fora” (treino)", cor: "var(--text-muted)", oco: true, marcas: false, pontos: v.map((r) => ({ x: r.alfa, y: r.loo_rmse })) },
             { nome: "Teste", cor: "var(--s1)", marcas: false, pontos: v.map((r) => ({ x: r.alfa, y: r.rmse_cont })) }] });
  const sel = [1e-6, 1e-4, 1e-2, 1e-1, 1, 10, 100, 1000];
  tabela("tab-c1", ["α", "EAM contínuo (p.p.)", "Erro discretizado (p.p.)", "F1 teste"],
    [{ c: ["0 (mínimos quadrados)", f(R.C1.ols.mae_cont, 4), f(R.C1.ols.erro_pp), f(R.C1.ols.f1)] }].concat(
      sel.map((a) => { const r = v.find((q) => Math.abs(Math.log10(q.alfa) - Math.log10(a)) < 1e-6); return { dest: a === 0.01, c: [a.toLocaleString("pt-BR", { maximumSignificantDigits: 3 }), f(r.mae_cont, 4), f(r.erro_pp), f(r.f1)] }; })), [1, 2, 3]);
  document.getElementById("txt-c1").innerHTML = `<b>Leitura.</b> De α = 10⁻⁶ até 10⁻² as duas curvas são planas e iguais à regressão sem penalização (EAM ${f(R.C1.ols.mae_cont, 4)} p.p.). A penalização só começa a importar acima de 0,1, e sempre para pior. Como a validação cruzada escolhe o menor α da grade, o modelo final é, na prática, uma regressão linear comum. O ganho vem da forma linear.`;

  // ---------------- propostas
  document.getElementById("propostas").innerHTML = `
  <p>Quase tudo da 6.1 se confirma. A frase da PINN é a única que os dados contradizem, e há duas nuances opcionais.</p>
  <div class="card"><div class="titulo-g">1. Frase da PINN (necessária)</div>
  <div class="proposta"><span class="risc">A PINN cai de 0,765 para 0,597 e não alcança, nem no treino, o F1 de 0,832 do <i>Ridge</i>, pois, com poucos dados, a rede não chega a encontrar a relação que o modelo linear obtém diretamente.</span><br>
  A PINN, treinada por 400 épocas, cai de 0,765 para 0,597; com mais épocas, ela ajusta o treino, mas continua abaixo do <i>Ridge</i> no teste.</div>
  <p class="nota-g">Versão com números, se houver espaço: “…com 3.200 épocas, chega a ${f(pinnMax.f1_treino)} no treino e a ${f(pinnMax.f1_teste)} no teste, ainda abaixo do <i>Ridge</i>.”</p></div>
  <div class="card"><div class="titulo-g">2. Média e desvio (opcional)</div>
  <div class="proposta">…a média <span class="risc">e o desvio</span> dos coeficientes ao longo do registro já <span class="risc">resumem</span> resume o sinal, e o desvio acrescenta pouco.</div>
  <p class="nota-g">Só médias: ${f(a4[1].mae_cont)} p.p.; médias e desvios: ${f(a4[0].mae_cont)} p.p.</p></div>
  <div class="card"><div class="titulo-g">3. Variação de cada perfil (opcional)</div>
  <p>A frase “parte do que ajustam é a variação aleatória de cada perfil de via” vale para o Random Forest de regressão (seção 3c). Para o classificador, o problema principal é a falta de dados (seção 3b). O texto pode ficar como está, porque diz “parte”.</p></div>`;
}
desenhar();
let _t; window.addEventListener("resize", () => { clearTimeout(_t); _t = setTimeout(desenhar, 150); });
</script>
</body>
</html>
"""

saida = AQUI / "estudo_6-1.html"
saida.write_text(HTML.replace("__DADOS__", json.dumps(R, ensure_ascii=False, allow_nan=False)).replace("__GRAFICOS__", JS), encoding="utf-8")
print("ok", saida, f"{saida.stat().st_size / 1024:.0f} KB")
