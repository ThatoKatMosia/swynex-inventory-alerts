import csv
from collections import defaultdict
from datetime import datetime, timezone

INPUT_FILE = "practice-data.csv"
OUTPUT_FILE = "alert_analysis_output.csv"
BUCKET_HOURS = 8

def get_time_bucket(iso_ts: str, bucket_hours: int) -> str:
    dt = datetime.fromisoformat(iso_ts.replace("Z", "+00:00")).astimezone(timezone.utc)
    floored_hour = (dt.hour // bucket_hours) * bucket_hours
    bucket_start = dt.replace(hour=floored_hour, minute=0, second=0, microsecond=0)
    return bucket_start.strftime("%Y-%m-%dT%H:%M:%SZ")

def analyze_alerts(input_path: str, output_path: str):
    grouped = defaultdict(lambda: {
        "alert_ids": [],
        "events": [],
        "severities": [],
        "sources": set(),
        "count": 0
    })
    errors = []

    with open(input_path, mode="r", encoding="utf-8", newline="") as infile:
        reader = csv.DictReader(infile)
        for row_num, row in enumerate(reader, start=2):
            alert_id = str(row.get("alert_id", "")).strip()
            ts = str(row.get("timestamp", "")).strip()
            asset = str(row.get("asset", "")).strip()

            if not ts or not asset:
                errors.append(f"Row {row_num} ({alert_id}): Missing timestamp or asset.")
                continue

            try:
                bucket = get_time_bucket(ts, BUCKET_HOURS)
            except ValueError:
                errors.append(f"Row {row_num} ({alert_id}): Invalid ISO timestamp '{ts}'.")
                continue

            key = (bucket, asset)
            grouped[key]["alert_ids"].append(alert_id)
            grouped[key]["events"].append(row.get("event", "unknown").strip())
            grouped[key]["severities"].append(row.get("severity", "unknown").strip().lower())
            grouped[key]["sources"].add(row.get("source", "unknown").strip())
            grouped[key]["count"] += 1

    severity_rank = {"critical": 4, "high": 3, "medium": 2, "low": 1}

    with open(output_path, mode="w", encoding="utf-8", newline="") as outfile:
        fieldnames = [
            "time_window_start",
            "asset",
            "alert_count",
            "highest_severity",
            "events_sequence",
            "sources",
            "alert_ids"
        ]
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        for (bucket, asset), data in sorted(grouped.items()):
            highest_sev = max(data["severities"], key=lambda s: severity_rank.get(s, 0))
            writer.writerow({
                "time_window_start": bucket,
                "asset": asset,
                "alert_count": data["count"],
                "highest_severity": highest_sev,
                "events_sequence": "; ".join(data["events"]),
                "sources": "; ".join(sorted(data["sources"])),
                "alert_ids": "; ".join(data["alert_ids"])
            })

    print(f"Processed {sum(d['count'] for d in grouped.values())} valid alerts into {len(grouped)} groups.")
    if errors:
        print("Validation Warnings:")
        for err in errors:
            print(f" - {err}")

if __name__ == "__main__":
    analyze_alerts(INPUT_FILE, OUTPUT_FILE)
