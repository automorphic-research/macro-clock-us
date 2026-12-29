# Macro Clock US

**+29,000 → +60,000 → +3,000.** Three releases, one September payroll figure. Move the cutoff by one second to see a different answer.

[Try the payroll example](https://automorphic-research.github.io/daily-essence/002.html) · [Compare retail reports](https://automorphic-research.github.io/daily-essence/004.html) · [Report a discrepancy](https://github.com/automorphic-research/macro-clock-us/issues/new?template=vintage-check.yml&title=Vintage%20check)

[美国非农就业修订跨阈值表](payroll-crossings/payroll-crossings-v0.1.0-rc1.md) · [UTF-8 CSV](payroll-crossings/payroll-crossings-v0.1.0-rc1.csv) · v0.1.0-rc1 · CC BY 4.0 (original compilation only)

### Try the payroll crossings table

[Open the published table](https://automorphic-research.github.io/payroll-crossings/) or use the CSV above. For August 2026, the first revision moves from 162,000 to 133,000 jobs (exit), then to 186,000 (enter). The rule is strictly above 150,000 jobs. The five pairs are illustrative. The table has a different schema from the CLI sample. For corrections, include month, revision, both BLS links and the observed transition in the discrepancy form.

### Replay the separate CLI sample

Publication time determines the default cutoff. It cannot establish receipt. Append `--require-receipt` to the payroll query below to require observation evidence. The sample lacks that evidence, so expect ABSTAIN.

At the same publication instant, equivalent decimal values such as 3000 and 3000.0 with matching observation metadata retain the first representation. Different values, units, versions or sources conflict. Nonfinite values cannot establish a match.

Python 3.10+ · Standard library · No API key

```sh
git clone https://github.com/automorphic-research/macro-clock-us.git
cd macro-clock-us
python -m macro_clock asof 2026-12-04T13:29:59Z --series payroll_jobs
python -m macro_clock asof 2026-12-04T13:30:00Z --series payroll_jobs
python -m macro_clock asof 2026-12-16T13:30:00Z --series retail_mom --period 2026-10
```

Expected values in order are 60000 jobs, 3000 jobs and 0.3 percent month over month. Append `--csv your-file.csv` using [the sample schema](data/vintages.csv). Use one unit per series, timestamps with UTC offsets and one reference period per query. Missing receipts in strict mode cause abstention. The CLI prints JSON. Check its status field before using a value.

If a release looks wrong, include the official URL, release ID, cutoff, expected and observed values in an issue. Omit private data. Both Census links point to a rolling PDF, so compare release IDs before citing it.

An offline, fail-closed replay tool for US macroeconomic data. It separates the period a number measures from the time a vintage was published. The MVP includes three BLS payroll vintages and Census advance retail sales releases.

```powershell
python -m macro_clock asof 2026-12-04T13:30:00Z --series payroll_jobs
python -m macro_clock asof 2026-12-04T13:30:00Z --series payroll_jobs --require-receipt
python -m macro_clock asof 2026-12-16T13:30:00Z --series retail_mom --period 2026-10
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
