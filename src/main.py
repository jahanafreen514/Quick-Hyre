import argparse
import json
from pathlib import Path

from src.data.loader import load_icsr_dataset
from src.data.validator import validate_and_clean_dataset
from src.analysis.case_analysis import analyze_cases
from src.analysis.demographic_analysis import analyze_demographics
from src.analysis.reaction_analysis import analyze_reactions
from src.analysis.outcome_analysis import analyze_outcomes
from src.analysis.alert_analysis import analyze_alerts
from src.analysis.trend_analysis import analyze_trends
from src.evidence.evidence_builder import build_all_evidence_packets
from src.ai.section_generator import generate_all_report_sections
from src.validation.report_validator import validate_full_report
from src.review.human_review import HumanReviewSystem
from src.report.report_generator import generate_all_reports
from src.config import OUTPUT_DIR
from src.utils.logging_utils import log_data, log_report

def run_pipeline(dataset_path: str = None, interactive_review: bool = False, provider: str = None):
    print("\n================================================================================")
    print("      GenAR AI Engineering Challenge — End-to-End PADER Pipeline Engine        ")
    print("================================================================================\n")
    
    # PHASE 1 & 3: Load & Validate Dataset
    df, loaded_path = load_icsr_dataset(dataset_path)
    df, case_df, validation_meta = validate_and_clean_dataset(df)
    
    # PHASE 4 & 5: Run Deterministic Analyses
    case_res = analyze_cases(case_df)
    demo_res = analyze_demographics(case_df)
    rx_res = analyze_reactions(df, case_df)
    outc_res = analyze_outcomes(df)
    alert_res = analyze_alerts(df, case_df)
    trend_res = analyze_trends(df, case_df)
    
    # Save Machine-Readable Analysis Summary & Data Quality Report
    summary_data = {
        "dataset_file": loaded_path,
        "validation_metadata": validation_meta,
        "case_analysis": case_res,
        "demographic_analysis": demo_res,
        "reaction_analysis": rx_res,
        "outcome_analysis": outc_res,
        "alert_analysis": alert_res,
        "trend_analysis": trend_res
    }
    
    summary_json_path = OUTPUT_DIR / "analysis_summary.json"
    with open(summary_json_path, "w", encoding="utf-8") as f:
        json.dump(summary_data, f, indent=2)
    log_data(f"Analysis summary saved to: {summary_json_path}")
    
    dq_report_path = OUTPUT_DIR / "data_quality_report.md"
    with open(dq_report_path, "w", encoding="utf-8") as f:
        f.write(f"# ICSR Data Quality & Validation Summary\n\n")
        f.write(f"- **Source Dataset File:** `{loaded_path}`\n")
        f.write(f"- **Total Rows:** {validation_meta['total_rows']}\n")
        f.write(f"- **Unique Safety Report IDs (Cases):** {validation_meta['unique_cases']}\n")
        f.write(f"- **Rows with recurring Safety Report ID:** {validation_meta['duplicate_rows_detected']}\n")
        f.write(f"- **Invalid Receive Dates:** {validation_meta['invalid_receivedates']}\n")
        f.write(f"- **Date Range:** {case_res['reporting_period_start']} to {case_res['reporting_period_end']}\n")
        f.write(f"- **Serious Cases:** {case_res['serious_cases']} ({case_res['serious_percentage']}%)\n")
        f.write(f"- **Non-Serious Cases:** {case_res['non_serious_cases']} ({case_res['non_serious_percentage']}%)\n")
    log_data(f"Data quality report saved to: {dq_report_path}")

    # PHASE 7: Build Evidence Packets
    evidence_packets = build_all_evidence_packets(
        case_res, demo_res, rx_res, outc_res, alert_res, trend_res, case_df, df
    )

    # PHASE 8: Section-Specific AI Generation
    generated_sections = generate_all_report_sections(evidence_packets, provider=provider)

    # PHASE 9: Claim & Evidence Validation
    validation_summary = validate_full_report(generated_sections, evidence_packets)
    
    val_json_path = OUTPUT_DIR / "claim_validation_summary.json"
    with open(val_json_path, "w", encoding="utf-8") as f:
        json.dump(validation_summary, f, indent=2)

    # PHASE 10: Human Review System
    hrs = HumanReviewSystem()
    review_audit = hrs.review_report(
        generated_sections, evidence_packets, validation_summary, auto_approve=not interactive_review
    )

    # PHASE 11: Final Report Generation (MD, HTML, PDF)
    reports = generate_all_reports(generated_sections, evidence_packets)

    print("\n================================================================================")
    print("                          PIPELINE EXECUTION COMPLETE                           ")
    print("================================================================================")
    print(f"  [+] Markdown Report: {reports['md']}")
    print(f"  [+] HTML Report:     {reports['html']}")
    print(f"  [+] PDF Report:      {reports['pdf']}")
    print(f"  [+] Analysis Data:   {summary_json_path}")
    print(f"  [+] Audit Log:       {OUTPUT_DIR / 'human_review_audit.json'}")
    print("================================================================================\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GenAR Regulatory Safety Reporting Pipeline")
    parser.add_argument("--data", type=str, help="Path to ICSR dataset Excel/CSV file")
    parser.add_argument("--interactive", action="store_true", help="Run interactive CLI human review mode")
    parser.add_argument("--provider", type=str, choices=["gemini", "openai", "deterministic"], help="AI Provider override")
    args = parser.parse_args()
    
    run_pipeline(dataset_path=args.data, interactive_review=args.interactive, provider=args.provider)
