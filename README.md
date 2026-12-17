# Macro Clock US

An offline, fail-closed replay tool for US macroeconomic data. It separates the period a number measures from the time a vintage was published. The MVP includes three BLS payroll vintages and Census advance retail sales releases.

```powershell
python -m macro_clock asof 2026-12-04T13:30:00Z --series payroll_jobs
python -m macro_clock asof 2026-12-04T13:30:00Z --series payroll_jobs --require-receipt
python -m macro_clock asof 2026-12-16T13:30:00Z --series retail_mom --period 2026-09
```

The first command returns the 3,000 revision published at that cutoff. The strict command returns `ABSTAIN` because this fixture does not claim a local first-received timestamp. This distinction is deliberate. Publication time is not evidence of your system's receipt time.

## Scope

`data/vintages.csv` retains reference period, publication time, release identifier, official URL, and value. BLS jobs values are 29,000, 60,000, and 3,000 for the September 2026 reference month as released on October 2, November 6, and December 4, 2026. Census retail data keeps the initial October 2026 value of 0.2, the December 16 revision of 0.3, and the November 2026 initial value of 0.0. The Census current PDF URL is rolling and is labeled as such.

This is a research fixture, not a live feed. It does not infer local receipt, revise a sealed result, or provide trading advice. Values and release IDs should be checked against the linked original documents before production use. No Census or BLS endorsement is implied.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The tests cover publication boundaries, timezone requirements, strict missing-receipt abstention, and same-time conflicts.

MIT licensed. Official documents remain subject to their own terms.
