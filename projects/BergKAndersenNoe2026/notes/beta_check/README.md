# beta = 2 in B1_Data (uniform waste-generating intensities), checked 2026-11-12

`B1_Data.ipynb` set `dbWaste['beta'] = pd.Series(2, ...)`; the main version (`1_Data`) and A1/C1 use 1.
`beta` is the *target* of the estimation of the recycling-function shape (`CalibToGR`), so it matters:
the calibrated `WTD_beta` of `vRbstB` was 2.72/2.68/1.93/2.00/1.53 (Metal/Paper/Plastic/Rubber/Textile)
against 2.54/2.46/0.96/1.73/1.00 in `vMain`.

History: the 2 was already in the published B1_Data (Dec 2025), but dormant. Its intensity cells were copies
of 1_Data, so the published `vRbstB` equalled `vMain`, betas included. The 2026-09-14 fix
(`notes/stage0/fix_B1_uniform.py`) made the uniform intensities real and thereby activated beta = 2.

Effect (`beta_comparison_2030.csv`; uniform intensities with beta 2 vs. 1, current code):
identical to three decimals for experiments 1, 2a, 2b, 4, 5 and 7. Only the two experiments that change
recycling efficiency move: RCEff rebound 0.948 vs. 0.931 (virgin use -0.013 % vs. -0.019 %), RC mandate rebound 1.090 vs. 1.061.
So the message of the uniform-intensity check (table:robust_WGI) comes from the intensities.
Fix: B1_Data now uses beta = 1, as in the main version (rebuilt with the switch to the new data release).
