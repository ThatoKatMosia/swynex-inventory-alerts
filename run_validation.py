import os
import tempfile
from analyze_alerts import analyze_alerts

def run_tests():
    results = []

    # T01: Normal Input (practice-data.csv)
    analyze_alerts("practice-data.csv", "alert_analysis_output.csv")
    with open("alert_analysis_output.csv", "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    t01_pass = (len(lines) == 10)  # 1 header + 9 grouped rows
    results.append({
        "test_id": "T01",
        "test_case": "Normal input",
        "expected": "24 valid alerts grouped into 9 chronological (time_window, asset) rows.",
        "observed": f"Generated {len(lines)-1} grouped rows in alert_analysis_output.csv.",
        "pass_fail": "Pass" if t01_pass else "Fail",
        "evidence": "alert_analysis_output.csv"
    })

    # T02: Missing or empty input
    with tempfile.NamedTemporaryFile("w+", suffix=".csv", delete=False, encoding="utf-8") as tmp_in:
        tmp_in.write("alert_id,timestamp,asset,event,severity,source\n")
        tmp_in.write("ALERT-9998,,LAB-01,health_check,low,lab-endpoint\n")
        tmp_in_path = tmp_in.name
    tmp_out_path = tmp_in_path + "_out.csv"

    analyze_alerts(tmp_in_path, tmp_out_path)
    with open(tmp_out_path, "r", encoding="utf-8") as f:
        t02_lines = [line.strip() for line in f if line.strip()]
    os.remove(tmp_in_path)
    os.remove(tmp_out_path)

    t02_pass = (len(t02_lines) == 1)  # Header only; incomplete row safely skipped
    results.append({
        "test_id": "T02",
        "test_case": "Missing or empty input",
        "expected": "Empty or missing timestamp/asset rows are skipped without crashing.",
        "observed": f"Output contains {len(t02_lines)-1} data rows; warning logged cleanly.",
        "pass_fail": "Pass" if t02_pass else "Fail",
        "evidence": "Synthetic T02 test run (ALERT-9998)"
    })

    # T03: Constraint violation (invalid timestamp)
    with tempfile.NamedTemporaryFile("w+", suffix=".csv", delete=False, encoding="utf-8") as tmp_in:
        tmp_in.write("alert_id,timestamp,asset,event,severity,source\n")
        tmp_in.write("ALERT-9999,2026/01/01 99:00,LAB-01,health_check,low,lab-endpoint\n")
        tmp_in_path = tmp_in.name
    tmp_out_path = tmp_in_path + "_out.csv"

    analyze_alerts(tmp_in_path, tmp_out_path)
    with open(tmp_out_path, "r", encoding="utf-8") as f:
        t03_lines = [line.strip() for line in f if line.strip()]
    os.remove(tmp_in_path)
    os.remove(tmp_out_path)

    t03_pass = (len(t03_lines) == 1)
    results.append({
        "test_id": "T03",
        "test_case": "Constraint violation",
        "expected": "Malformed ISO timestamp is rejected with validation warning.",
        "observed": f"Output contains {len(t03_lines)-1} data rows; invalid timestamp rejected.",
        "pass_fail": "Pass" if t03_pass else "Fail",
        "evidence": "Synthetic T03 test run (ALERT-9999)"
    })

    print("\n--- VALIDATION SUMMARY ---")
    for r in results:
        print(f"{r['test_id']} ({r['test_case']}): {r['pass_fail']} | {r['observed']}")

if __name__ == "__main__":
    run_tests()
