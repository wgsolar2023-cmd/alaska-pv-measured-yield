"""Table 4 rows that script 07 does not produce: PVGIS-ERA5 reference, Noorvik as a semicircular or full-circle array,
Noorvik 23 kW with Shungnak-Kobuk 233 kW, and the sample without the nine seasons whose PV is filed as wind.
Usage: python table4_extra_scenarios.py <out dir of 07_yield_loss_v4.py> <reference_cache dir> <noorvik_azimuth_60tilt.csv> <result csv>
Needs month_ratios_v4.csv written by 07. Columns of the result: case, community_years, mean_pct, shut_pct, low_pct (means over community-years).
Note: PVWatts values for azimuth 225 and 270 at 60 degree tilt are entered by hand in noorvik_azimuth_60tilt.csv (no JSON in the cache)."""
import sys, json, numpy as np, pandas as pd
out, rc, azf, res = sys.argv[1:5]
A = pd.read_csv(out + "/month_ratios_v4.csv"); A = A[A["sample"] == "A"].copy(); A["M"] = A.r*A.E
def split(Q, E=None, thr=.10):
    Q = Q.copy(); Q["E2"] = Q.E if E is None else E; Q["r2"] = Q.M/Q.E2; Q["z"] = np.where(Q.r2 < thr, Q.E2-Q.M, 0)
    g = Q.groupby(["village","year"]).agg(M=("M","sum"), E=("E2","sum"), z=("z","sum"))
    return len(g), 100*(g.M/g.E).mean(), 100*(g.z/g.E).mean(), 100*((g.E-g.M-g.z)/g.E).mean()
rows = [("main", split(A))]
# PVGIS-ERA5 monthly energy in place of PVWatts, same weather factor and capacity
pm, pg = {}, {}
for v in sorted(A.village.unique()):
    f = v.replace(" ", "_"); o = json.load(open(f"{rc}/pvgis_{f}.json"))["outputs"]; mo = o["monthly"]["fixed"] if isinstance(o["monthly"], dict) else o["monthly"]
    pg[v] = {m["month"]: m["E_m"] for m in mo}; pm[v] = dict(zip(range(1, 13), json.load(open(f"{rc}/pvw_{f}_45.json"))["outputs"]["ac_monthly"]))
rows.append(("PVGIS-ERA5 reference", split(A, np.array([r.E*pg[r.village][r.month]/pm[r.village][r.month] for r in A.itertuples()]))))
# Noorvik reference replaced by the mean over several azimuths at 60 degree tilt (months April-September)
R8 = pd.read_csv(azf, index_col=0); R8.columns = [int(c) for c in R8.columns]
def noorvik(az):
    ref = R8[list(az)].mean(axis=1); k = A.village == "Noorvik"
    return np.where(k, [ref[m]*kw*w for m, kw, w in zip(A.month, A.kw, A.w)], A.E)
rows.append(("Noorvik as a semicircular array", split(A, noorvik((90, 135, 180, 225, 270)))))
rows.append(("Noorvik as a full circle", split(A, noorvik(tuple(R8.columns)))))
rows.append(("Noorvik 23 kW and Shungnak-Kobuk 233 kW", split(A, np.where(A.village == "Noorvik", A.E*23/28.8, np.where(A.village == "Shungnak-Kobuk", A.E*233/223.5, A.E)))))
rows.append(("Without the nine seasons with PV filed as wind", split(A[~A.village.isin(["Noorvik","Shungnak-Kobuk"])])))
pd.DataFrame([(c, *x) for c, x in rows], columns=["case","community_years","mean_pct","shut_pct","low_pct"]).round(2).to_csv(res, index=False)
print(pd.read_csv(res).to_string())
