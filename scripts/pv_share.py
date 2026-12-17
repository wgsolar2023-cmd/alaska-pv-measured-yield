"""PV share of April-September generation and array size relative to load (paper Table 5).
Usage: python pv_share.py <ak-energy-statistics clone> <village_year_results_v4.csv> <out_dir>
Input: the PCE clone (commit d1ab98a0323b059e45ff0b2dae0f322da5d7cb27) and the output of 07_yield_loss_v4.py.
Output: <out_dir>/pv_share_v7.csv and pv_share_by_community_v7.csv."""
import sys, pandas as pd
repo, yrf, out = sys.argv[1:4]; R = repo + "/data/l3/consolidated/"
PCE = pd.read_csv(R + "l3_pce_aligned.csv", low_memory=False); HIS = pd.read_csv(R + "l3_pce_historical_2001-2020.csv", low_memory=False); YR = pd.read_csv(yrf)
g = ["diesel_kwh_generated","hydro_kwh_generated","wind_kwh_generated","solar_kwh_generated","kwh_purchased"]
names = {"Shungnak-Kobuk":"Shungnak","Manley Hot Springs":"Manley"}; rows = []
for _, r in YR.sort_values(["village","year"]).iterrows():
    key = names.get(r.village, r.village); d = PCE[PCE["community_names"].astype(str).str.contains(key) & (PCE.year == r.year) & PCE.month.between(4, 9)]
    if d.month.nunique() < 6: d = HIS[HIS["community_names"].astype(str).str.contains(key) & (HIS.year == r.year) & HIS.month.between(4, 9)]
    d = d.drop_duplicates("month"); x = d[g].apply(pd.to_numeric, errors="coerce").fillna(0)
    pvrep = x.solar_kwh_generated.sum() + (x.kwh_purchased.sum() if key == "Shungnak" else 0) + (x.wind_kwh_generated.sum() if key in ("Shungnak","Noorvik") else 0)
    tot = x.sum().sum() - pvrep + r.M; eff = pd.to_numeric(d.diesel_efficiency, errors="coerce"); eff = eff[(eff > 8) & (eff < 18)].median()
    rows.append(dict(village=r.village, year=r.year, kw=round(r.M/r.kwh_per_kw, 1), M=r.M, pvrep=pvrep, ratio=r.M_pct/100, tot=tot, eff=eff))
T = pd.DataFrame(rows); T["cap_to_avg"] = T.kw/(T.tot/4392); T["pv_share"] = 100*T.M/T.tot; T["gal"] = T.M/T.eff
V = T.groupby("village").agg(cap=("cap_to_avg","mean"), smin=("pv_share","min"), smax=("pv_share","max"), ratio=("ratio","mean"), gal=("gal","mean")).sort_values("cap")
T.round(6).to_csv(out + "/pv_share_v7.csv", index=False); V.round(3).to_csv(out + "/pv_share_by_community_v7.csv")
