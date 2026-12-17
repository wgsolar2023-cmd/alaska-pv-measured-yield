"""Step 7 - measured vs weather-adjusted PVWatts yield, availability bounds and loss split (9 communities, 35 village-years).
Measured: acep-uaf/ak-energy-statistics l3 (public; cite, do not redistribute). Month rule as in 03_count_village_years.py.
Reference: PVWatts v8 NSRDB TMY, 45 deg south, fixed open rack, 14 % losses, per kWdc (cached JSON),
  times month weather factor w = NASA POWER GHI(year, month) / mean GHI(same month, 2005-2025).
Shutdown month: measured / reference < 0.10 (set after seeing the data; Noatak Sep 2025 at 0.11 sits just above it, next lowest is 0.22).
Low output: the shortfall in all other months. It bundles orientation, shading, snow, faults of part of the array,
  curtailment, capacity error and reference error; monthly totals cannot separate these.
Usage: python 07_yield_loss_v4.py <ak-energy-statistics clone> <ref_cache dir> <village_years_gate.csv> <out_dir>"""
import sys, json, os, numpy as np, pandas as pd
repo, rc, gatef, out = sys.argv[1:5]; R = repo + "/data/l3/consolidated/"
C = {"Eagle":("EAGLE; EAGLE VILLAGE",["solar"],"Eagle, Eagle Village",24), "Kaltag":("KALTAG",["solar"],"Kaltag",9.6),
 "Noorvik":("NOORVIK",["solar","wind"],"Noorvik",28.8), "Deering":("DEERING",["solar"],None,48.5),
 "Shungnak-Kobuk":("SHUNGNAK",["wind"],None,223.5), "Manley Hot Springs":("MANLEY HOT SPRINGS",["solar"],None,207.9),
 "Buckland":("BUCKLAND",["solar"],None,45.4), "Kotzebue":("KOTZEBUE",["solar"],None,1206), "Noatak":("NOATAK",["solar"],None,280.6)}
# Kotzebue: 576 kW (2020) + 630 kW (2023). Years before 2023-09 use 576 kW.
# Gap fills: PV reported in raw PCE under type "Other" or blank; read by record id from l0_pce_header.csv
FILL = [("Eagle",2021,6,"A3311101221225003"), ("Eagle",2022,4,"A3311101022225003"), ("Kotzebue",2025,7,"A3321300126225003")]
js = lambda n: json.load(open(f"{rc}/{n}.json"))
pvw = lambda v, t: js(f"pvw_{v.replace(' ','_')}_{t}")["outputs"]["ac_monthly"]
a = pd.read_csv(R+"l3_pce.csv", low_memory=False); a["date"] = pd.to_datetime(a.date)
h = pd.read_csv(R+"l3_pce_historical_2001-2020.csv", low_memory=False); h["date"] = pd.to_datetime(dict(year=h.year, month=h.month, day=1))
rows = []
for v, (n, cols, hn, kw) in C.items():
    s = {}
    for d, g in a[a.community == n].groupby("date"):
        x = [g[c+"_kwh_generated"].dropna() for c in cols]; x = [q.sum() for q in x if len(q)]
        if x: s[d] = sum(x)
    if hn:
        for d, q in h[(h.community_names == hn) & (h.solar_kwh_generated > 0)].groupby("date").solar_kwh_generated.sum().items(): s.setdefault(d, q)
    for d in pd.date_range(min(d for d, q in s.items() if q > 0), "2026-09-01", freq="MS"): rows.append((v, d.year, d.month, kw, s.get(d, np.nan)))
P = pd.DataFrame(rows, columns=["village","year","month","kw","kwh"]); P = P[P.month.between(4, 9)].copy()
L0 = pd.read_csv(repo+"/data/l0/consolidated/l0_pce_header.csv", low_memory=False).set_index("identifier")
for v, y, mo, i in FILL:
    z = L0.loc[i]; x = [z[f"other_{j}_kwh_generated"] for j in (1, 2) if (pd.isna(z[f"other_{j}_kwh_type"]) or z[f"other_{j}_kwh_type"] == "Other") and z[f"other_{j}_kwh_generated"] > 0]
    assert len(x) == 1; x = x[0]; k = (P.village == v) & (P.year == y) & (P.month == mo)
    assert k.sum() == 1 and P.loc[k, "kwh"].isna().all(); P.loc[k, "kwh"] = float(x)
# Northwest Arctic Borough assembly packets: Jul 2024 (Aug 2024 packet), Sep 2024 and FY25 to date (28 Oct 2024 packet); Aug printed on the chart of the same report; equals FY25 to date minus Jul and Sep
NAB = {("Shungnak-Kobuk",2024,7):21162, ("Shungnak-Kobuk",2024,8):55432-21162-17450, ("Shungnak-Kobuk",2024,9):17450,
       ("Noatak",2024,7):25761, ("Noatak",2024,8):64787-25761-17739, ("Noatak",2024,9):17739,
       # DOE final technical report DE-IE0000146 (OSTI 3359958), Figure 8, digitised
       ("Noatak",2025,4):10797, ("Noatak",2025,6):23761, ("Noatak",2025,7):13368, ("Noatak",2025,8):9469}
for (v, y, mo), x in NAB.items():
    k = (P.village == v) & (P.year == y) & (P.month == mo); assert k.sum() == 1 and P.loc[k, "kwh"].isna().all(); P.loc[k, "kwh"] = float(x)
P["kw"] = P.kw.astype(float); P.loc[(P.village == "Kotzebue") & (P.year*100+P.month < 202309), "kw"] = 576
W = {}
for v in C:
    s = v.replace(" ", "_"); q = js("power_m_"+s)["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]; d = js("power_d26_"+s)["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]
    g = {(int(k[:4]), int(k[4:])): x for k, x in q.items() if k[4:] != "13" and x > 0}
    for m in range(4, 10):
        x = [z for k, z in d.items() if int(k[4:6]) == m and z > 0]
        if len(x) >= 25: g[(2026, m)] = np.mean(x)
        c = np.mean([g[(y, m)] for y in range(2005, 2026)])
        for y in range(2012, 2027): W[(v, y, m)] = g.get((y, m), np.nan)/c
P["w"] = [W[k] for k in zip(P.village, P.year, P.month)]
def ref(q, t, wx=True): return np.array([pvw(v, t)[m-1]*k*(w if wx else 1) for v, m, k, w in zip(q.village, q.month, q.kw, q.w)])
P["E"] = ref(P, 45); P["r"] = P.kwh/P.E
gate = pd.read_csv(gatef); inA = set(map(tuple, gate[gate.tier == "A"][["village","year"]].values)); inAB = inA | set(map(tuple, gate[(gate.tier == "B") & (gate.village != "Akiachak")][["village","year"]].values))
P["sample"] = [("A" if (v, y) in inA else "B" if (v, y) in inAB else "") for v, y in zip(P.village, P.year)]
Q = P[P["sample"] == "A"]
def split(q, E, thr=.10):
    o = q.kwh.values/E < thr; d = E-q.kwh.values
    x = pd.DataFrame(dict(village=q.village.values, year=q.year.values, shut=np.where(o, d, 0), low=np.where(o, 0, d), E=E, M=q.kwh.values, shut_months=o)).groupby(["village","year"]).sum().reset_index()
    for c in ("M","shut","low"): x[c+"_pct"] = 100*x[c]/x.E
    return x
def line(n, x):
    f = x.groupby("village")[["shut_pct","low_pct"]].mean().mean()
    return dict(case=n, villages=x.village.nunique(), village_years=len(x), shut_months=int(x.shut_months.sum()), mean_pct=x.M_pct.mean(), median_pct=x.M_pct.median(),
      shut_pct=x.shut_pct.mean(), low_pct=x.low_pct.mean(), energy_pct=100*x.M.sum()/x.E.sum(), energy_shut_pct=100*x.shut.sum()/x.E.sum(), energy_low_pct=100*x.low.sum()/x.E.sum(), byvillage_shut=f.shut_pct, byvillage_low=f.low_pct)
m = split(Q, Q.E.values); kw = {v: c[3] for v, c in C.items()}
m["kwh_per_kw"] = m.M/m.village.map(kw); m["ref_kwh_per_kw"] = m.E/m.village.map(kw)
m.round(3).to_csv(out+"/village_year_results_v4.csv", index=False)
S = [line("main", m)]
for t in (.05, .25, .40): S.append(line(f"shutdown threshold {t}", split(Q, Q.E.values, t)))
for t in (30, 60):
    if all(os.path.exists(f"{rc}/pvw_{v.replace(' ','_')}_{t}.json") for v in C): S.append(line(f"tilt {t}", split(Q, ref(Q, t))))
S.append(line("no weather adjustment", split(Q, ref(Q, 45, False))))
q = P[P["sample"] != ""]; S.append(line("add 6 doubtful village-years", split(q, q.E.values)))
for v in C: q = Q[Q.village != v]; S.append(line("without "+v, split(q, q.E.values)))
for v, k in (("Noorvik", 23), ("Deering", 59.6)): S.append(line(f"{v} {k} kW", split(Q, np.where(Q.village == v, Q.E*k/kw[v], Q.E))))
q = Q[~((Q.year == 2024) & Q.village.isin(["Shungnak-Kobuk","Noatak"]))]; S.append(line("without borough-reported months", split(q, q.E.values)))
q = Q[~((Q.year == 2025) & (Q.village == "Noatak"))]; S.append(line("without digitised Noatak 2025", split(q, q.E.values)))
S = pd.DataFrame(S); S.round(2).to_csv(out+"/sensitivity_v4.csv", index=False)
g = m.groupby("village"); T = pd.DataFrame(dict(kw=pd.Series(kw), village_years=g.size(), kwh_per_kw_min=g.kwh_per_kw.min(), kwh_per_kw_median=g.kwh_per_kw.median(), kwh_per_kw_max=g.kwh_per_kw.max(),
  mean_pct=g.M_pct.mean(), shut_pct=g.shut_pct.mean(), low_pct=g.low_pct.mean()))
av = P.groupby("village").agg(all_months=("kwh","size"), missing=("kwh", lambda s: s.isna().sum())); av["shut"] = (P.r < .10).groupby(P.village).sum()
av["avail_low"] = 100*(1-(av.missing+av.shut)/av.all_months); av["avail_high"] = 100*(1-av.shut/av.all_months)
T = T.join(av); T.round(1).to_csv(out+"/village_results_v4.csv"); t = av[["all_months","missing","shut"]].sum()
P.round(4).drop(columns="kwh").to_csv(out+"/month_ratios_v4.csv", index=False)
print(T.round(1).to_string()); print(S.round(1).to_string()); print("availability all", 100*(1-(t.missing+t["shut"])/t.all_months), 100*(1-t["shut"]/t.all_months))
