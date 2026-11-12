"""One-off: hand-typed numbers in results.tex updated to the rebuild on the new IO release (chain4, 2026-11-12)."""
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'writing', 'Material_flows__recycling__and_the_macroeconomy', 'sections')
R = {'results.tex': [
 (r"Change in virgin material use (\%) & 1.59 & 1.16 & 0.78", r"Change in virgin material use (\%) & 1.59 & 1.17 & 0.78"),
 (r"& 0.56 & 0.29 & 0.03 & -0.46 \\", r"& 0.56 & 0.28 & 0.03 & -0.46 \\"),
 (r"Rebound rate & 2.25 & 1.91 & 1.61 & 1.31 & 1.02 & 0.73 & 0.45 & -0.10 \\", r"Rebound rate & 2.25 & 1.92 & 1.61 & 1.31 & 1.02 & 0.73 & 0.45 & -0.11 \\"),
 (r"Change in real GDP (\%) & 0.080 & 0.067 & 0.055 & 0.042 & 0.029 & 0.016 & 0.004 & -0.022 \\", r"Change in real GDP (\%) & 0.082 & 0.069 & 0.056 & 0.043 & 0.029 & 0.016 & 0.003 & -0.024 \\"),
 (r"up to a cost share of roughly 1.6,", r"up to a cost share of roughly 1.5,"),
 (r"$0.5$ & 1.23 & 0.60 & 0.02 & -0.55 & 1.96 & 1.02 \\", r"$0.5$ & 1.23 & 0.60 & 0.02 & -0.55 & 1.97 & 1.02 \\"),
 (r"instead of rising by 1.42\%", r"instead of rising by 1.43\%"),
]}
for f, reps in R.items():
    p = os.path.join(S, f); s = open(p, encoding='utf-8').read()
    for a, b in reps:
        assert s.count(a) == 1, (f, a, s.count(a)); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8', newline='').write(s)
print('ok')
