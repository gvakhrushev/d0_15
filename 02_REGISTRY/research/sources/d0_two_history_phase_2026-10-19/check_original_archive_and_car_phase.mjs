#!/usr/bin/env node
"use strict";
// Bounded numeric replay of the original 718-edge archive tangent and the
// exact CAR16 relative-phase identities in
// A4D_TWO_HISTORY_ARCHIVE_CAR_PHASE_GR_SOURCE_SYNTHESIS_2026_10_19.md.
// This checks the finite comparison algebra only; it does not select a
// physical two-arm actuator, Book price, or Einstein source.

const N=33, sizes=[9,11,13];
const p=(Math.sqrt(5)-1)/2, phi=1/p, ell=Math.log(phi);
const zone=u=>u<9?0:u<20?1:2;
const edges=[];
for(let u=0;u<N;u++)for(let v=0;v<N;v++)if(zone(u)!==zone(v))edges.push([u,v]);
if(edges.length!==718)throw Error("original directed edge count changed");

const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const norm=a=>Math.hypot(...a);
const maxAbs=a=>Math.max(...a.map(Math.abs));
const eye=n=>Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>+(i===j)));
const mm=(A,B)=>A.map(row=>B[0].map((_,j)=>row.reduce((s,x,k)=>s+x*B[k][j],0)));

function solve(A,b){
  const n=b.length, M=A.map((row,i)=>[...row,b[i]]);
  for(let j=0;j<n;j++){
    let pivot=j;
    for(let i=j+1;i<n;i++)if(Math.abs(M[i][j])>Math.abs(M[pivot][j]))pivot=i;
    if(Math.abs(M[pivot][j])<1e-13)throw Error("singular Perron reflection solve");
    [M[j],M[pivot]]=[M[pivot],M[j]];
    const q=M[j][j];for(let k=j;k<=n;k++)M[j][k]/=q;
    for(let i=0;i<n;i++)if(i!==j){const q2=M[i][j];for(let k=j;k<=n;k++)M[i][k]-=q2*M[j][k];}
  }
  return M.map(row=>row[n]);
}

function carrier(t){
  const K=Array.from({length:N},()=>Array(N).fill(0));
  for(const [u,v] of edges){
    const changed=(zone(u)===0&&zone(v)===1)||(zone(u)===1&&zone(v)===0);
    K[u][v]=phi**(-(1+(changed?t:0)));
  }
  let r=Array(N).fill(1/Math.sqrt(N)),rho=0;
  for(let it=0;it<4000;it++){
    const y=K.map(row=>dot(row,r)), yn=norm(y), next=y.map(x=>x/yn);
    const d=maxAbs(next.map((x,i)=>x-r[i]));r=next;
    if(d<3e-15)break;
    if(it===3999)throw Error("Perron iteration did not converge");
  }
  rho=dot(r,K.map(row=>dot(row,r)));
  const T=K.map(row=>row.map(x=>x/rho));
  const Pi=r.map(x=>r.map(y=>x*y));
  const B=eye(N).map((row,i)=>row.map((x,j)=>2*(x-T[i][j])+Pi[i][j]));
  const D=edges.map(([u,v])=>{
    const a=Math.sqrt(K[u][v]*r[v]/(rho*r[u]));
    const b=Math.sqrt(K[u][v]*r[u]/(rho*r[v]));
    const row=Array(N).fill(0);row[u]=a;row[v]=-b;return row;
  });
  const f=Array.from({length:N},(_,u)=>zone(u)===0?1/3:0);
  const j0f=edges.map(([u,v])=>Math.sqrt(K[u][v]*r[v]/(rho*r[u]))*f[u]);
  const j1f=edges.map(([u,v])=>Math.sqrt(K[u][v]*r[u]/(rho*r[v]))*f[v]);
  function actU(q){
    const Dtx=Array.from({length:N},(_,u)=>D.reduce((s,row,e)=>s+row[u]*q[e],0));
    const beta=solve(B,Dtx);
    return q.map((x,e)=>x-2*dot(D[e],beta));
  }
  return {K,r,rho,T,B,D,f,j0f,j1f,actU};
}

const base=carrier(0), psi=base.j0f;
const baseMapError=maxAbs(base.actU(psi).map((x,i)=>x-base.j1f[i]));
if(baseMapError>3e-10)throw Error("minimal reflection does not map original past to future");

const steps=[2e-3,1e-3,5e-4,2.5e-4];
const rows=[];
for(const h of steps){
  const plus=carrier(h),minus=carrier(-h);
  const direct=plus.actU(psi).map((x,i)=>(x-minus.actU(psi)[i])/(2*h));
  const j0dot=plus.j0f.map((x,i)=>(x-minus.j0f[i])/(2*h));
  const j1dot=plus.j1f.map((x,i)=>(x-minus.j1f[i])/(2*h));
  const byIdentity=j1dot.map((x,i)=>x-base.actU(j0dot)[i]);
  const identityError=maxAbs(direct.map((x,i)=>x-byIdentity[i]));
  const squaredNorm=dot(direct,direct);
  rows.push({step:h,archive_tangent_norm_squared:squaredNorm,identity_error:identityError});
}
const target=0.033517261;
if(Math.abs(rows.at(-1).archive_tangent_norm_squared-target)>2e-7)
  throw Error("original archive tangent norm outside stated numerical enclosure");
if(rows.at(-1).identity_error>2e-7)throw Error("differentiated transport identity failed");

// Exact CAR16 grade-one restriction: J23 fixes e0 and sends h to i*h.
// Therefore the unchanged exterior representation has this overlap on the
// coherent grade-one input; the other grades remain in the full carrier.
const cadd=(a,b)=>[a[0]+b[0],a[1]+b[1]];
const cmul=(a,b)=>[a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0]];
const cconj=a=>[a[0],-a[1]];
const cscale=(a,s)=>[a[0]*s,a[1]*s];
const state=theta=>{
  const h=[Math.cos(theta)/Math.SQRT2,Math.sin(theta)/Math.SQRT2];
  const out=Array.from({length:4},()=>[0,0]);
  out[0]=[1/Math.SQRT2,0];out[2]=cscale(h,1/Math.SQRT2);
  out[3]=cscale([-h[1],h[0]],1/Math.SQRT2);return out;
};
const overlap=(plusTheta,minusTheta)=>{
  const plus=state(plusTheta),minus=state(minusTheta);
  return plus.reduce((s,x,i)=>cadd(s,cmul(cconj(minus[i]),x)),[0,0]);
};
const delta=0.37, actual=overlap(delta,0),expected=[(1+Math.cos(delta))/2,Math.sin(delta)/2];
if(Math.hypot(actual[0]-expected[0],actual[1]-expected[1])>1e-14)
  throw Error("CAR16 grade-one overlap does not equal (1+exp(i Delta))/2");
const zRe=actual[0],zIm=actual[1],hPhase=1e-4;
const dPlus=overlap(hPhase,0).map((x,i)=>(x-overlap(-hPhase,0)[i])/(2*hPhase));
const logZ=(a,b)=>{const z=overlap(a,b);return [Math.log(Math.hypot(...z)),Math.atan2(z[1],z[0])];};
const pp=logZ(hPhase,hPhase),pm=logZ(hPhase,-hPhase),mp=logZ(-hPhase,hPhase),mm0=logZ(-hPhase,-hPhase);
const mixed=pp.map((x,i)=>(x-pm[i]-mp[i]+mm0[i])/(4*hPhase*hPhase));
const phaseDerivative=dPlus[1],quantumMetric=mixed[0];
if(Math.abs(phaseDerivative-0.5)>1e-8 || Math.abs(quantumMetric-0.25)>1e-7)
  throw Error("CAR16 relative-phase identity failed");

console.log(JSON.stringify({
  status:"PASS_BOUNDED_ARCHIVE_AND_EXACT_CAR_PHASE",
  original_directed_edges:edges.length,
  baseline_past_to_future_error:baseMapError,
  archive_tangent:rows,
  CAR16:{relative_phase_derivative:phaseDerivative,connected_metric:quantumMetric,
    overlap_at_delta:{real:zRe,imag:zIm}},
  scope:"finite comparison algebra only; native two-arm admission and full GR source remain open"
},null,2));
