"""Write data/processed/state_law.csv. Sources are listed in DESIGN.md."""
import csv
NONE = "AL AK CA GA HI ID MN OK SC TX UT".split()
RETAIL = "MS MT NE NM ND SD WA WI".split()
# statewide online betting: month online betting launched
ONLINE = dict(AZ="2021-09", AR="2022-03", CO="2020-05", CT="2021-10", DE="2023-12",
    FL="2023-11", IL="2020-06", IN="2019-10", IA="2019-08", KS="2022-09", KY="2023-09",
    LA="2022-01", ME="2023-11", MD="2022-11", MA="2023-03", MI="2021-01", MO="2025-12",
    NV="2010-01", NH="2019-12", NJ="2018-08", NY="2022-01", NC="2024-03", OH="2023-01",
    OR="2019-10", PA="2019-05", RI="2019-09", TN="2020-11", VT="2024-01", VA="2021-01",
    WV="2019-08", WY="2021-09", DC="2020-05")
# Sports contracts blocked or geofenced for at least one major platform by Dec 10, 2026
RESTRICTED = {"NV", "MI", "WA", "LA"}
rows = [(s, "none", "") for s in NONE] + [(s, "retail_only", "") for s in RETAIL]
rows += [(s, "online_mature" if d <= "2022-01" else "online_recent", d) for s, d in ONLINE.items()]
assert len({r[0] for r in rows}) == 51
with open("data/processed/state_law.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["state", "group", "online_launch", "pm_restricted"])
    w.writerows([*r, int(r[0] in RESTRICTED)] for r in sorted(rows))
