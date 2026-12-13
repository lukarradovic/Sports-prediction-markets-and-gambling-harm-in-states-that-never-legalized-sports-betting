"""Bankruptcy analysis following DESIGN.md. Run from the repo root."""
import glob, re
import numpy as np, pandas as pd, statsmodels.formula.api as smf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

law = pd.read_csv("data/processed/state_law.csv", keep_default_na=False)
rows = []
for f in sorted(glob.glob("data/raw/bankruptcy/*.xlsx")):
    y, m = map(int, re.search(r"_(\d{4})_(\d{2})\.xlsx", f).groups())
    d = pd.read_excel(f, header=None)
    title = " ".join(d.iloc[:4, 0].dropna().astype(str))
    month = {3: "March 31", 6: "June 30", 9: "September 30", 12: "December 31"}[m]
    assert f"Ending {month}, {y}" in title, (f, title)
    hdr = d.iloc[:6, 11].astype(str).str.replace("\n", " ").tolist()
    assert any("All" in h for h in hdr), hdr
    total = None
    for _, r in d.iterrows():
        k = str(r[0]).strip()
        if k == "Total": total = r[11]
        mm = re.match(r"^([A-Z]{2,3})(?=$|,|\s|²)", k)
        if mm: rows.append((mm.group(1), y, m // 3, r[11], r[12], total))
p = pd.DataFrame(rows, columns="state year q filings ch7 total".split())
# "-" in these tables is the breakdown of a zero total, so it means 0
p[["filings", "ch7", "total"]] = p[["filings", "ch7", "total"]].replace(r"^\s*-\s*$", 0, regex=True).astype(float)
chk = p.groupby(["year", "q"]).agg(s=("filings", "sum"), t=("total", "first"))
assert (chk.s == chk.t).all(), chk  # every district is captured, including territories
p = p.groupby(["state", "year", "q"], as_index=False)[["filings", "ch7"]].sum().merge(law, on="state")
assert len(p) == 51 * 19, len(p)
p["t"] = (p.year - 2022) * 4 + p.q - 1          # 2024Q4 = 11, 2025Q1 = 12
p["post"] = (p.t >= 12).astype(int)
p["ly"], p["l7"] = np.log(p.filings), np.log(p.ch7)
p.to_csv("data/processed/bankruptcy_panel.csv", index=False)

rng = np.random.default_rng(20261213)
def within(d, v):
    return d[v] - d.groupby("state")[v].transform("mean") - d.groupby("t")[v].transform("mean") + d[v].mean()
def did(d, y="ly", extra="", treat="none", perm=True):
    d = d.copy(); d["tr"] = (d.group == treat).astype(int); d["dd"] = d.tr * d.post
    m = smf.ols(f"{y} ~ dd + C(state) + C(t){extra}", d).fit(cov_type="cluster", cov_kwds={"groups": d.state.astype("category").cat.codes}, use_t=True)
    b, se = m.params["dd"], m.bse["dd"]; lo, hi = m.conf_int(.10).loc["dd"]
    pr = np.nan
    if perm and not extra:
        S = sorted(d.state.unique()); n = d[d.tr == 1].state.nunique()
        Y = within(d, y).values
        def beta(tr):
            x = d.assign(x=d.state.isin(tr) * d.post); xx = within(x, "x").values
            return (xx @ Y) / (xx @ xx)
        sims = np.array([beta(set(rng.choice(S, n, replace=False))) for _ in range(1999)])
        assert abs(beta(set(d[d.tr == 1].state)) - b) < 1e-8
        pr = (1 + (abs(sims) >= abs(b)).sum()) / 2000
    g = lambda v: 100 * (np.exp(v) - 1)
    return dict(effect_pct=g(b), lo90=g(lo), hi90=g(hi), p_cluster=m.pvalues["dd"], p_perm=pr,
                states_treated=d[d.tr == 1].state.nunique(), states_comp=d[d.tr == 0].state.nunique())

A = p[p.group.isin(["none", "online_mature"])]
B = p[p.group.isin(["none", "online_mature", "online_recent"]) & (p.state != "MO")]
out = {"Main: none vs mature online": did(A), "Chapter 7 only": did(A, "l7"),
  "Comparison: all online except MO": did(B), "Drop restricted states": did(A[A.pm_restricted == 0]),
  "2025 only": did(A[A.year <= 2025]), "2026 only": did(A[A.year != 2025]),
  "State-by-season effects": did(A, extra=" + C(state):C(q)"),
  "State linear trends": did(A, extra=" + C(state):t"),
  "Retail-only vs mature online": did(p[p.group.isin(["retail_only", "online_mature"])], treat="retail_only")}
res = pd.DataFrame(out).T; res.to_csv("output/bankruptcy_results.csv"); print(res.round(3).to_string())
loo = pd.Series({s: did(A[A.state != s], perm=False)["effect_pct"] for s in A.state.unique()}).sort_values()
loo.to_csv("output/bankruptcy_leave_one_out.csv", header=["effect_pct"]); print("\nLOO", loo.head(3).round(2).to_dict(), loo.tail(3).round(2).to_dict())

# event study
e = A.copy(); e["tr"] = (e.group == "none").astype(int); names = []
for t in range(19):
    if t != 11: e[f"e{t}"] = e.tr * (e.t == t); names.append(f"e{t}")
m = smf.ols("ly ~ " + " + ".join(names) + " + C(state) + C(t)", e).fit(cov_type="cluster", cov_kwds={"groups": e.state.astype("category").cat.codes}, use_t=True)
# 11 pre-period restrictions, 31 clusters
pre = m.f_test(", ".join(f"e{t} = 0" for t in range(11))); print("\npre-trend p", float(pre.pvalue))
ci = m.conf_int(.05); ev = pd.DataFrame([(t, m.params.get(f"e{t}", 0), *(ci.loc[f"e{t}"] if t != 11 else (0, 0))) for t in range(19)], columns="t b lo hi".split())
ev["quarter"] = [f"{2022+t//4}Q{t%4+1}" for t in ev.t]; ev.to_csv("output/bankruptcy_event_study.csv", index=False); print(ev.round(3).to_string())

g = p[p.group.isin(["none", "retail_only", "online_mature"])].groupby(["group", "t"]).filings.sum().unstack(0)
idx = 100 * g / g.loc[8:11].mean(); print("\n", idx.round(1).to_string())
raw = p.groupby(["group", "year"]).filings.sum().unstack(); print(raw)
lab = ev.quarter.tolist()
fig, ax = plt.subplots(figsize=(8.5, 4.6))
for c, n, col in [("none", "No legal sports betting (11 states)", "#c2410c"), ("online_mature", "Online betting since Jan 2022 or earlier (19 states + DC)", "#1d4ed8")]:
    ax.plot(idx.index, idx[c], color=col, lw=2.2, marker="o", ms=4, label=n)
ax.axvline(11.5, color="#555", ls="--", lw=1); ax.text(11.6, ax.get_ylim()[0] + 1, "Sports contracts\nbegin, early 2025", fontsize=8.5, color="#333")
ax.set_xticks(range(0, 19, 2)); ax.set_xticklabels(lab[::2], fontsize=8.5); ax.set_ylabel("Index, 2024 average = 100")
ax.set_title("Nonbusiness bankruptcy filings", loc="left", fontweight="bold"); ax.legend(frameon=False, fontsize=9); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("output/fig1_bankruptcy_index.png", dpi=180)
fig, ax = plt.subplots(figsize=(8.5, 4.2)); P = lambda v: 100 * (np.exp(v) - 1)
ax.errorbar(ev.t, P(ev.b), yerr=[P(ev.b) - P(ev.lo), P(ev.hi) - P(ev.b)], fmt="o", color="#c2410c", capsize=3); ax.axhline(0, color="#333", lw=.8); ax.axvline(11.5, color="#555", ls="--", lw=1)
ax.set_xticks(range(0, 19, 2)); ax.set_xticklabels(lab[::2], fontsize=8.5); ax.set_ylabel("Percent gap relative to 2024Q4")
ax.set_title("Filings gap: no-legal-betting states vs mature online states (95% CI)", loc="left", fontweight="bold", fontsize=11); ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("output/fig2_bankruptcy_event_study.png", dpi=180)
