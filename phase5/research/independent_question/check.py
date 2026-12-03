"""Small reproducible diagnostic, not a training-benefit experiment."""
import json
from pathlib import Path
import numpy as np
rng=np.random.default_rng(95021)
rows=[]
for d in [1,3,8]:
    A=rng.normal(size=(d,d)); A=(A+A.T)/2
    A=A/np.linalg.norm(A)
    sig=.3
    N=200000
    x=rng.normal(size=(N,d))
    q=np.einsum('ni,ij,nj->n',x,A,x)-np.trace(A)
    y=q+rng.normal(scale=sig,size=N)
    s=(x*x).sum(1)
    # ||Y(xx'-I)/2-A||_F^2 without constructing N dense matrices.
    za=.5*y*(np.einsum('ni,ij,nj->n',x,A,x)-np.trace(A))
    z2=.25*y*y*(s*s-2*s+d)
    empirical=np.mean(z2-2*za+np.sum(A*A))
    theory=(d*d+9*d+14)/2*np.sum(A*A)+2*np.trace(A)**2+sig**2*d*(d+1)/4
    rows.append({'d':d,'moment_variance_theory':float(theory),'moment_variance_monte_carlo':float(empirical),'relative_error':float(abs(empirical/theory-1))})
d=8;n=250
A=np.diag([2.,.3,0,0,0,0,0,0]);x=rng.normal(size=(n,d))
y=np.einsum('ni,ij,nj->n',x,A,x)-np.trace(A)
B=x[:,:,None]*x[:,None,:]-np.eye(d)
S=np.einsum('n,nij->ij',y,B)/(2*n)
G=np.einsum('n,nij->ij',y-(np.einsum('ni,ij,nj->n',x,A,x)-np.trace(A)),B)/(2*n)
a=np.zeros_like(S)
v,w=np.linalg.eigh(S); order=np.argsort(-abs(v));v=v[order];w=w[:,order]
errors=[]
for t in range(d):
    lam,vec=np.linalg.eigh(S-a);j=np.argmax(abs(lam));a+=lam[j]*np.outer(vec[:,j],vec[:,j])
    trunc=(w[:,:t+1]*v[:t+1])@w[:,:t+1].T
    errors.append(float(np.linalg.norm(a-trunc)))
# Check the deterministic oracle inequality on multiple random perturbations.
violations=[]
for _ in range(1000):
    T=rng.normal(size=(d,d));T=(T+T.T)/2
    E=rng.normal(size=(d,d));E=(E+E.T)/2
    b=np.linalg.norm(E,2)
    sv,Q=np.linalg.eigh(T+E);keep=abs(sv)>2*b
    H=(Q[:,keep]*sv[keep])@Q[:,keep].T
    spectrum=np.sort(abs(np.linalg.eigvalsh(T)))[::-1]
    oracle=min(3*np.sum(spectrum[r:]**2)+16*b*b*r for r in range(d+1))
    if np.linalg.norm(H-T)**2>oracle+1e-8:violations.append('risk')
    if keep.sum()>np.sum(spectrum>b):violations.append('rank')
out={'seed':95021,'variance_checks':rows,'noiseless_true_residual_norm':float(np.linalg.norm(G)),'noiseless_moment_subtraction_residual_norm':float(np.linalg.norm(S-A)),'spectral_path_max_error':max(errors),'oracle_trials':1000,'oracle_violations':violations}
Path(__file__).with_name('diagnostic.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
