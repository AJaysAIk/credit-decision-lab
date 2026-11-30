TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Credit Decision Lab | Evidence, economics, decisions</title>
<style>
:root{--navy:#142c43;--teal:#007f86;--paper:#f4f7fa;--ink:#1b3046}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 system-ui,sans-serif}
header{background:var(--navy);color:white;padding:48px max(24px,calc((100% - 1120px)/2))}
header small{color:#8de0d6;letter-spacing:.13em;text-transform:uppercase}h1{font-size:clamp(30px,5vw,54px);line-height:1.15;margin:12px 0}
header p{max-width:770px;color:#d6e2ed}main{max-width:1168px;margin:auto;padding:28px 24px}nav{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:24px}
nav a{color:var(--teal);text-decoration:none;background:white;border:1px solid #cbd9e3;padding:8px 14px;border-radius:8px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.card,section{background:white;border:1px solid #dce5ec;border-radius:14px;padding:24px;margin-bottom:24px}
.card strong{font-size:36px;display:block;line-height:1.5}.card small{color:#51657a}.label{font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--teal)}
.notice{border-left:4px solid #d99d31;padding:14px 18px;background:#fff9e9;border-radius:4px;margin:20px 0}
h2{font-size:26px;margin-top:0}svg{max-width:100%;height:auto;display:block;margin:auto}label{display:block;font-size:14px}input,button{font:inherit;padding:8px;border:1px solid #a8bbca;border-radius:6px;width:100%}
.inputs{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}button{background:var(--teal);color:white;cursor:pointer;max-width:240px;margin:20px 0}
button:disabled{opacity:.6}pre{white-space:pre-wrap;word-break:break-word;background:#f0f5f9;padding:16px;border-radius:8px}a{color:#006d77}footer{padding:24px;color:#4f6479}
@media(max-width:720px){.grid,.inputs{grid-template-columns:1fr}header{padding:30px 24px}.card strong{font-size:30px}}
@media print{nav,#calculator{display:none}body{background:white}header{padding:20px;color:#142c43;background:white}header p{color:#142c43}section{break-inside:avoid}}
</style></head><body><header><small>Applied analytics / portfolio research</small><h1>Credit Decision Lab</h1>
<p>From calibrated default probabilities to lending economics. A public-data benchmark and a separate synthetic decision case, with assumptions visible throughout.</p></header>
<main><nav aria-label="Report sections"><a href="#benchmark">Public benchmark</a><a href="#economics">Lending economics</a><a href="#calculator">Scenario calculator</a><a href="#decision">Decision memo</a></nav>
<div class="notice"><strong>Two evidence tracks.</strong> Historical Taiwan next-month payment default is not annual UK loan default. All pricing, lending and profit results below are explicitly synthetic. No Zable affiliation or customer deployment.</div>
<div class="grid"><div class="card"><span class="label">Public held-out ROC-AUC</span><strong>__AUC__</strong><small>Model selected on validation log loss</small></div>
<div class="card"><span class="label">Public held-out Brier score</span><strong>__BRIER__</strong><small>Probability error; lower is better</small></div>
<div class="card"><span class="label">Synthetic NPV difference</span><strong>__GAIN__</strong><small>Per held-out applicant vs fixed reference; not company revenue</small></div></div>
<section id="benchmark"><span class="label">01 / Public data</span><h2>Does the model's probability mean what it says?</h2>
<p>30,000 UCI records. Separate train, calibration, validation and final test partitions; identical model-input vectors stay together. Demographics are excluded from predictors and retained only for a limited group audit. This does not certify fairness.</p>__CALIBRATION__</section>
<section id="economics"><span class="label">02 / Synthetic case</span><h2>Value depends on more than an approval rate</h2>
<p>A separately trained synthetic annual-PD model informs a 12-month amortising-loan scenario. The policy searches 48 rate, amount-cap and PD-threshold combinations on validation data. Demand, recovery and cost assumptions are explicit.</p>
__LENDING_SCENARIOS__<h3>Selected within the tested grid</h3><pre>__POLICY__</pre>
<p>Frozen-book stress holds existing bookings constant. New-business re-underwriting can decline riskier cases, but that cannot erase losses on loans already booked.</p>__SENSITIVITY__</section>
<section id="calculator"><span class="label">03 / Interactive assumptions</span><h2>Inspect one hypothetical loan</h2>
<p>This self-contained calculator runs locally in your browser. Inputs are bounded numeric assumptions only; do not enter personal/customer data. The annual lending rate is nominal, not a regulated APR calculation.</p>
<form id="scenario"><div class="inputs">
<label>Principal (£)<input name="principal" type="number" min="100" max="25000" value="3000" required></label>
<label>Nominal annual lending rate (%)<input name="nominal_annual_rate" type="number" min="0" max="60" value="24" step="0.1" required></label>
<label>12-month default probability (%)<input name="annual_pd" type="number" min="0" max="100" value="10" step="0.1" required></label>
<label>Effective annual discount (%)<input name="annual_discount" type="number" min="0" max="50" value="8" step="0.1" required></label>
<label>Principal recovery on default (%)<input name="recovery_rate" type="number" min="0" max="100" value="20" step="1" required></label>
<label>Acquisition cost (£)<input name="acquisition_cost" type="number" min="0" max="1000" value="60" required></label>
</div><button type="submit">Calculate expected NPV</button></form>
<pre id="result" aria-live="polite">Change an assumption to see its effect. No actual lending decision is made.</pre></section>
<section id="decision"><span class="label">04 / Decision memo</span><h2>What the evidence supports</h2>__MEMO__</section>
<footer>Built with Python, SQL, scikit-learn and explicitly documented assumptions. Data: Yeh &amp; Lien, UCI Default of Credit Card Clients, CC BY 4.0. <a href="https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients">Source and licence</a>. Prepared with AI coding assistance; empirical results and limitations are recorded.</footer></main>
<script type="module">
__CALCULATOR_JS__

document.querySelector('#scenario').addEventListener('submit',async e=>{e.preventDefault();const button=e.target.querySelector('button');button.disabled=true;const out=document.querySelector('#result');
try{const d=Object.fromEntries(new FormData(e.target));for(const k in d)d[k]=Number(d[k]);for(const k of ['nominal_annual_rate','annual_pd','annual_discount','recovery_rate'])d[k]/=100;
const value=calculateScenario(d);out.textContent='Expected NPV: £'+value.expected_npv.toFixed(2)+'\\nMonthly contractual payment: £'+value.monthly_payment.toFixed(2)+'\\nMonthly default hazard: '+(100*value.monthly_hazard).toFixed(3)+'%\\n'+value.scope;
}catch(err){out.textContent=err.message}finally{button.disabled=false}});
</script></body></html>"""
