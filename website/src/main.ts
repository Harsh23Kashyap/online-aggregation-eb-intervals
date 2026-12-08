import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Fact { label: string; claim: string; value: string; source: string[] }
interface Checkpoint { n: string; value: string | null; claim: string | null; source: string | null }
interface Case { id: string; table: string; method: string; setting: string; setting_claim: string; facts: Fact[]; coverage: Checkpoint[] }
interface Chart { lowvar_median: number; lowvar_min: number; lowvar_max: number; maxvar_median: number }
type Data = StudyData & { cases: Case[]; chart: Chart; results_sha256: string };

const PREFS_KEY = "online-aggregation-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function claimP(data: Data, id: string): string {
  const c = data.claims.find((x) => x.id === id) as { id: string; text: string; label?: string };
  return `<p class="claim">${esc(c.text)} <span class="tag">${esc(c.id)}, ${esc(c.label ?? "")}</span></p>`;
}

// The ruler only labels values that appear in claims.json: the two reference ticks and the measured medians and range.
function ruler(chart: Chart, only?: "lowvar" | "maxvar"): string {
  const max = 5;
  const x = (v: number) => 24 + (v / max) * 552;
  const showLow = only !== "maxvar";
  const showMax = only !== "lowvar";
  const parts: string[] = [];
  parts.push(`<line class="axis" x1="24" y1="64" x2="576" y2="64"/>`);
  for (let t = 0; t <= max; t++) parts.push(`<line class="minor" x1="${x(t)}" y1="60" x2="${x(t)}" y2="68"/>`);
  parts.push(`<line class="ref" x1="${x(1)}" y1="20" x2="${x(1)}" y2="76"/><text class="lbl" x="${x(1)}" y="94" text-anchor="middle">1.0 break-even</text>`);
  parts.push(`<line class="ref dashed" x1="${x(2)}" y1="20" x2="${x(2)}" y2="76"/><text class="lbl" x="${x(2)}" y="112" text-anchor="middle">2.0 target</text>`);
  if (showLow) {
    parts.push(`<line class="range" x1="${x(chart.lowvar_min)}" y1="40" x2="${x(chart.lowvar_max)}" y2="40"/>`);
    parts.push(`<line class="range" x1="${x(chart.lowvar_min)}" y1="34" x2="${x(chart.lowvar_min)}" y2="46"/><line class="range" x1="${x(chart.lowvar_max)}" y1="34" x2="${x(chart.lowvar_max)}" y2="46"/>`);
    parts.push(`<circle class="mark-accent" cx="${x(chart.lowvar_median)}" cy="40" r="6"/>`);
    parts.push(`<text class="lbl strong" x="${x(chart.lowvar_median)}" y="24" text-anchor="middle">4.470</text>`);
  }
  if (showMax) {
    parts.push(`<circle class="mark-ink" cx="${x(chart.maxvar_median)}" cy="52" r="6"/>`);
    parts.push(`<text class="lbl" x="${x(chart.maxvar_median) - 10}" y="40" text-anchor="end">0.837</text>`);
  }
  const title = only ? "Ratio of tuples, one case" : "Median times fewer tuples than equation (1), low-variance table 4.470 with range 4.294 to 4.640, maximum-variance table 0.837";
  return `<svg class="ruler" viewBox="0 0 600 124" role="img" aria-label="${esc(title)}"><title>${esc(title)}</title>${parts.join("")}</svg>`;
}

function render(data: Data): void {
  const prefs = readPrefs(PREFS_KEY, { selected: "lowvar-eb", compare: "lowvar-eq1" });
  const ids = data.cases.map((c) => c.id);
  let selected = ids.includes(prefs.selected) ? prefs.selected : "lowvar-eb";
  let compare = ids.includes(prefs.compare) ? prefs.compare : "lowvar-eq1";
  const byId = (id: string) => data.cases.find((c) => c.id === id)!;
  const saved = byId("lowvar-eb");

  app.innerHTML = `
  <section class="lead" aria-labelledby="q">
    <p class="kicker">A reproduction and one extension of Online Aggregation (SIGMOD 1997)</p>
    <h1 id="q">How many tuples must a small group read before its running average is known to within 0.05?</h1>
    <div class="lead-split">
      <div class="lead-paper">
        <h2 class="h-small">What the paper showed</h2>
        <p>Online aggregation returns a running answer to an aggregate query, with a confidence interval that shrinks as tuples arrive. On the paper's Query 5, index striding narrows the small group's interval faster than a sequential scan in random order (Figures 6 and 7).</p>
        <p>Our reimplementation of equation (1) kept that ordering in 280 of 280 comparisons.</p>
      </div>
      <div class="lead-ours">
        <h2 class="h-small">What we measured, group S on a low-variance synthetic table</h2>
        <ol class="readout" aria-label="Printed readout of the two results">
          <li class="row row-accent"><span class="row-name">Empirical Bernstein interval</span><span class="row-fig">4.470 times fewer tuples</span><span class="row-note">median over 1,825 orderings, coverage 1,825 of 1,825</span></li>
          <li class="row"><span class="row-name">Control: equation (1)</span><span class="row-fig">11,805 tuples</span><span class="row-note">for half-width 0.05, whatever the data</span></li>
        </ol>
        <div class="saved">
          <p class="h-small">Saved case: ${esc(saved.table)}, ${esc(saved.method)}</p>
          <p class="mono">Range over orderings ${esc(saved.facts[2].value)}; coverage at n = ${esc(saved.coverage[3].n)}: ${esc(saved.coverage[3].value ?? "")}</p>
        </div>
        <p><a class="action" href="#bench" id="inspect">Inspect this case in the bench</a></p>
      </div>
    </div>
  </section>

  <section class="half" aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: Query 5, group S, equations (1) and (3)</h2>
    <p>The paper asks a database to show its answer while it runs, so a user can stop a query once the interval is narrow enough. Equation (1) is a conservative interval that holds for any data inside known bounds; equation (3) is a large-sample interval with no finite-sample guarantee. Index striding reads tuples round-robin across groups, so a small group gets its share early instead of waiting for a scan to reach it.</p>
    <h3>Baseline: our equation (1) against Figures 6 and 7</h3>
    ${claimP(data, "C8")}
    <p>The paper plots half-width against seconds on its own hardware; we plot against tuples retrieved, so timings were not compared. The original enrollment table is not public, so the runs use a synthetic table with the paper's row count and group sizes.</p>
    ${claimP(data, "C7")}
  </section>

  <section class="half" aria-labelledby="ours-h">
    <h2 id="ours-h">Our extension: an empirical Bernstein interval for group S</h2>
    <p>The paper's equation (1) uses only the bounds of the column, so it needs the same number of tuples whatever the spread of the values. An empirical Bernstein interval also uses the observed variance. We asked how many fewer tuples it needs to reach half-width 0.05 under equal-weight index striding, and checked that it still covers the true mean.</p>
    <h3>Low-variance table: standard deviation 0.599</h3>
    ${claimP(data, "C1")}
    ${claimP(data, "C2")}
    ${claimP(data, "C3")}
    <h3>Control on the low-variance table: equation (1)</h3>
    ${claimP(data, "C4")}
    <h3>Maximum-variance table: grades 0 or 4 only, standard deviation 1.889</h3>
    ${claimP(data, "C5")}
    ${claimP(data, "C10")}
    <h3>Measured ratio on both tables</h3>
    <figure class="chart">
      <div class="scroll-region" role="region" aria-label="Ratio ruler chart" tabindex="0">${ruler(data.chart)}</div>
      <figcaption>Median times fewer tuples than equation (1) to reach half-width 0.05 for group S, over 1,825 orderings per table. Violet: low-variance table, median 4.470, bracket from 4.294 to 4.640. Ink: maximum-variance table, median 0.837. Left of the 1.0 tick the empirical Bernstein interval needs more tuples than equation (1).</figcaption>
    </figure>
    <h3>Against the sealed protocol</h3>
    ${claimP(data, "C6")}
    <h3>Large-sample interval on the low-variance table: equation (3)</h3>
    ${claimP(data, "C9")}
  </section>

  <section class="bench" id="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Case bench: one interval on one table</h2>
    <p>Pick a case to read its saved evidence, compare it with a second case, step through the four checkpoints and export a note that the bundled checker accepts.</p>
    <div class="bench-grid">
      <div class="cases" role="group" aria-label="Cases">
        ${data.cases.map((c) => `<button type="button" class="case" data-case="${c.id}" aria-pressed="false"><span class="case-table">${esc(c.table)}</span><span class="case-method">${esc(c.method)}</span></button>`).join("")}
      </div>
      <div class="sheet" id="evidence" aria-live="polite"></div>
    </div>
    <div class="steps">
      <h3>Coverage at each checkpoint</h3>
      <p class="controls"><button type="button" id="play">Play checkpoints</button> <button type="button" id="pause">Pause</button> <button type="button" id="reset">Reset</button> <span id="playstate" class="mono">paused</span></p>
      <p id="checkpoint" class="mono" aria-live="polite"></p>
    </div>
    <div class="compare">
      <h3>Compare</h3>
      <label for="compare">Second case</label>
      <select id="compare">${data.cases.map((c) => `<option value="${c.id}">${esc(c.table)}, ${esc(c.method)}</option>`).join("")}</select>
      <div class="scroll-region" role="region" aria-label="Comparison table" tabindex="0" id="compare-out"></div>
    </div>
    <p class="controls"><button type="button" id="export">Export case note (JSON)</button></p>
    <p class="fine">The note carries the data hash, the claim ids and every value shown for the two cases. Check it with <code>python3 website/tools/check_export.py note.json</code>.</p>
  </section>

  <section class="more" aria-label="Methods, evidence and sources">
    <details>
      <summary>Methods and limits</summary>
      <p>Grades lie in bounds 0 to 4 and p = 0.95. The ratio for one ordering is 11,805 divided by the tuple count at which the empirical Bernstein half-width first reaches 0.05. Both tables are synthetic; the saving depends on the spread of the group's values, which is why the maximum-variance table is the mechanism check. These are tuple counts, not wall-clock times.</p>
      ${claimP(data, "C13")}
    </details>
    <details>
      <summary>Evidence and checks</summary>
      ${claimP(data, "C11")}
      ${claimP(data, "C12")}
      <p class="fine mono">Results file sha256 ${esc(data.results_sha256)}<br>Page data sha256 ${esc(data.data_sha256)}</p>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <p>Paper: Joseph M. Hellerstein, Peter J. Haas and Helen J. Wang, Online Aggregation, ACM SIGMOD 1997, <a href="https://doi.org/10.1145/253260.253291">publisher DOI page</a>, <a href="https://dsf.berkeley.edu/papers/sigmod97-online.pdf">author's PDF</a>. No code was released with the paper; the intervals and the index stride were reimplemented from its equations and its description of index striding. No model-generated or scraped text appears on this page.</p>
    </details>
  </section>`;

  const evidence = app.querySelector<HTMLElement>("#evidence")!;
  const compareSel = app.querySelector<HTMLSelectElement>("#compare")!;
  const compareOut = app.querySelector<HTMLElement>("#compare-out")!;
  const checkpoint = app.querySelector<HTMLElement>("#checkpoint")!;
  const playstate = app.querySelector<HTMLElement>("#playstate")!;
  let step = 3;

  const showEvidence = () => {
    const c = byId(selected);
    const cov = c.coverage.map((s, i) => `<li class="${i === step ? "now" : ""}"><span class="mono">n = ${s.n}:</span> <span class="mono">${s.value ? esc(s.value) : "not in the stated claims"}</span>${s.claim ? ` <span class="tag">${s.claim}</span>` : ""}</li>`).join("");
    evidence.innerHTML = `<h3>${esc(c.table)}: ${esc(c.method)}</h3>
      <p class="setting">${esc(c.setting)} <span class="tag">${c.setting_claim}</span></p>
      <dl>${c.facts.map((f) => `<dt>${esc(f.label)}</dt><dd><span class="mono fig">${esc(f.value)}</span> <span class="tag">${f.claim}</span><br><span class="src mono">${f.source.map(esc).join(", ")}</span></dd>`).join("")}</dl>
      <p class="h-small">Coverage of the true group mean</p>
      <ol class="cov">${cov}</ol>`;
    const s = c.coverage[step];
    checkpoint.textContent = `Checkpoint n = ${s.n}: ${s.value ?? "not in the stated claims"}`;
  };
  const showCompare = () => {
    const a = byId(selected), b = byId(compare);
    const labels = [...new Set([...a.facts, ...b.facts].map((f) => f.label))];
    const cell = (c: Case, l: string) => { const f = c.facts.find((x) => x.label === l); return f ? `${esc(f.value)} <span class="tag">${f.claim}</span>` : "not measured for this case"; };
    const covCell = (c: Case, i: number) => c.coverage[i].value ? esc(c.coverage[i].value!) : "not in the stated claims";
    compareOut.innerHTML = `<table><caption>${esc(a.method)} on the ${esc(a.table.toLowerCase())} beside ${esc(b.method)} on the ${esc(b.table.toLowerCase())}</caption>
      <thead><tr><th scope="col">Measure</th><th scope="col">${esc(a.table)}, ${esc(a.method)}</th><th scope="col">${esc(b.table)}, ${esc(b.method)}</th></tr></thead>
      <tbody>${labels.map((l) => `<tr><th scope="row">${esc(l)}</th><td>${cell(a, l)}</td><td>${cell(b, l)}</td></tr>`).join("")}
      ${a.coverage.map((s, i) => `<tr><th scope="row">Coverage at n = ${s.n}</th><td>${covCell(a, i)}</td><td>${covCell(b, i)}</td></tr>`).join("")}</tbody></table>`;
  };
  const sync = () => {
    app.querySelectorAll<HTMLButtonElement>("[data-case]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.case === selected)));
    compareSel.value = compare;
    showEvidence();
    showCompare();
    writePrefs(PREFS_KEY, { selected, compare });
  };

  app.querySelectorAll<HTMLButtonElement>("[data-case]").forEach((b) => b.addEventListener("click", () => { selected = b.dataset.case!; sync(); }));
  compareSel.addEventListener("change", () => { compare = compareSel.value; sync(); });
  app.querySelector("#inspect")!.addEventListener("click", () => { selected = "lowvar-eb"; sync(); });

  const playback = new Playback(4, 900, (i) => { step = i; showEvidence(); }, (s) => { playstate.textContent = s; });
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  playBtn.addEventListener("click", () => { playback.reset(); playback.play(); });
  app.querySelector("#pause")!.addEventListener("click", () => playback.pause());
  app.querySelector("#reset")!.addEventListener("click", () => playback.reset());
  step = 3;

  app.querySelector("#export")!.addEventListener("click", () => {
    const cases = [byId(selected), byId(compare)];
    const claimIds = [...new Set(cases.flatMap((c) => [c.setting_claim, ...c.facts.map((f) => f.claim), ...c.coverage.filter((s) => s.claim).map((s) => s.claim!)]))].sort();
    downloadJson("online-aggregation-case-note.json", { kind: "case-note", cases }, data, claimIds);
  });

  sync();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || !data.chart) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
