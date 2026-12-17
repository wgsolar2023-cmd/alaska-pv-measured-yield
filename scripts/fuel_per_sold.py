"""Fuel per MWh sold, baseline seasons versus PV seasons (paper Table 6) and the simple fuel equivalent ratio.
Usage: python fuel_per_sold.py <ak-energy-statistics clone> <pv_share_v7.csv from pv_share.py> <out_dir>
Input: data/l3/consolidated/l3_pce_aligned.csv of the clone (commit d1ab98a0323b059e45ff0b2dae0f322da5d7cb27).
Output: <out_dir>/fuel_per_sold_v8.csv.
The simple fuel equivalent of the PV energy (gal) is read from the 'gal' column of pv_share_v7.csv."""
import sys, pandas as pd
repo, shf, out = sys.argv[1:4]
PCE = pd.read_csv(repo + "/data/l3/consolidated/l3_pce_aligned.csv", low_memory=False)
sc = ["residential_kwh_sold","commercial_kwh_sold","community_kwh_sold","government_kwh_sold","unbilled_kwh"]
for c in sc+["fuel_used_gal","diesel_kwh_generated","kwh_purchased"]: PCE[c] = pd.to_numeric(PCE[c], errors="coerce")
PCE["sold"] = PCE[sc].fillna(0).sum(axis=1)
def seas(names, months=range(4, 10)):
    d = PCE[PCE.community_names.isin(names) & PCE.month.isin(months)]
    m = d.groupby(["year","month"]).agg(fuel=("fuel_used_gal","sum"), sold=("sold","sum"), nsold=("sold", lambda x: (x > 0).sum())).reset_index()
    a = m.groupby("year").agg(n=("month","nunique"), nf=("fuel", lambda x: (x > 0).sum()), ns=("nsold", lambda x: (x == len(names)).sum()), fuel=("fuel","sum"), sold=("sold","sum"))
    a["gps"] = 1000*a.fuel/a.sold; return a
rows = []
for lab, names, base, post in [("Shungnak–Kobuk", ["Shungnak","Kobuk"], range(2016,2021), [2022,2024]), ("Noatak", ["Noatak"], range(2016,2023), [2024]), ("Manley Hot Springs", ["Manley Hot Springs"], range(2016,2024), [2025])]:
    a = seas(names); b = a.loc[list(base)]; assert ((b.nf == 6) & (b.ns == 6)).all()
    for y in post:
        r = a.loc[y]; rows.append(dict(community=lab, season=y, baseline=f"{base[0]}–{base[-1]}", base=b.gps.mean(), sd=b.gps.std(), sd_pct=100*b.gps.std()/b.gps.mean(), with_pv=r.gps, cut=100*(1-r.gps/b.gps.mean()), sold_change=100*(r.sold/b.sold.mean()-1), saved=(b.gps.mean()-r.gps)*r.sold/1000))
S = pd.DataFrame(rows); sh = pd.read_csv(shf); sh["community"] = sh.village.replace({"Shungnak-Kobuk": "Shungnak–Kobuk"})
S["simple"] = [sh[(sh.community == c) & (sh.year == y)].gal.iloc[0].round(0).astype(int) for c, y in zip(S.community, S.season)]; S["ratio"] = S.saved/S.simple
S.round(3).to_csv(out + "/fuel_per_sold_v8.csv", index=False); print(S.round(2).to_string())
