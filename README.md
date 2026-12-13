# Prediction markets and gambling harm in states without legal sports betting

**Question:** Since sports prediction markets became available nationwide in 2025, are states without legal sports betting seeing the same signs of gambling harm as states with it?

**Answer so far: inconclusive.** Relative to states with established online betting, no-betting states saw addiction-help searches grow an estimated 11% more (90% range -1% to +25%) and consumer bankruptcies 3% more (-4% to +10%) after early 2025. Neither difference is statistically clear, and much of the search shift came before sports contracts launched.

- [Policy memo](memo/policy_memo.md)
- [Study design](DESIGN.md), written before any results by state group were computed
- Full results: [searches](output/search_results.csv), [bankruptcy](output/bankruptcy_results.csv)

## Reproduce
Google Trends files were exported by hand from [these links](data/raw/trends/EXPORT_LINKS.md). Google samples its data, so a fresh export may differ slightly.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
bash code/01_download_bankruptcy.sh        # optional, raw files are included
.venv/bin/python code/02_code_states.py
.venv/bin/python code/03_bankruptcy.py
.venv/bin/python code/04_searches.py
```

## Known limits
- There is no unexposed comparison group, so total harm cannot be estimated.
- For bankruptcy, the pre-2025 trend test rejects equal trends (p = 0.009). It tests 11 quarters with 31 states, so it is imprecise, but it is a real warning.
- State law coding comes from media guides, not statutes, and should be checked against state regulators before publication.
- The earlier bankruptcy research is cited through news coverage; the paper itself could not be opened.

Analysis and drafting were done with help from Claude Code.
