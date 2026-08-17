import pytest
from src.data.loader import load_icsr_dataset
from src.data.validator import validate_and_clean_dataset
from src.analysis.case_analysis import analyze_cases
from src.analysis.demographic_analysis import analyze_demographics
from src.analysis.reaction_analysis import analyze_reactions
from src.analysis.outcome_analysis import analyze_outcomes
from src.analysis.alert_analysis import analyze_alerts
from src.analysis.trend_analysis import analyze_trends
from src.evidence.evidence_builder import build_all_evidence_packets
from src.validation.claim_validator import ClaimValidator

def test_evidence_packet_building():
    df, _ = load_icsr_dataset()
    df, case_df, _ = validate_and_clean_dataset(df)
    c_res = analyze_cases(case_df)
    d_res = analyze_demographics(case_df)
    r_res = analyze_reactions(df, case_df)
    o_res = analyze_outcomes(df)
    a_res = analyze_alerts(df, case_df)
    t_res = analyze_trends(df, case_df)
    
    packets = build_all_evidence_packets(c_res, d_res, r_res, o_res, a_res, t_res, case_df, df)
    assert "narrative_summary" in packets
    assert packets["narrative_summary"]["total_cases"] == 1024
    assert packets["alerts"]["fatal_expedited"] == 67

def test_claim_validator_matching():
    validator = ClaimValidator()
    evidence = {"total_cases": 1024, "serious_cases": 1023}
    text_accurate = "During the reporting period, 1,024 cases were received, of which 1,023 were serious."
    res = validator.validate_section_claims("narrative_summary", text_accurate, evidence)
    assert res['overall_status'] == "PASS"

def test_claim_validator_flagging():
    validator = ClaimValidator()
    evidence = {"total_cases": 1024, "serious_cases": 1023}
    text_inaccurate = "A total of 9,999 cases were received."
    res = validator.validate_section_claims("narrative_summary", text_inaccurate, evidence)
    assert res['flagged_claims'] >= 1
    assert res['overall_status'] == "REVIEW_RECOMMENDED"
