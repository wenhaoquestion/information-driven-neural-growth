"""Independent identities over observed factors; never calls SVD, QR or RNG."""
import hashlib
import math
import numpy as np
from journal_reader import need, equal
from numerical_audit import materialize, forward

ATOL=1e-12
RTOL=1e-11


def check_proposal(raw, before, value, data, event, k=4):
    out_ref,meta=value
    obs=meta['observed_factors']
    a={name:raw.array(ref) for name,ref in obs.items() if name!='mean_norm'}
    state=materialize(raw,before);n,d=data.x.shape;c=6;h=len(state['ids']);r=min(c,d)
    shapes=dict(residual=(n,c),product=(c,d),svd_input=(c,d),svd_u=(c,r),singular_values=(r,),svd_vh=(r,d),qr_input=(c,k),qr_q=(c,k),qr_r=(k,k),row_norms=(h,))
    for name,shape in shapes.items():
        need(a[name].dtype==np.float64 and a[name].shape==shape and np.isfinite(a[name]).all(),'factor observation '+name)
    errors={}
    def match(label,actual,expected):
        actual=np.asarray(actual,dtype=np.float64);expected=np.asarray(expected,dtype=np.float64)
        need(actual.shape==expected.shape and np.isfinite(actual).all() and np.isfinite(expected).all(),'factor finite/shape '+label)
        delta=float(np.max(np.abs(actual-expected))) if actual.size else 0.
        scale=float(np.max(np.abs(expected))) if expected.size else 0.
        need(delta<=ATOL+RTOL*scale,'factor identity '+label)
        errors[label]=dict(max_abs_error=delta,reference_max_abs=scale,tolerance=ATOL+RTOL*scale)
    _,probabilities,_,_=forward(state,data.x,data.y)
    residual=probabilities.copy();residual[np.arange(n),data.y]-=1
    match('residual_from_actual_model_and_fixture',a['residual'],residual)
    match('matrix_product',a['product'],a['residual'].T@data.x)
    match('svd_operand',a['svd_input'],a['product']/n)
    u,s,vh=a['svd_u'],a['singular_values'],a['svd_vh'];g=a['svd_input']
    need(bool((s>=0).all()) and bool((s[:-1]>=s[1:]).all()),'nonnegative ordered observed singular values')
    match('svd_left_orthogonality',u.T@u,np.eye(r))
    match('svd_right_orthogonality',vh@vh.T,np.eye(r))
    match('svd_reconstruction',(u*s)@vh,g)
    match('svd_right_residual',g@vh.T,u*s)
    match('svd_left_residual',g.T@u,vh.T*s)
    q,qr_r,draw=a['qr_q'],a['qr_r'],a['qr_input']
    match('qr_orthogonality',q.T@q,np.eye(k))
    match('qr_reconstruction',q@qr_r,draw)
    match('qr_upper_triangular',np.tril(qr_r,-1),np.zeros((k,k)))
    norms=np.sqrt(np.sum(state['p']['v']**2,axis=1))
    match('outgoing_row_norms',a['row_norms'],norms)
    mean=float(sum(map(float,a['row_norms']))/h)
    match('mean_norm',obs['mean_norm'],mean)
    expected_scale=min(2.,max(.05,float(obs['mean_norm'])))
    equal(meta['scale'],expected_scale)
    out=raw.array(out_ref)
    match('consumed_svd_directions',out,u[:,:k].T*meta['scale'])
    match('scaled_direction_orthogonality',out@out.T,np.eye(k)*meta['scale']**2)
    equal(meta['singular_values'],s.tolist())
    equal(meta['matrix_sha256'],hashlib.sha256(g.tobytes(order='C')).hexdigest())
    equal([meta['event'],meta['randomized'],meta['qr_executed']],[event,False,True])
    return dict(event=event,width=h,k=k,matrix_shape=list(g.shape),singular_values=s.tolist(),scale=meta['scale'],
        scale_clipped_low=float(obs['mean_norm'])<.05,scale_clipped_high=float(obs['mean_norm'])>2.,
        near_zero_singular_values=int(np.count_nonzero(s<=ATOL+RTOL*max(1.,float(s[0])))),
        qr_random_draw_observed=True,rng_replayed=False,factors_recomputed=False,
        residual_forward_checks=1,identity_checks=errors,max_abs_error=max(x['max_abs_error'] for x in errors.values()),
        tolerance=dict(atol=ATOL,rtol=RTOL,rule='max absolute residual <= atol + rtol * max absolute reference'))
