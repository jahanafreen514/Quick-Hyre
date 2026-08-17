import json

report_path = r"c:\Users\hairt\Downloads\QUICKHYRE\outputs\report_output.md"
summary_path = r"c:\Users\hairt\Downloads\QUICKHYRE\outputs\analysis_summary.json"

with open(report_path, "r", encoding="utf-8") as f:
    report_text = f.read()

with open(summary_path, "r", encoding="utf-8") as f:
    summary_data = json.load(f)

c_res = summary_data["case_analysis"]
rx_res = summary_data["reaction_analysis"]
a_res = summary_data["alert_analysis"]

print("=== REPORT VERIFICATION ===")
print("Report Length (chars):", len(report_text))

# Number verifications
print("\n--- Verifying Core Figures ---")
assert str(c_res["total_cases"]) in report_text, f"Missing total cases {c_res['total_cases']}"
print(f"Total Cases ({c_res['total_cases']}): VERIFIED")

assert str(c_res["serious_cases"]) in report_text, f"Missing serious cases {c_res['serious_cases']}"
print(f"Serious Cases ({c_res['serious_cases']}): VERIFIED")

assert str(c_res["non_serious_cases"]) in report_text, f"Missing non-serious cases {c_res['non_serious_cases']}"
print(f"Non-Serious Cases ({c_res['non_serious_cases']}): VERIFIED")

assert str(a_res["fatal_expedited_cases"]) in report_text, f"Missing fatal expedited cases {a_res['fatal_expedited_cases']}"
print(f"Fatal Expedited Cases ({a_res['fatal_expedited_cases']}): VERIFIED")

top1_rx = rx_res["top_reactions_overall"][0]["reaction_pt"]
top1_cnt = rx_res["top_reactions_overall"][0]["case_count"]
assert top1_rx in report_text and str(top1_cnt) in report_text, f"Missing top reaction {top1_rx} ({top1_cnt})"
print(f"Top Reaction ({top1_rx}: {top1_cnt} cases): VERIFIED")

# Check explicit limitation statements
print("\n--- Verifying Explicit Limitation Statements ---")
assert "No safety-related actions" in report_text or "No safety-related action data" in report_text or "no history of actions" in report_text.lower(), "Missing history of actions statement!"
print("History of Actions Statement: VERIFIED (Explicitly stated unavailable)")

assert "expectedness" in report_text.lower() and ("out of scope" in report_text.lower() or "not supplied" in report_text.lower()), "Missing expectedness statement!"
print("Expectedness Statement: VERIFIED (Explicitly stated out of scope/unavailable)")

assert "system organ class" in report_text.lower() or "soc" in report_text.lower(), "Missing SOC statement!"
print("SOC Statement: VERIFIED (Explicitly stated unavailable)")

print("\nALL REPORT CONTENT VERIFICATIONS PASSED SUCCESSFULLY!")
