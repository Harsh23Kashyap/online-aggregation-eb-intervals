(function(){const o=document.createElement("link").relList;if(o&&o.supports&&o.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))a(s);new MutationObserver(s=>{for(const r of s)if(r.type==="childList")for(const i of r.addedNodes)i.tagName==="LINK"&&i.rel==="modulepreload"&&a(i)}).observe(document,{childList:!0,subtree:!0});function c(s){const r={};return s.integrity&&(r.integrity=s.integrity),s.referrerPolicy&&(r.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?r.credentials="include":s.crossOrigin==="anonymous"?r.credentials="omit":r.credentials="same-origin",r}function a(s){if(s.ep)return;s.ep=!0;const r=c(s);fetch(s.href,r)}})();async function T(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const o=await e.json();if(o.schema!==1||!Array.isArray(o.claims))throw new Error("unexpected data shape");return o}function B(e,o){try{const c=localStorage.getItem(e);if(!c)return o;const a=JSON.parse(c);return typeof a=="object"&&a!==null?{...o,...a}:o}catch{return o}}function R(e,o){try{localStorage.setItem(e,JSON.stringify(o))}catch{}}const S=window.matchMedia("(prefers-reduced-motion: reduce)");class N{constructor(o,c,a,s){this.steps=o,this.intervalMs=c,this.onStep=a,this.onState=s,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(S.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(o){this.step=Math.max(0,Math.min(o,this.steps-1)),this.onStep(this.step)}stop(o){window.clearInterval(this.timer),this.timer=void 0,this.onState(o)}}function H(e,o,c,a){const s={schema:1,package_version:c.package_version,data_sha256:c.data_sha256,claim_ids:a,exported_at:new Date().toISOString(),...o},r=new Blob([JSON.stringify(s,null,1)],{type:"application/json"}),i=document.createElement("a");i.href=URL.createObjectURL(r),i.download=e,i.click(),URL.revokeObjectURL(i.href)}const L="online-aggregation-bench",g=document.querySelector("#status"),E=document.querySelector("#error"),d=document.querySelector("#app"),n=e=>e.replace(/[&<>"]/g,o=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[o]);function h(e,o){const c=e.claims.find(a=>a.id===o);return`<p class="claim">${n(c.text)} <span class="tag">${n(c.id)}, ${n(c.label??"")}</span></p>`}function J(e,o){const a=i=>24+i/5*552,s=[];s.push('<line class="axis" x1="24" y1="64" x2="576" y2="64"/>');for(let i=0;i<=5;i++)s.push(`<line class="minor" x1="${a(i)}" y1="60" x2="${a(i)}" y2="68"/>`);s.push(`<line class="ref" x1="${a(1)}" y1="20" x2="${a(1)}" y2="76"/><text class="lbl" x="${a(1)}" y="94" text-anchor="middle">1.0 break-even</text>`),s.push(`<line class="ref dashed" x1="${a(2)}" y1="20" x2="${a(2)}" y2="76"/><text class="lbl" x="${a(2)}" y="112" text-anchor="middle">2.0 target</text>`),s.push(`<line class="range" x1="${a(e.lowvar_min)}" y1="40" x2="${a(e.lowvar_max)}" y2="40"/>`),s.push(`<line class="range" x1="${a(e.lowvar_min)}" y1="34" x2="${a(e.lowvar_min)}" y2="46"/><line class="range" x1="${a(e.lowvar_max)}" y1="34" x2="${a(e.lowvar_max)}" y2="46"/>`),s.push(`<circle class="mark-accent" cx="${a(e.lowvar_median)}" cy="40" r="6"/>`),s.push(`<text class="lbl strong" x="${a(e.lowvar_median)}" y="24" text-anchor="middle">4.470</text>`),s.push(`<circle class="mark-ink" cx="${a(e.maxvar_median)}" cy="52" r="6"/>`),s.push(`<text class="lbl" x="${a(e.maxvar_median)-10}" y="40" text-anchor="end">0.837</text>`);const r="Median times fewer tuples than equation (1), low-variance table 4.470 with range 4.294 to 4.640, maximum-variance table 0.837";return`<svg class="ruler" viewBox="0 0 600 124" role="img" aria-label="${n(r)}"><title>${n(r)}</title>${s.join("")}</svg>`}function D(e){const o=B(L,{selected:"lowvar-eb",compare:"lowvar-eq1"}),c=e.cases.map(t=>t.id);let a=c.includes(o.selected)?o.selected:"lowvar-eb",s=c.includes(o.compare)?o.compare:"lowvar-eq1";const r=t=>e.cases.find(p=>p.id===t),i=r("lowvar-eb");d.innerHTML=`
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
          <p class="h-small">Saved case: ${n(i.table)}, ${n(i.method)}</p>
          <p class="mono">Range over orderings ${n(i.facts[2].value)}; coverage at n = ${n(i.coverage[3].n)}: ${n(i.coverage[3].value??"")}</p>
        </div>
        <p><a class="action" href="#bench" id="inspect">Inspect this case in the bench</a></p>
      </div>
    </div>
  </section>

  <section class="half" aria-labelledby="paper-h">
    <h2 id="paper-h">The paper: Query 5, group S, equations (1) and (3)</h2>
    <p>The paper asks a database to show its answer while it runs, so a user can stop a query once the interval is narrow enough. Equation (1) is a conservative interval that holds for any data inside known bounds; equation (3) is a large-sample interval with no finite-sample guarantee. Index striding reads tuples round-robin across groups, so a small group gets its share early instead of waiting for a scan to reach it.</p>
    <h3>Baseline: our equation (1) against Figures 6 and 7</h3>
    ${h(e,"C8")}
    <p>The paper plots half-width against seconds on its own hardware; we plot against tuples retrieved, so timings were not compared. The original enrollment table is not public, so the runs use a synthetic table with the paper's row count and group sizes.</p>
    ${h(e,"C7")}
  </section>

  <section class="half" aria-labelledby="ours-h">
    <h2 id="ours-h">Our extension: an empirical Bernstein interval for group S</h2>
    <p>The paper's equation (1) uses only the bounds of the column, so it needs the same number of tuples whatever the spread of the values. An empirical Bernstein interval also uses the observed variance. We asked how many fewer tuples it needs to reach half-width 0.05 under equal-weight index striding, and checked that it still covers the true mean.</p>
    <h3>Low-variance table: standard deviation 0.599</h3>
    ${h(e,"C1")}
    ${h(e,"C2")}
    ${h(e,"C3")}
    <h3>Control on the low-variance table: equation (1)</h3>
    ${h(e,"C4")}
    <h3>Maximum-variance table: grades 0 or 4 only, standard deviation 1.889</h3>
    ${h(e,"C5")}
    ${h(e,"C10")}
    <h3>Measured ratio on both tables</h3>
    <figure class="chart">
      <div class="scroll-region" role="region" aria-label="Ratio ruler chart" tabindex="0">${J(e.chart)}</div>
      <figcaption>Median times fewer tuples than equation (1) to reach half-width 0.05 for group S, over 1,825 orderings per table. Violet: low-variance table, median 4.470, bracket from 4.294 to 4.640. Ink: maximum-variance table, median 0.837. Left of the 1.0 tick the empirical Bernstein interval needs more tuples than equation (1).</figcaption>
    </figure>
    <h3>Against the sealed protocol</h3>
    ${h(e,"C6")}
    <h3>Large-sample interval on the low-variance table: equation (3)</h3>
    ${h(e,"C9")}
  </section>

  <section class="bench" id="bench" aria-labelledby="bench-h" tabindex="-1">
    <h2 id="bench-h">Case bench: one interval on one table</h2>
    <p>Pick a case to read its saved evidence, compare it with a second case, step through the four checkpoints and export a note that the bundled checker accepts.</p>
    <div class="bench-grid">
      <div class="cases" role="group" aria-label="Cases">
        ${e.cases.map(t=>`<button type="button" class="case" data-case="${t.id}" aria-pressed="false"><span class="case-table">${n(t.table)}</span><span class="case-method">${n(t.method)}</span></button>`).join("")}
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
      <select id="compare">${e.cases.map(t=>`<option value="${t.id}">${n(t.table)}, ${n(t.method)}</option>`).join("")}</select>
      <div class="scroll-region" role="region" aria-label="Comparison table" tabindex="0" id="compare-out"></div>
    </div>
    <p class="controls"><button type="button" id="export">Export case note (JSON)</button></p>
    <p class="fine">The note carries the data hash, the claim ids and every value shown for the two cases. Check it with <code>python3 website/tools/check_export.py note.json</code>.</p>
  </section>

  <section class="more" aria-label="Methods, evidence and sources">
    <details>
      <summary>Methods and limits</summary>
      <p>Grades lie in bounds 0 to 4 and p = 0.95. The ratio for one ordering is 11,805 divided by the tuple count at which the empirical Bernstein half-width first reaches 0.05. Both tables are synthetic; the saving depends on the spread of the group's values, which is why the maximum-variance table is the mechanism check. These are tuple counts, not wall-clock times.</p>
      ${h(e,"C13")}
    </details>
    <details>
      <summary>Evidence and checks</summary>
      ${h(e,"C11")}
      ${h(e,"C12")}
      <p class="fine mono">Results file sha256 ${n(e.results_sha256)}<br>Page data sha256 ${n(e.data_sha256)}</p>
    </details>
    <details>
      <summary>Sources and licenses</summary>
      <p>Paper: Joseph M. Hellerstein, Peter J. Haas and Helen J. Wang, Online Aggregation, ACM SIGMOD 1997, <a href="https://doi.org/10.1145/253260.253291">publisher DOI page</a>, <a href="https://dsf.berkeley.edu/papers/sigmod97-online.pdf">author's PDF</a>. No code was released with the paper; the intervals and the index stride were reimplemented from its equations and its description of index striding. No model-generated or scraped text appears on this page.</p>
    </details>
  </section>`;const O=d.querySelector("#evidence"),$=d.querySelector("#compare"),_=d.querySelector("#compare-out"),j=d.querySelector("#checkpoint"),A=d.querySelector("#playstate");let f=3;const q=()=>{const t=r(a),p=t.coverage.map((l,w)=>`<li class="${w===f?"now":""}"><span class="mono">n = ${l.n}:</span> <span class="mono">${l.value?n(l.value):"not in the stated claims"}</span>${l.claim?` <span class="tag">${l.claim}</span>`:""}</li>`).join("");O.innerHTML=`<h3>${n(t.table)}: ${n(t.method)}</h3>
      <p class="setting">${n(t.setting)} <span class="tag">${t.setting_claim}</span></p>
      <dl>${t.facts.map(l=>`<dt>${n(l.label)}</dt><dd><span class="mono fig">${n(l.value)}</span> <span class="tag">${l.claim}</span><br><span class="src mono">${l.source.map(n).join(", ")}</span></dd>`).join("")}</dl>
      <p class="h-small">Coverage of the true group mean</p>
      <ol class="cov">${p}</ol>`;const m=t.coverage[f];j.textContent=`Checkpoint n = ${m.n}: ${m.value??"not in the stated claims"}`},P=()=>{const t=r(a),p=r(s),m=[...new Set([...t.facts,...p.facts].map(u=>u.label))],l=(u,v)=>{const x=u.facts.find(I=>I.label===v);return x?`${n(x.value)} <span class="tag">${x.claim}</span>`:"not measured for this case"},w=(u,v)=>u.coverage[v].value?n(u.coverage[v].value):"not in the stated claims";_.innerHTML=`<table><caption>${n(t.method)} on the ${n(t.table.toLowerCase())} beside ${n(p.method)} on the ${n(p.table.toLowerCase())}</caption>
      <thead><tr><th scope="col">Measure</th><th scope="col">${n(t.table)}, ${n(t.method)}</th><th scope="col">${n(p.table)}, ${n(p.method)}</th></tr></thead>
      <tbody>${m.map(u=>`<tr><th scope="row">${n(u)}</th><td>${l(t,u)}</td><td>${l(p,u)}</td></tr>`).join("")}
      ${t.coverage.map((u,v)=>`<tr><th scope="row">Coverage at n = ${u.n}</th><td>${w(t,v)}</td><td>${w(p,v)}</td></tr>`).join("")}</tbody></table>`},b=()=>{d.querySelectorAll("[data-case]").forEach(t=>t.setAttribute("aria-pressed",String(t.dataset.case===a))),$.value=s,q(),P(),R(L,{selected:a,compare:s})};d.querySelectorAll("[data-case]").forEach(t=>t.addEventListener("click",()=>{a=t.dataset.case,b()})),$.addEventListener("change",()=>{s=$.value,b()}),d.querySelector("#inspect").addEventListener("click",()=>{a="lowvar-eb",b()});const y=new N(4,900,t=>{f=t,q()},t=>{A.textContent=t}),k=d.querySelector("#play"),C=()=>{k.hidden=S.matches};S.addEventListener("change",C),C(),k.addEventListener("click",()=>{y.reset(),y.play()}),d.querySelector("#pause").addEventListener("click",()=>y.pause()),d.querySelector("#reset").addEventListener("click",()=>y.reset()),f=3,d.querySelector("#export").addEventListener("click",()=>{const t=[r(a),r(s)],p=[...new Set(t.flatMap(m=>[m.setting_claim,...m.facts.map(l=>l.claim),...m.coverage.filter(l=>l.claim).map(l=>l.claim)]))].sort();H("online-aggregation-case-note.json",{kind:"case-note",cases:t},e,p)}),b()}async function M(){g.setAttribute("aria-busy","true"),g.textContent="Loading saved results",g.hidden=!1,E.hidden=!0,d.hidden=!0;try{const e=await T();if(!Array.isArray(e.cases)||!e.chart)throw new Error("unexpected data shape");D(e),d.hidden=!1,d.setAttribute("data-ready",""),g.setAttribute("aria-busy","false"),g.textContent="Saved results loaded"}catch{g.setAttribute("aria-busy","false"),g.textContent="",E.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{M()});M();
