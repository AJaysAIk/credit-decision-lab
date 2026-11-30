// Same documented cash-flow convention as economics.py; verified against Python fixtures.
export function calculateScenario(d) {
  const bounds = {principal:[100,25000], nominal_annual_rate:[0,.60], annual_pd:[0,1],
    annual_discount:[0,.5], recovery_rate:[0,1], acquisition_cost:[0,1000]};
  for (const [key,[lo,hi]] of Object.entries(bounds)) {
    if (typeof d[key] !== 'number' || !Number.isFinite(d[key]) || d[key]<lo || d[key]>hi)
      throw new Error('Invalid numeric assumption: '+key);
  }
  const r=d.nominal_annual_rate/12;
  const payment=r===0 ? d.principal/12 : d.principal*r/(-Math.expm1(-12*Math.log1p(r)));
  const h=d.annual_pd===1 ? 1 : -Math.expm1(Math.log1p(-d.annual_pd)/12);
  const flows=Array(15).fill(0);flows[0]=-d.principal-d.acquisition_cost;
  let balance=d.principal;
  for(let m=1;m<=12;m++) {
    const survival=Math.pow(1-h,m-1), mass=survival*h;
    flows[m]+=survival*((1-h)*payment-2);
    flows[m+2]+=mass*balance*d.recovery_rate;
    balance=Math.max(0,balance*(1+r)-payment);
  }
  const npv=flows.reduce((sum,cash,t)=>sum+cash/Math.pow(1+d.annual_discount,t/12),0);
  return {expected_npv:npv,monthly_payment:payment,monthly_hazard:h,
    scope:'Hypothetical 12-month loan; constant hazard, default before payment, two-month recovery lag, £2 monthly servicing. Not a lending recommendation.'};
}
