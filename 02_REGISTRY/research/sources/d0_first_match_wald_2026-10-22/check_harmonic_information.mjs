"use strict";
// Bounded controls for the harmonic-information and finite-cap identities.
// The generating-function/uniqueness arguments remain analytic in the owner.
const phi=(1+Math.sqrt(5))/2,ell=Math.log(phi);
let checks=0;
function ck(ok,label){if(!ok)throw Error("HARMONIC_INFO_FAIL "+label);checks++;}
function close(a,b,tol,label){ck(Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=tol,label+` (${a} vs ${b})`);}
function Hn(n){let h=0;for(let j=1;j<=n;j++)h+=1/j;return h;}
function harmonicTrunc(q,K){let x=1-q,pow=x,s=0;for(let k=1;k<=K;k++){s+=pow/k;pow*=x;}return s;}
function cappedScoreDirect(q,K){
  const x=1-q;let mass=1,s=0,h=0;
  for(let n=0;n<K;n++){s+=q*mass*h;mass*=x;h+=1/(n+1);}
  s+=mass*h;
  return s;
}
function entropy(q){return -(q*Math.log(q)+(1-q)*Math.log1p(-q))/ell;}
function run(){
  const rows=[];
  for(const q of [.02,.15,.37,.8]) for(const K of [32,128,512,2048]){
    const x=1-q,score=harmonicTrunc(q,K),direct=cappedScoreDirect(q,K);
    const tailBound=x**(K+1)/((K+1)*q);
    close(direct,score,3e-13,"capped harmonic expectation equals truncated series");
    ck(Math.abs(-Math.log(q)-score)<=tailBound+4e-13,"finite-K harmonic tail bound");
    const scorePrime=-(1-x**K)/q,eps=1e-6;
    const numeric=(harmonicTrunc(q+eps,K)-harmonicTrunc(q-eps,K))/(2*eps);
    close(numeric,scorePrime,2e-7,"finite-K harmonic source truncation");
    rows.push({q,K,score,error:Math.abs(-Math.log(q)-score),tail_bound:tailBound});
  }

  // H_n is the coefficient sequence of -log(1-x)/(1-x).
  const gfRows=[];
  for(const x of [.2,.6,.85]){
    let h=0,pow=1,s=0;
    for(let n=1;n<=1200;n++){h+=1/n;pow*=x;s+=h*pow;}
    const exact=-Math.log1p(-x)/(1-x);
    close(s,exact,4e-13,"harmonic generating function");
    gfRows.push({x,series:s,closed_form:exact});
  }

  // Conditional randomizer mean E[sum_{j<=n} Bernoulli(1/j)] = H_n.
  const randomizerRows=[];
  for(const n of [0,1,2,8,64,512]){
    const randomizedMean=Array.from({length:n},(_,j)=>1/(j+1)).reduce((a,b)=>a+b,0);
    close(randomizedMean,Hn(n),2e-14,"positive Bernoulli harmonic implementation");
    randomizerRows.push({n,mean:randomizedMean});
  }

  for(const q of [.02,.15,.37,.8]){
    const eps=1e-6;
    const dH=(entropy(q+eps)-entropy(q-eps))/(2*eps);
    close(dH,Math.log((1-q)/q)/ell,2e-9,"full binary entropy source");
  }
  return {status:"PASS_SCOPED_HARMONIC_INFORMATION_CONTROLS",checks,
    finite_cap_rows:rows.length,generating_function_rows:gfRows,
    randomizer_rows:randomizerRows,
    analytic_unique_harmonic_coefficients:true,
    score_selected_as_physical_Book03_Info:false,GR_closed:false};
}
console.log(JSON.stringify(run(),null,2));
