# SWYNEX Inventory Alerts

A small Python utility that groups synthetic security alerts by UTC time window and asset, then writes a CSV summary.

## Processing pipeline

![Alert processing pipeline](docs/images/alert-processing-pipeline.svg)

## Run the sample

Requires Python 3.8+ and uses only the standard library.

```powershell
python analyze_alerts.py
```

Expected output:

```text
Processed 24 valid alerts into 9 groups.
```

The generated `alert_analysis_output.csv` contains one row per time-window and asset group.

![Sample execution and generated summary](docs/images/sample-run.svg)

## Validate

```powershell
python run_validation.py
```

The validation script exercises the sample input, a row with a missing timestamp, and a malformed timestamp.

## Data files

| File | Purpose |
| --- | --- |
| `practice-data.csv` | 24 synthetic input alerts |
| `alert_analysis_output.csv` | Example output generated from the sample |
| `data-dictionary.csv` | Input field descriptions |
| `validation-template.csv` | Validation evidence template |

## Processing details

- Timestamps are parsed as ISO 8601 and converted to UTC.
- Alerts are grouped into 8-hour windows and by asset.
- Severity ranking is `critical > high > medium > low`; unrecognized values rank below these values.
- Groups are sorted by time window and asset. `events_sequence` preserves input row order within each group; it is chronological for the supplied sample because that input is time-ordered.
- The sample identifiers, assets, and sources are synthetic.
