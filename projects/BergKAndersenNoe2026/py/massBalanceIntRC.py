"""SUPERSEDED 2026-09-14: the corrected equations (plus the costly-recycling terms) are now in the library,
CGE_Generator/py/WasteFiles/gamsWaste.py and ExtProduction.py. Kept only so the Stage 0 logs in
notes/stage0/ (massbalance_IRR.py, calib_reproduction_check.py) remain reproducible against the
published model files in data/published_dec2025/. Do not use for new work.

Project-local override of the internal-recycling waste blocks that enforces mass balance.

Background (Stage 0, September 2026). In the library block `wasteGen_ExoIntRC` the waste flow
`qWS[t,s,m]` solves to *generated* waste W^G (its intensities `uWS` are calibrated on generated
waste and the unit waste cost `pW` nets out internal recycling with a (1 - kappa*xi) factor). But
two other equations treat `qWS` as *external* waste:

    E_qSR    qS_R = kappa*xi*qWS/(1-kappa*xi)     -> should be kappa*xi*qWS      (Y_R = xi*kappa*W^G)
    E_qDWT*  treatment demand = share*qWS           -> should be share*(1-kappa*xi)*qWS

The consequence in the saved experiment-1 solution: a rise in xi raises recycled output by about
twice the paper's expected effect while the tonnes sent to treatment do not fall, so mass is
created. This module provides corrected block text and a `patch(M)` that swaps it into a loaded
model instance. Nothing in the library is modified. The calibration state (C) then re-solves
kappa (uWS_int), the domestic-treatment share (uWS_D) and the residual WTFpar so that the
baseline data are reproduced exactly.
"""
import WasteFiles.gamsWaste as gamsWaste

_KXI = "(uWS_int[t,{s},m]*intRcEff[t,{s},m])$(dWS_int[{s},m])"   # kappa*xi, zero where no internal recycling


def wasteGen_ExoIntRC_MB(name, m):
    kxi = _KXI.format(s='s')
    return f"""
$BLOCK B_{name}
	E_{name}_pWext[t,s,m]$({m}_sm[s] and dWS[s,m] and txE[t])..		pWext[t,s,m]	=E= (uWS_D[t,s,m] * (sum(n$(n2m_D[n,m]), pD[t,s,n])+sum(n$(dWTy[s,n]), uWTy[s,n] * pD[t,s,n])) + (1-uWS_D[t,s,m])* (sum(n$(n2m_F[n,m]), pD[t,s,n])+sum(n$(dWTyF[s,n]), uWTyF[s,n]*pD[t,s,n])));
	E_{name}_pW[t,s,n]$({m}_sm[s] and dWSn[s,n] and txE[t])..		pW[t,s,n]		=E= sum(m$(dWSnm[s,n,m]), uWS[t,s,n,m] * (((1-{kxi}) * pWext[t,s,m])-{kxi}*sum(nn$(nr2m_D[nn,m]), p[t,n])));
	E_{name}_qSR[t,s,n]$({m}_sm[s] and dqSR[s,n] and txE[t])..		qS[t,s,n]		=E= sum(m$(nr2m_D[n,m]), uWS_int[t,s,m]*intRcEff[t,s,m] * qWS[t,s,m]);
	E_{name}_qWS[t,s,m]$({m}_sm[s] and dWS[s,m] and txE[t])..						qWS[t,s,m]	=E= sum(n$(dWSnm[s,n,m]), uWS[t,s,n,m] * qD[t,s,n]); # Total waste generation (W^G), domestic firms
	E_{name}_qDWTD[t,s,n]$({m}_sm[s] and dWTn[s,n] and nw_D[n] and txE[t])..		qD[t,s,n]	=E= sum(m$(n2m[n,m]), uWS_D[t,s,m] * (1-{kxi}) * qWS[t,s,m]); # waste management demand, domestic treatment
	E_{name}_qDWTyD[t,s,n]$({m}_sm[s] and dWTy[s,n] and txE[t])..					qD[t,s,n]	=E= uWTy[s,n] * sum(m$(dWS[s,m]), uWS_D[t,s,m]*(1-{kxi})*qWS[t,s,m]); # demand for domestic residual waste service
	E_{name}_qDWTF[t,s,n]$({m}_sm[s] and dWTn[s,n] and nw_F[n] and txE[t])..		qD[t,s,n]	=E= sum(m$(n2m[n,m]), (1-uWS_D[t,s,m]) * (1-{kxi}) * qWS[t,s,m])+WTFpar[s,n]; # waste management demand, foreign treatment
	E_{name}_qDWTyF[t,s,n]$({m}_sm[s] and dWTyF[s,n] and txE[t])..					qD[t,s,n]	=E= uWTyF[s,n] * sum(m$(dWS[s,m]), (1-uWS_D[t,s,m])*(1-{kxi})*qWS[t,s,m]); # demand for foreign residual waste service
$ENDBLOCK
"""


def wasteTreatment_MB(name, m, **kwargs):
    """Same as gamsWaste.wasteTreatment, except total waste for domestic treatment nets out internal recycling."""
    kxi = _KXI.format(s='ss')
    orig = gamsWaste.wasteTreatment(name, m, **kwargs)
    old = f"E_{name}_W[t,s,m]$({m}_sm[s] and mw_D[m] and txE[t])..	WTD_W[t,m]	=E= sum(ss$(dWS[ss,m]), qWS[t,ss,m] * uWS_D[t,ss,m]);"
    new = f"E_{name}_W[t,s,m]$({m}_sm[s] and mw_D[m] and txE[t])..	WTD_W[t,m]	=E= sum(ss$(dWS[ss,m]), qWS[t,ss,m] * uWS_D[t,ss,m] * (1-{kxi}));"
    assert old in orig, 'library wasteTreatment text changed; update massBalanceIntRC.wasteTreatment_MB'
    return orig.replace(old, new)


def patch(M, prod='P', waste='W'):
    """Swap the corrected blocks into a loaded WasteManagementCGE instance. Returns the original classes."""
    p, w = M.m[prod], M.m[waste]
    origP, origW = type(p), type(w)
    if not origP.__name__.startswith('MB_'):
        p.__class__ = type('MB_' + origP.__name__, (origP,), {
            'wasteGen': property(lambda self: wasteGen_ExoIntRC_MB(f'{self.name}_WS', self.name)
                                 + gamsWaste.wasteGenCalib_ExoIntRC(f'{self.name}_WSCal', self.name))})
    if not origW.__name__.startswith('MB_'):
        w.__class__ = type('MB_' + origW.__name__, (origW,), {
            'treatmentBlocks': property(lambda self: {
                'treatment': wasteTreatment_MB(f'{self.name}_Treat', self.name),
                'production': gamsWaste.wasteTreatProd(f'{self.name}_Prod', self.name),
                'calib': gamsWaste.wasteTreatCalib(f'{self.name}_Calib', self.name)})})
    return origP, origW


def unpatch(M, origP, origW, prod='P', waste='W'):
    M.m[prod].__class__ = origP
    M.m[waste].__class__ = origW
