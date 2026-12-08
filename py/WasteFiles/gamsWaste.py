# 1. Add recycling technology functions:
recyclTech = """
$MACRO IntApprox(l,u,s,x) (l+sqrt(sqr(x-l)+s)+u-sqrt(sqr(x-u)+s))/2
$MACRO RC_Power_ua(l, u, e, r) (l+(u-l)*(1-r**(e)/(1+e)))
$MACRO RC_Power_ur(l, u, e, p, s) ((u-IntApprox(l,u,s,p))/(u-l))**(1/e)

$FUNCTION RC_ua({l}, {u}, {e}, {r}):
	$IF %RCTech% == 'power': RC_Power_ua( ({l}), ({u}), ({e}), ({r}) ) $ENDIF
$ENDFUNCTION
$FUNCTION RC_ur({l}, {u}, {e}, {p}, {s}):
	$IF %RCTech% == 'power': RC_Power_ur( ({l}), ({u}), ({e}), ({p}), ({s}) ) $ENDIF
$ENDFUNCTION
"""

# 2. Waste generation blocks:
_TY = "sum(nn$(dWTy[s,nn]), uWTy[s,nn] * pD[t,s,nn])" # general waste service per tonne (tied variants)
## 2.1. Simple waste generation, no internal recycling
def wasteGen(name, m, tiedGen = False, tiedOth = False):
	""" tiedGen = True: the general waste service (dWTy) is tied to generated waste, at home and abroad alike.
		tiedOth = True: it is tied to the other-material inputs in dWTyOth, and its cost enters their price through pW. """
	tyExt, tyGen, tyBase = ('', f'+{_TY}', '') if tiedGen else (f'+{_TY}', '', 'uWS_D[t,s,m]*')
	tyOth, tyQ = '', f'sum(m$(dWS[s,m]), {tyBase}qWS[t,s,m])'
	if tiedOth: tyExt, tyGen, tyOth, tyQ = '', '', f'+({_TY})$(dWTyOth[s,n])', 'sum(nn$(dWTyOth[s,nn]), qD[t,s,nn])' # per unit of other-material inputs
	return f"""
$BLOCK B_{name}
	E_{name}_pW[t,s,n]$({m}_sm[s] and dWSn[s,n] and txE[t])..						pW[t,s,n]	=E= sum(m$(dWSnm[s,n,m]), uWS[t,s,n,m] * (uWS_D[t,s,m] * (uWTD[s,m]*sum(nn$(n2m_D[nn,m]), pD[t,s,nn]){tyExt}) + (1-uWS_D[t,s,m])* (uWTF[s,m]*sum(nn$(n2m_F[nn,m]), pD[t,s,nn])+sum(nn$(dWTyF[s,nn]), uWTyF[s,nn]*pD[t,s,nn])){tyGen})){tyOth};
	E_{name}_qWS[t,s,m]$({m}_sm[s] and dWS[s,m] and txE[t])..						qWS[t,s,m]	=E= sum(n$(dWSnm[s,n,m]), uWS[t,s,n,m] * qD[t,s,n]); # Total waste generation, domestic firms
	E_{name}_qDWTD[t,s,n]$({m}_sm[s] and dWTn[s,n] and nw_D[n] and txE[t])..		qD[t,s,n]	=E= sum(m$(n2m[n,m]), uWTD[s,m] * uWS_D[t,s,m] * qWS[t,s,m]); # waste management demand in service units, domestic treatment
	E_{name}_qDWTyD[t,s,n]$({m}_sm[s] and dWTy[s,n] and txE[t])..					qD[t,s,n]	=E= uWTy[s,n] * {tyQ}; # demand for domestic residual waste service
	E_{name}_qDWTF[t,s,n]$({m}_sm[s] and dWTn[s,n] and nw_F[n] and txE[t])..		qD[t,s,n]	=E= sum(m$(n2m[n,m]), uWTF[s,m] * (1-uWS_D[t,s,m]) * qWS[t,s,m])+WTFpar[s,n]; # waste management demand, foreign treatment
	E_{name}_qDWTyF[t,s,n]$({m}_sm[s] and dWTyF[s,n] and txE[t])..					qD[t,s,n]	=E= uWTyF[s,n] * sum(m$(dWS[s,m]), (1-uWS_D[t,s,m])*qWS[t,s,m]); # demand for foreign residual waste service
$ENDBLOCK
"""
def wasteGenCalib(name, m):
	return f"""
$BLOCK B_{name}
	E_{name}_qDWTD[t,s,n]$({m}_sm[s] and dWTn[s,n] and nw_D[n] and txE[t])..	WTDpar[s,n] =E= sum(m$(n2m[n,m]), uWS_D[t,s,m]-uWS_D0[t,s,m]);
$ENDBLOCK
"""


## 2.2. Waste generation, exogenous internal recycling (mass-consistent, September 2026)
#	qWS[t,s,m] is *generated* waste W^G (the intensities uWS are calibrated on generated waste).
#	Internal recycling recovers kappa*xi*W^G (uWS_int*intRcEff) and sells it as recycled material;
#	the remaining (1-kappa*xi)*W^G goes to external treatment (domestic/foreign). Mass balance holds
#	in every period: Y_R + W = W^G.
#	Costly improvement: raising xi above its baseline intRcEff0 requires intRcCost[s,m] units of the
#	domestic residual waste-management service (dWTy) per additional tonne recovered. intRcCost = 0
#	reproduces costless recycling. Both intRcEff0 and intRcCost are parameters added in initData.
_kxi = "(uWS_int[t,s,m]*intRcEff[t,s,m])$(dWS_int[s,m])"				# kappa*xi (zero without internal recycling)
_dRC = "(uWS_int[t,s,m]*(intRcEff[t,s,m]-intRcEff0[t,s,m])*intRcCost[s,m])$(dWS_int[s,m])"	# cost input per tonne generated waste
#	Alternative booking (Dec 2026): the cost is a deduction from the firm's own result, intRcCostY[t,s,m] in units of
#	the numeraire per additional tonne recovered. It enters dividends (as adjustment costs do) and the marginal cost
#	of waste, but no goods market.
_dRCy = "(uWS_int[t,s,m]*(intRcEff[t,s,m]-intRcEff0[t,s,m])*intRcCostY[t,s,m])$(dWS_int[s,m])"	# cost in value per tonne generated waste
def wasteGen_ExoIntRC(name, m, tiedGen = False, tiedOth = False):
	""" tiedGen = True: the general waste service (dWTy) is tied to generated waste W^G, so in-house recovery does not avoid it.
		tiedOth = True: it is tied to the other-material inputs in dWTyOth, and its cost enters their price through pW. """
	tyExt, tyGen, tyBase = ('', f'+{_TY}', '') if tiedGen else (f'+{_TY}', '', f'uWS_D[t,s,m]*(1-{_kxi})*')
	tyOth, tyQ = '', f'sum(m$(dWS[s,m]), {tyBase}qWS[t,s,m])'
	if tiedOth: tyExt, tyGen, tyOth, tyQ = '', '', f'+({_TY})$(dWTyOth[s,n])', 'sum(nn$(dWTyOth[s,nn]), qD[t,s,nn])' # per unit of other-material inputs
	return f"""
$BLOCK B_{name}
	E_{name}_pWext[t,s,m]$({m}_sm[s] and dWS[s,m] and txE[t])..		pWext[t,s,m]	=E= (uWS_D[t,s,m] * (uWTD[s,m]*sum(n$(n2m_D[n,m]), pD[t,s,n]){tyExt}) + (1-uWS_D[t,s,m])* (uWTF[s,m]*sum(n$(n2m_F[n,m]), pD[t,s,n])+sum(n$(dWTyF[s,n]), uWTyF[s,n]*pD[t,s,n])));
	E_{name}_pW[t,s,n]$({m}_sm[s] and dWSn[s,n] and txE[t])..		pW[t,s,n]		=E= sum(m$(dWSnm[s,n,m]), uWS[t,s,n,m] * (((1-{_kxi}) * pWext[t,s,m])-{_kxi}*sum(nn$(nr2m_D[nn,m]), p[t,nn]) + {_dRC} * sum(nn$(dWTy[s,nn]), pD[t,s,nn]) + {_dRCy}{tyGen})){tyOth};
	E_{name}_qSR[t,s,n]$({m}_sm[s] and dqSR[s,n] and txE[t])..		qS[t,s,n]		=E= sum(m$(nr2m_D[n,m]), uWS_int[t,s,m]*intRcEff[t,s,m] * qWS[t,s,m]); # internally recycled output, Y_R = kappa*xi*W^G
	E_{name}_qWS[t,s,m]$({m}_sm[s] and dWS[s,m] and txE[t])..						qWS[t,s,m]	=E= sum(n$(dWSnm[s,n,m]), uWS[t,s,n,m] * qD[t,s,n]); # Total waste generation W^G, domestic firms
	E_{name}_qDWTD[t,s,n]$({m}_sm[s] and dWTn[s,n] and nw_D[n] and txE[t])..		qD[t,s,n]	=E= sum(m$(n2m[n,m]), uWTD[s,m] * uWS_D[t,s,m] * (1-{_kxi}) * qWS[t,s,m]); # waste management demand in service units, domestic treatment
	E_{name}_qDWTyD[t,s,n]$({m}_sm[s] and dWTy[s,n] and txE[t])..					qD[t,s,n]	=E= uWTy[s,n] * {tyQ} + sum(m$(dWS_int[s,m]), {_dRC} * qWS[t,s,m]); # demand for domestic residual waste service (+ inputs to costly internal recycling)
	E_{name}_qDWTF[t,s,n]$({m}_sm[s] and dWTn[s,n] and nw_F[n] and txE[t])..		qD[t,s,n]	=E= sum(m$(n2m[n,m]), uWTF[s,m] * (1-uWS_D[t,s,m]) * (1-{_kxi}) * qWS[t,s,m])+WTFpar[s,n]; # waste management demand, foreign treatment
	E_{name}_qDWTyF[t,s,n]$({m}_sm[s] and dWTyF[s,n] and txE[t])..					qD[t,s,n]	=E= uWTyF[s,n] * sum(m$(dWS[s,m]), (1-uWS_D[t,s,m])*(1-{_kxi})*qWS[t,s,m]); # demand for foreign residual waste service
$ENDBLOCK
"""

def wasteGenCalib_ExoIntRC(name, m):
	return f"""
$BLOCK B_{name}
	E_{name}_qSR[t,s,n]$({m}_sm[s] and dqSR[s,n] and txE[t])..					qSRpar[s,n]	=E= sum(m$(nr2m_D[n,m]), uWS_int[t,s,m]-uWS_int0[t,s,m]); 
	E_{name}_qDWTD[t,s,n]$({m}_sm[s] and dWTn[s,n] and nw_D[n] and txE[t])..	WTDpar[s,n] =E= sum(m$(n2m[n,m]), uWS_D[t,s,m]-uWS_D0[t,s,m]);
$ENDBLOCK
"""


# 3. Main Waste Management Blocks
def wasteTreatment(name, m, intRC = False, mandate = False, **kwargs):
	""" intRC = True: waste generators (qWS = generated waste) recycle kappa*xi internally, so only (1-kappa*xi) reaches treatment.
		mandate = True (Dec 2026): a recycling mandate WTD_r[t,m] = WTD_rTarget[t,m] for materials in dMandate[m]. It is met
		either by an endogenous subsidy on recycled output (tauS for goods in dMandateTau[n]) or without a subsidy, by a shadow
		value WTD_shadow[t,m] of recycled output in the treatment firm's recycling choice (materials in dMandateShadow[m]).
		The shadow value does not enter the fee equation, so the cost of the mandate passes into the fee."""
	kxi = "(1-(uWS_int[t,ss,m]*intRcEff[t,ss,m])$(dWS_int[ss,m]))" if intRC else "1"
	shadow = "+WTD_shadow[t,m]" if mandate else ""
	mandateEq = f"""
	E_{name}_mandate[t,s,m]$({m}_sm[s] and dMandate[m] and txE[t])..	WTD_r[t,m]	=E= WTD_rTarget[t,m]; # recycling mandate""" if mandate else ""
	return f"""
$BLOCK B_{name}
	E_{name}_W[t,s,m]$({m}_sm[s] and mw_D[m] and txE[t])..	WTD_W[t,m]	=E= sum(ss$(dWS[ss,m]), qWS[t,ss,m] * uWS_D[t,ss,m] * {kxi}); # total waste for domestic treatment
	E_{name}_d[t,s,m]$({m}_sm[s] and mw_D[m] and txE[t])..	WTD_d[t,m]	=E= WTD_dmin[t,m]; # share of waste deposited for landfill
	E_{name}_zeta[t,s,m]$({m}_sm[s] and mw_D[m] and txE[t])..	WTD_zetaE[t,m]	=E= [sum(n$(n_ZW[n]), pD[t,s,n]) * (WTD_gr[t,m]-WTD_ge[t,m])+WTD_gwe[m]*sum(n$(n_wasteE[n]), pS[t,s,n])]/(sum(n$(nr2m_D[n,m]), pS[t,s,n]){shadow});
	E_{name}_r[t,s,m]$({m}_sm[s] and mw_D[m] and txE[t])..	WTD_r[t,m]	=E= @RC_ur(WTD_alphal[t,m], WTD_alphau[t,m], WTD_beta[t,m], WTD_zetaE[t,m], WTD_smooth[m]); # recycling out of recyclable waste
	E_{name}_a[t,s,m]$({m}_sm[s] and mw_D[m] and txE[t])..	WTD_a[t,m]	=E= @RC_ua(WTD_alphal[t,m], WTD_alphau[t,m], WTD_beta[t,m], WTD_r[t,m]); # output of recycled materials per kton of waste purposed for recycling
	E_{name}_e[t,s,m]$({m}_sm[s] and mw_D[m] and txE[t])..	WTD_e[t,m]	=E= 1-WTD_d[t,m]-WTD_r[t,m]*(1-WTD_dmin[t,m]); # waste for waste incineration
	E_{name}_pWTD[t,s,n]$({m}_sm[s] and nw_D[n] and txE[t]).. pS[t,s,n] =E= (sum(m$(n2m_D[n,m]), WTD_W[t,m])/sum(ss$(dWTn[ss,n]), qD[t,ss,n])) * sum(m$(n2m_D[n,m]), sum(nn$(n_ZW[nn]), pD[t,s,nn]) * (WTD_gd[t,m]*WTD_d[t,m]+WTD_ge[t,m]*WTD_e[t,m]+WTD_gr[t,m]*WTD_r[t,m]*(1-WTD_dmin[t,m]))-WTD_r[t,m]*WTD_a[t,m]*(1-WTD_dmin[t,m])*sum(nn$(nr2m_D[nn,m]), pS[t,s,nn])-WTD_e[t,m]*WTD_gwe[m]*sum(nn$(n_wasteE[nn]),pS[t,s,nn])); # price per service unit: average net cost per tonne x tonnes per service unit (one in the baseline){mandateEq}
$ENDBLOCK
"""

def wasteTreatProd(name, m, **kwargs):
	return f"""
$BLOCK B_{name}
	E_{name}_ZW[t,s,n]$({m}_sm[s] and n_ZW[n] and txE[t])..				qD[t,s,n]	=E= sum(m$(mw_D[m]), WTD_W[t,m]* (WTD_gd[t,m] * WTD_d[t,m]+WTD_ge[t,m] *WTD_e[t,m]+WTD_gr[t,m]*WTD_r[t,m]*(1-WTD_dmin[t,m]))); # waste treatment production function
	E_{name}_qSnm[t,s,n]$({m}_output[s,n] and nm_D[n] and txE[t])..		qS[t,s,n]	=E= WTD_qSnmCal[n]+sum(m$(nr2m_D[n,m]), WTD_a[t,m] * WTD_r[t,m] * (1-WTD_dmin[t,m])*WTD_W[t,m]); # supply of recycled materials 
	E_{name}_qSnw[t,s,n]$({m}_output[s,n] and nw_D[n] and txE[t])..		qS[t,s,n]	=E= WTD_qSnwCal[n]+sum(ss$(dWTn[ss,n]), qD[t,ss,n]); # supply of waste treatment services (service units; equals tonnes treated in the baseline)
	E_{name}_qSWE[t,s,n]$({m}_output[s,n] and n_wasteE[n] and txE[t])..	qS[t,s,n]	=E= WTD_qSWECal[n]+sum(m$(mw_D[m]), WTD_gwe[m] * WTD_e[t,m] * WTD_W[t,m]); # supply of energy from waste incineration
$ENDBLOCK
"""

def wasteTreatCalib(name, m):
	return f"""
$BLOCK B_{name}
	E_{name}_alphau[t,m]$(mw_D[m] and txE[t]).. 	WTD_alphau[t,m]	=E= WTD_alphau0[t,m] + alphauCal[m];
	E_{name}_gammar[t,m]$(mw_D[m] and txE[t]).. 	WTD_gr[t,m]		=E= WTD_gr0[t,m] + gammarCal[m];
	E_{name}_gammae[t,m]$(mw_D[m] and txE[t])..		WTD_ge[t,m]		=E= WTD_ge0[t,m] + WTD_pSnwCal[m];
	E_{name}_gammad[t,m]$(mw_D[m] and txE[t])..		WTD_gd[t,m]		=E= WTD_gd0[t,m] + WTD_pSnwCal[m];
$ENDBLOCK
"""


