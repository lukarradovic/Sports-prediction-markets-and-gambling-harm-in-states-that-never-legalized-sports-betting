"""Google search analysis following DESIGN.md. Run from the repo root."""
import glob, re
import numpy as np, pandas as pd, statsmodels.formula.api as smf
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

AB = dict(zip("""Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,District of Columbia,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming""".split(","),
 "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()))
law = pd.read_csv("data/processed/state_law.csv", keep_default_na=False)
help_, kal = [], []
for f in glob.glob("data/raw/trends/*.csv"):
    d = pd.read_csv(f, skiprows=2); term, span = d.columns[1].rsplit(": ", 1); d.columns = ["name", "v"]
    d["state"] = d.name.map(AB); assert d.state.notna().all() and d.state.nunique() == 51, f
    d["v"] = pd.to_numeric(d.v, errors="coerce")
    if term == "kalshi": kal.append(d.assign(year=2026 if "/26" in span else 2025))
    else:
        assert term == "gambling addiction + gamblers anonymous + gambling help + gambling hotline", term
        mo, yr = re.match(r"\((\d+)/\d+/(\d+) ", span).groups()
        help_.append(d.assign(t=(int(yr) - 22) * 2 + (int(mo) > 6)))
h = pd.concat(help_)[["state", "t", "v"]].merge(law, on="state"); k = pd.concat(kal)[["state", "year", "v"]].merge(law, on="state")
assert sorted(h.t.unique()) == list(range(10)) and len(h) == 510
h["post"] = (h.t >= 6).astype(int); h["ly"] = np.log(h.v); h.sort_values(["state", "t"]).to_csv("data/processed/search_panel.csv", index=False)
full = h.groupby("state").v.count() == 10; print("States with blanks:", {s: int(h[(h.state == s)].v.isna().sum()) for s in full[~full].index})
bal = h[h.state.map(full)]
rng = np.random.default_rng(20261213); P = lambda v: 100 * (np.exp(v) - 1)
cl = lambda d: dict(cov_type="cluster", cov_kwds={"groups": d.state.astype("category").cat.codes}, use_t=True)
def did(d, treat="none", extra="", perm=True):
    d = d.dropna(subset=["ly"]).copy(); d["dd"] = (d.group == treat) * d.post
    f = "{} ~ {} + C(state) + C(t)" + extra; m = smf.ols(f.format("ly", "dd"), d).fit(**cl(d))
    b = m.params["dd"]; lo, hi = m.conf_int(.10).loc["dd"]; T = set(d[d.group == treat].state); pr = np.nan
    if perm and not extra:
        S = sorted(d.state.unique()); sims = []
        W = pd.get_dummies(d[["state", "t"]].astype(str), drop_first=True).astype(float).assign(c=1.).values
        M = np.eye(len(d)) - W @ np.linalg.pinv(W); y = M @ d.ly.values
        for _ in range(1999):
            x = M @ (d.state.isin(rng.choice(S, len(T), replace=False)) * d.post).values.astype(float); sims.append(x @ y / (x @ x))
        pr = (1 + (np.abs(sims) >= abs(b) - 1e-12).sum()) / 2000
    return dict(effect_pct=P(b), lo90=P(lo), hi90=P(hi), p_cluster=m.pvalues["dd"], p_perm=pr, states_treated=len(T), states_comp=d.state.nunique() - len(T))
two = ["none", "online_mature"]; A = bal[bal.group.isin(two)]; U = h[h.group.isin(two)]
out = {"Main: none vs mature online": did(A), "All available states": did(U), "Drop Jan-Jun 2026": did(A[A.t != 8]),
  "Comparison: all online except MO": did(bal[bal.group.isin(two + ["online_recent"]) & (bal.state != "MO")]),
  "Drop restricted states": did(A[A.pm_restricted == 0]), "2025 only": did(A[A.t <= 7]), "2026 only": did(A[~A.t.isin([6, 7])]),
  "State-by-season effects": did(A.assign(half=A.t % 2), extra=" + C(state):C(half)"), "State linear trends": did(A, extra=" + C(state):t"),
  "Retail-only vs mature online": did(bal[bal.group.isin(["retail_only", "online_mature"])], treat="retail_only")}
res = pd.DataFrame(out).T; res.to_csv("output/search_results.csv"); print(res.round(3).to_string())
jit = [did(A.assign(ly=np.log(A.v + rng.uniform(-.5, .5, len(A)))), perm=False)["effect_pct"] for _ in range(500)]
print("Rounding check, 2.5-97.5 pct:", np.percentile(jit, [2.5, 97.5]).round(2))
loo = pd.Series({s: did(A[A.state != s], perm=False)["effect_pct"] for s in A.state.unique()}).sort_values(); loo.to_csv("output/search_leave_one_out.csv", header=["effect_pct"]); print("LOO", loo.head(3).round(2).to_dict(), loo.tail(3).round(2).to_dict())
e = A.copy(); n = [t for t in range(10) if t != 5]
for t in n: e[f"e{t}"] = (e.group == "none") * (e.t == t).astype(int)
m = smf.ols("ly ~ " + " + ".join(f"e{t}" for t in n) + " + C(state) + C(t)", e).fit(**cl(e))
print("pre-trend p", float(m.f_test(", ".join(f"e{t} = 0" for t in range(5))).pvalue)); ci = m.conf_int(.05)
lab = [f"{'Jan-Jun' if t % 2 == 0 else 'Jul-Dec'}\n{2022 + t // 2}" for t in range(9)] + ["Jul-Nov\n2026"]
ev = pd.DataFrame([(lab[t].replace("\n", " "), t, *(P(x) for x in ((m.params[f"e{t}"], *ci.loc[f"e{t}"]) if t != 5 else (0, 0, 0)))) for t in range(10)], columns="period t pct lo hi".split())
ev.to_csv("output/search_event_study.csv", index=False); print(ev.round(1).to_string())
print("\nKalshi median state score\n", k.groupby(["group", "year"]).v.agg(["median", "min", "max"]).unstack(), "\n", k[k.group == "none"].pivot(index="state", columns="year", values="v").T)
k.to_csv("data/processed/kalshi_interest.csv", index=False)
fig, ax = plt.subplots(figsize=(8.5, 4.4))
ax.errorbar(ev.t, ev.pct, yerr=[ev.pct - ev.lo, ev.hi - ev.pct], fmt="o", color="#c2410c", capsize=3, ms=6); ax.axhline(0, color="#333", lw=.8); ax.axvline(5.5, color="#555", ls="--", lw=1)
ax.set_xticks(range(10)); ax.set_xticklabels(lab, fontsize=8.5); ax.set_ylabel("Percent change in gap since Jul-Dec 2024")
ax.set_title("Addiction-help searches: no-betting states relative to mature online states (95% CI)", loc="left", fontweight="bold", fontsize=10.5)
ax.text(5.55, ax.get_ylim()[0] + 1, " Sports contracts begin", fontsize=8.5, color="#333"); ax.spines[["top", "right"]].set_visible(False); fig.tight_layout(); fig.savefig("output/fig3_search_event_study.png", dpi=180)
