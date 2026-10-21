"use strict";
// Finite controls for the first-match renewal identities in the owner note.
// This does not test physical Book03 selection or a 42-field root.
const p=(Math.sqrt(5)-1)/2,phi=1/p,ell=Math.log(phi);
const H=r=>-(r*Math.log(r)+(1-r)*Math.log1p(-r))/ell;
const Hp=r=>Math.log((1-r)/r)/ell;
const sum=xs=>xs.reduce((a,b)=>a+b,0);
let checks=0;
function ck(ok,label){if(!ok)throw Error("FIRST_MATCH_WALD_FAIL "+label);checks++;}
function close(a,b,tol,label){ck(Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=tol,label+` (${a} vs ${b})`);}

function cappedPaths(r,K,c0=1,c1=2,kappa=0){
  const q=[1-r,r],cost=[c0,c1],rows=[];
  for(let a=0;a<2;a++){
    const qa=q[a],qm=q[1-a];
    for(let n=0;n<K;n++) rows.push({prob:qa*qa*qm**n,trials:n+2,
      cost:2*cost[a]+n*cost[1-a]+kappa*(n+1),kind:"match",initial:a,nonmatches:n});
    rows.push({prob:qa*qm**K,trials:K+1,
      cost:cost[a]+K*cost[1-a]+kappa*K,kind:"cap",initial:a,nonmatches:K});
  }
  return rows;
}
function cappedExpected(r,K){return 3-r**K-(1-r)**K;}
function cappedPrice(r,K,c0=1,c1=2,kappa=0){
  const L=cappedExpected(r,K),one=(1-r)*c0+r*c1-H(r);
  return L*one+(L-1)*kappa;
}

function run(){
  ck(Math.abs(p+p*p-1)<1e-14,"Golden normalization");
  // The two first-match languages have exact masses q_a and total mass one.
  for(const r of [.15,.37,.8]){
    const q=[1-r,r],uncapped=sum(q.map(qa=>qa*qa/(1-(1-qa))));
    close(uncapped,1,2e-15,"uncapped prefix probability");
    close(sum(q.map(qa=>qa*(1+1/qa))),3,2e-14,"mean trials m+1");
  }
  // Original Golden 0/10 word lengths: 1 0^n 1 -> n+4; 0 1^n 0 -> 2n+2.
  const kraft=sum(Array.from({length:500},(_,n)=>p**(n+4)+p**(2*n+2)));
  ck(Math.abs(kraft-1)<2e-14,"complete native Golden first-match Kraft law");

  const capRows=[];
  for(const r of [.15,.37,.8,1.851242740976536e-6]) for(const K of [1,2,5,20,100]){
    const rows=cappedPaths(r,K,1,2,.17),L=cappedExpected(r,K);
    const mass=sum(rows.map(x=>x.prob));
    const trials=sum(rows.map(x=>x.prob*x.trials));
    const cost=sum(rows.map(x=>x.prob*x.cost));
    const entropy=-sum(rows.map(x=>x.prob===0?0:x.prob*Math.log(x.prob)))/ell;
    const expectedCost=L*(1+r)+.17*(L-1);
    close(mass,1,3e-13,"capped complete path mass");
    close(trials,L,3e-12,"capped mean execution length");
    close(cost,expectedCost,2e-10,"Wald charge with paid comparisons");
    close(entropy,L*H(r),2e-9,"Wald entropy of complete stopped pointer path");
    close(cost-entropy,L*(1+r-H(r))+.17*(L-1),2e-9,"capped whole Cost-Info identity");
    capRows.push({r,K,mean_trials:L,complete_path_count:rows.length});
  }

  // The derivative must retain the finite-clock boundary term.
  const r=.37,K=5,c0=1,c1=2,kappa=.17,eps=1e-6;
  const dL=K*((1-r)**(K-1)-r**(K-1));
  const L=cappedExpected(r,K),S1=(1-r)*c0+r*c1-H(r);
  const analytic=L*((c1-c0)-Hp(r))+(S1+kappa)*dL;
  const numeric=(cappedPrice(r+eps,K,c0,c1,kappa)-cappedPrice(r-eps,K,c0,c1,kappa))/(2*eps);
  close(numeric,analytic,2e-9,"finite-cap Cost-Info source includes dL term");

  // Uncapped likelihood-ratio KL and Fisher multiply by exactly three.
  const rr=.37,ss=.61,N=140,qR=[1-rr,rr],qS=[1-ss,ss];
  let kl=0,fisher=0,tail=0;
  for(let a=0;a<2;a++) for(let n=0;n<=N;n++){
    const pr=qR[a]**2*(1-qR[a])**n,ps=qS[a]**2*(1-qS[a])**n;
    kl+=pr*Math.log(pr/ps)/ell;
    const ones=a===1?2:n,zeros=a===0?2:n;
    const score=ones/rr-zeros/(1-rr);
    fisher+=pr*score*score;
  }
  tail=sum(qR.map(qa=>qa*(1-qa)**(N+1)));
  const klBern=rr*Math.log(rr/ss)/ell+(1-rr)*Math.log((1-rr)/(1-ss))/ell;
  close(kl,3*klBern,2e-12,"first-match KL factor");
  close(fisher,3/(rr*(1-rr)),2e-11,"first-match Fisher factor");
  ck(tail<1e-25,"uncapped truncation tail is negligible in finite control");

  // The certified CQ root kills the padded entropy slope, not the real 0/10 code slope.
  const r0=1.851242740976536e-6,r1=1.8513157633356053e-6;
  const dr0=-2.26378054238336192e-8,dr1=-Hp(r0)/Hp(r1)*dr0;
  const padded=-Hp(r0)*dr0-Hp(r1)*dr1;
  const code=(1-Hp(r0))*dr0+(1-Hp(r1))*dr1;
  ck(Math.abs(padded)<1e-18,"padded CQ source vanishes on certified root tangent");
  ck(code>5.3795610116359145e-14,"unpadded 0/10 charge source remains nonzero");

  const rare=1.851242740976536e-6,largeK=2e7;
  const rareTail=Math.exp(largeK*Math.log1p(-rare));
  const rareBoundary=largeK*Math.exp((largeK-1)*Math.log1p(-rare));
  ck(rareTail<1e-15,"rare-report finite-cap tail coefficient");
  ck(rareBoundary<2e-9,"rare-report clock source coefficient is small, not zero");
  return {status:"PASS_SCOPED_FIRST_MATCH_WALD_CONTROLS",checks,
    capped_cases:capRows.length,uncapped_KL:kl,uncapped_Fisher:fisher,
    rare_report:{K:largeK,no_match_tail:rareTail,clock_boundary_coefficient:rareBoundary},
    root_source_control:{padded_CQ_source:padded,unpadded_0_10_source:code},
    physical_Book03_selection_proved:false,GR_closed:false};
}
console.log(JSON.stringify(run(),null,2));
