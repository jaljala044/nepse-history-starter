# NEPSE History Starter

Use this private repository to check and upload daily Nepal Stock Exchange price history. OHLCV stands for open, high, low, close, and volume. Python validates the CSV and prepares the archive on your Mac. GitHub Desktop uploads the changes after you review them.

## 1. Get Python and clone the repository

1. Open **Terminal** and run `python3 --version`. Use Python 3.10 or later. If needed, install it from [Python for macOS](https://www.python.org/downloads/macos/). The importer uses the Python standard library.
2. Install [GitHub Desktop](https://desktop.github.com/) and sign in as `jaljala044`.
3. In GitHub Desktop, choose **File → Clone Repository**, select `jaljala044/nepse-history-starter`, and click **Clone**. Note the **Local Path**. [GitHub Desktop cloning guide](https://docs.github.com/en/desktop/adding-and-cloning-repositories/cloning-and-forking-repositories-from-github-desktop?platform=mac).
4. In Terminal, go to the clone. If you cloned to a different location, use your **Local Path** in this command.

```bash
cd ~/Documents/GitHub/nepse-history-starter
```

## 2. Preview the practice CSV

```bash
python3 nepse_history_import.py --repo . --input examples/DEMO_OHLCV.csv --source "Synthetic practice data"
```

Expect `3 new / 3 unique input rows` and `Preview only`. The practice CSV uses fictional prices and belongs in `examples/`.

## 3. Preview one real stock CSV

Use one daily, unadjusted export. For example, save an NRN export as `NRN_OHLCV.csv` in **Downloads**. Use your actual filename and replace the source text with the publisher name and export URL.

```bash
python3 nepse_history_import.py --repo . --input ~/Downloads/NRN_OHLCV.csv --source "Publisher name and export URL"
```

Use Gregorian dates in `YYYY-MM-DD` format. A one-stock CSV can use the header `Date,Open,High,Low,Close,Volume`. Use a `SYMBOL_OHLCV.csv` filename, or pass `--symbol SYMBOL` if the symbol is absent from the CSV and filename. A combined CSV can use `Date,Symbol,Open,High,Low,Close,Volume`.

Review the symbol and new-row count. Identical dates are skipped. A date with conflicting prices stops the import for review. To add dates to an existing archive, confirm the same unadjusted price basis and include `--merge-existing-ohlcv`.

## 4. Prepare the files and send the commit to GitHub

After a successful real-data preview, run the same command with `--write` at the end. The importer writes the stock CSV under `03_stock_charts_ohlcv/` and a source record with input and output hashes under `historical_imports/`.

In GitHub Desktop, open **Changes** and review the generated CSV and source record. Make sure your data provider permits storing the export in this repository. Enter a summary such as `Import NRN daily price history`, click **Commit to main**, then click **Push origin**. Refresh the repository page on GitHub to confirm both files appear. [GitHub Desktop commit and push guide](https://docs.github.com/en/desktop/making-changes-in-a-branch/committing-and-reviewing-changes-to-your-project-in-github-desktop?platform=mac).

## Supplemental scanner inputs

The verified broker summaries, price-gap fills, sector inputs, and corporate-action audit are documented in [scanner_inputs](scanner_inputs/README.md).


## Optional shared validation reuse

The importer can reuse deterministic parsing results for byte-identical files when it is
connected to the same durable SQLite registry used by other project repositories. This
avoids parsing the same unchanged input again; changed file bytes, schema versions or
validator versions force a new validation.

Install the shared package from the reviewed NEPSE SMC Data release/branch:

```bash
python -m pip install "git+https://github.com/jaljala044/nepse-smc-data.git@3c42c510d10b73f332324be7019f0b2d45beb6ef"
```

Then add the optional registry argument to an existing preview/import command:

```bash
python nepse_history_import.py --repo /path/to/history-checkout \
  --input /path/to/input/NABIL_OHLCV.csv --kind ohlcv \
  --source "authorized source export" \
  --validation-registry /shared/nepse/validation/registry.sqlite3
```

The database path must resolve to the same durable shared storage for processes expected
to share results. Separate GitHub-hosted runners do not share local files automatically.
Without this option, the importer's existing validation behavior is unchanged.

A cache hit reuses normalized parsing results only. It does not approve source authorization,
source lineage, historical coverage, trading-session completeness, cross-source reconciliation,
or canonical promotion. Keep all existing evidence gates and inspect the generated import
manifest as usual. The registry should be backed up and access-controlled; do not commit a
live database or provider credentials to Git.
