#!/usr/bin/env python3
import json
import math
import numpy as np
from cert_runtime import output_path

# 1. Clifford gamma matrices in Dirac representation for eta=(+---)
I2=np.eye(2,dtype=complex)
zero=np.zeros((2,2),dtype=complex)
sigma1=np.array([[0,1],[1,0]],dtype=complex)
sigma2=np.array([[0,-1j],[1j,0]],dtype=complex)
sigma3=np.array([[1,0],[0,-1]],dtype=complex)

gamma0=np.block([[I2,zero],[zero,-I2]])
def gamma_spatial(sigma):
    return np.block([[zero,sigma],[-sigma,zero]])
gammas=[gamma0,gamma_spatial(sigma1),gamma_spatial(sigma2),gamma_spatial(sigma3)]
eta=[1,-1,-1,-1]
def residuals(signature):
    result = []
    for i, a in enumerate(gammas):
        for j, b in enumerate(gammas):
            rhs = 2 * signature[i] * np.eye(4) if i == j else 0
            result.append(float(np.max(np.abs(a @ b + b @ a - rhs))))
    return result


clifford_res = residuals(eta)
clifford_pass = max(clifford_res) < 1e-12
# bivectors count
bivectors=[]
for mu in range(4):
    for nu in range(mu+1,4):
        bivectors.append(0.25*(gammas[mu]@gammas[nu]-gammas[nu]@gammas[mu]))
bivector_rank=np.linalg.matrix_rank(np.stack([b.reshape(-1) for b in bivectors]))

# 2. phi discrete RG finite-difference sanity check for one-loop ODE da^{-1}/dt = -c
phi=(1+math.sqrt(5))/2
h=math.log(phi)
c=2/(3*math.pi)
# define f(t)=A-c*t so derivative df/dt=-c exactly; discrete difference recovers it exactly.
A=137.0
def f(t): return A-c*t
err=abs((f(h)-f(0))/h + c)
rg_pass=err<1e-12
# A second step must give the same affine slope. A quadratic correction
# changes the secant slope by exactly -step/2.
other = h + 0.1
for step in (h, other):
    if abs((f(step) - f(0))/step + c) >= 1e-12:
        raise ValueError("affine slope")
    curved = (f(step) - 0.5 * step**2 - f(0))/step
    if abs(curved + c + step/2) >= 1e-12 or abs(curved + c) < 0.1:
        raise ValueError("curvature control")

# Nested diagonal covariance and the same embedding shifted by one.
def covariance(n):
    return 1 + 1 / np.arange(1, n+1, dtype=float)


def projection_error(n, shift):
    small = covariance(n)
    projected = covariance(2*n)[shift:shift+n]
    return float(np.max(np.abs(projected - small)))


compat = [projection_error(n, 0) for n in (4, 8)]
heat = [float(np.sum(np.exp(-0.1 * np.arange(1, n+1) / covariance(n)))) for n in (4, 8, 16)]
smooth_bridge_pass = max(compat) < 1e-12 and all(x > 0 for x in heat)
if not (clifford_pass and bivector_rank == 6 and rg_pass and smooth_bridge_pass):
    raise ValueError("failed finite operator check")
if max(residuals([1] * 4)) < 1 or any(projection_error(n, 1) < 1e-3 for n in (4, 8)):
    raise ValueError("wrong signature or projection accepted")

results={
    'status':'PASS_V11_45_OPERATOR_BRIDGE_TRIPLE' if clifford_pass and rg_pass and smooth_bridge_pass else 'FAIL',
    'clifford':{
        'eta':'diag(+1,-1,-1,-1)',
        'max_anticommutator_residual':max(clifford_res),
        'bivector_span_rank':int(bivector_rank),
        'pass':clifford_pass,
    },
    'phi_rg':{
        'phi':phi,
        'log_phi':h,
        'one_loop_finite_difference_residual':err,
        'pass':rg_pass,
    },
    'covariance_bridge':{
        'projection_compatibility_residuals':compat,
        'toy_heat_traces_u_0_1':heat,
        'pass':smooth_bridge_pass,
        'boundary':'toy compatibility check only; concrete D0 metric passport still requires explicit G_N and heat-trace data',
    }
}
out=output_path(__file__, 'vp_v1145_operator_bridge_triple_results.json')
out.write_text(json.dumps(results,indent=2), encoding='utf-8')
md=output_path(__file__, 'vp_v1145_operator_bridge_triple.md')
md.write_text('# v11.45 Operator Bridge Triple Cert\n\n```json\n'+json.dumps(results,indent=2)+'\n```\n', encoding='utf-8')
print(results['status'])
print("Chosen signature (+---). Affine slopes are step-independent. "
      "Finite diagonal covariances do not establish smooth geometry.")
