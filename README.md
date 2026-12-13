# Prediction markets and gambling harm in states without legal sports betting

**Question:** Since sports prediction markets became available nationwide in 2025, are states without legal sports betting seeing the same signs of gambling harm as states with it?

**Status: draft.** Bankruptcy results are in and are inconclusive. Google search results, the primary measure, are still to be added.

- [Policy memo](memo/policy_memo.md)
- [Study design](DESIGN.md), written before any results by state group were computed
- [Full bankruptcy results](output/bankruptcy_results.csv)

## Reproduce
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
bash code/01_download_bankruptcy.sh        # optional, raw files are included
.venv/bin/python code/02_code_states.py
.venv/bin/python code/03_bankruptcy.py
```

## Known limits
- There is no unexposed comparison group, so total harm cannot be estimated.
- The pre-2025 trend test rejects equal trends (p = 0.009). It tests 11 quarters with 31 states, so it is imprecise, but it is a real warning.
- State law coding comes from media guides, not statutes, and should be checked against state regulators before publication.
- The earlier bankruptcy research is cited through news coverage; the paper itself could not be opened.

Analysis and drafting were done with help from Claude Code.
