import json
import pandas as pd
from typing import Dict, Any
from src.config import (
    PRODUCT_NAME, PRODUCT_INGREDIENT, PRODUCT_INDICATION,
    APPLICATION_NUMBER, HOLDER_NAME, REPORT_TYPE, REGULATORY_AUTHORITY
)
from src.utils.logging_utils import log_evidence

def build_all_evidence_packets(
    case_analysis: Dict[str, Any],
    demographic_analysis: Dict[str, Any],
    reaction_analysis: Dict[str, Any],
    outcome_analysis: Dict[str, Any],
    alert_analysis: Dict[str, Any],
    trend_analysis: Dict[str, Any],
    case_df: pd.DataFrame,
    df: pd.DataFrame
) -> Dict[str, Dict[str, Any]]:
    log_evidence("Assembling section-specific JSON evidence packets...")
    
    # 1. Reporting Period Packet
    p_reporting_period = {
        "section": "Reporting Period",
        "product_name": PRODUCT_NAME,
        "active_ingredient": PRODUCT_INGREDIENT,
        "approved_indications": PRODUCT_INDICATION,
        "application_number": APPLICATION_NUMBER,
        "marketing_authorization_holder": HOLDER_NAME,
        "report_type": REPORT_TYPE,
        "regulatory_authority": REGULATORY_AUTHORITY,
        "reporting_period_start": case_analysis["reporting_period_start"],
        "reporting_period_end": case_analysis["reporting_period_end"],
        "total_unique_cases_received": case_analysis["total_cases"]
    }

    # 2. Narrative Summary and Analysis Packet
    p_narrative_summary = {
        "section": "Narrative Summary and Analysis",
        "product": PRODUCT_NAME,
        "reporting_period": f"{case_analysis['reporting_period_start']} to {case_analysis['reporting_period_end']}",
        "total_cases": case_analysis["total_cases"],
        "serious_cases": case_analysis["serious_cases"],
        "serious_percentage": case_analysis["serious_percentage"],
        "non_serious_cases": case_analysis["non_serious_cases"],
        "non_serious_percentage": case_analysis["non_serious_percentage"],
        "expedited_15_day_cases": alert_analysis["total_expedited_cases"],
        "top_reported_reactions": reaction_analysis["top_reactions_overall"][:5],
        "fatal_cases": alert_analysis["fatal_expedited_cases"],
        "instructions": [
            "Summarize ONLY the figures provided in this evidence packet.",
            "Do NOT perform independent arithmetic or alter numbers.",
            "Do NOT infer medical causality or safety conclusions.",
            "Maintain an objective, neutral regulatory tone."
        ]
    }

    # 3. Summary Analysis of Cases Packet
    p_case_analysis = {
        "section": "Summary Analysis of Cases",
        "total_unique_cases": case_analysis["total_cases"],
        "serious_cases": case_analysis["serious_cases"],
        "non_serious_cases": case_analysis["non_serious_cases"],
        "seriousness_criteria_breakdown": case_analysis["seriousness_criteria"],
        "demographics": {
            "age_groups": demographic_analysis["age_group_breakdown"],
            "sex": demographic_analysis["sex_breakdown"],
            "countries": demographic_analysis["country_breakdown"]
        },
        "geographic_methodology_note": demographic_analysis["country_selection_rationale"]
    }

    # 4. Reaction / Adverse Event Analysis Packet
    p_reaction_analysis = {
        "section": "Reaction / Adverse Event Analysis",
        "total_reaction_instances": reaction_analysis["total_reaction_instances_across_rows"],
        "total_unique_case_reactions": reaction_analysis["total_unique_case_reaction_pairs"],
        "total_distinct_preferred_terms": reaction_analysis["total_distinct_preferred_terms"],
        "top_overall_reactions": reaction_analysis["top_reactions_overall"][:10],
        "top_serious_reactions": reaction_analysis["top_serious_reactions"][:10],
        "outcomes_breakdown": outcome_analysis["outcome_breakdown"],
        "system_organ_class_note": reaction_analysis["soc_note"]
    }

    # 5. Serious Cases / 15-Day Alerts Packet
    p_alerts = {
        "section": "Serious Cases / 15-Day Alerts",
        "total_expedited_alert_cases": alert_analysis["total_expedited_cases"],
        "serious_expedited": alert_analysis["serious_expedited_cases"],
        "non_serious_expedited": alert_analysis["non_serious_expedited_cases"],
        "fatal_expedited": alert_analysis["fatal_expedited_cases"],
        "non_fatal_expedited": alert_analysis["non_fatal_expedited_cases"],
        "top_alert_reactions": alert_analysis["top_alert_reactions"],
        "expectedness_note": alert_analysis["expectedness_note"]
    }

    # 6. Trends and Important Observations Packet
    p_trends = {
        "section": "Trends and Important Observations",
        "monthly_case_counts": trend_analysis["monthly_case_counts"],
        "peak_reporting_month": trend_analysis["peak_reporting_month"],
        "peak_month_volume": trend_analysis["peak_month_volume"],
        "lowest_reporting_month": trend_analysis["lowest_reporting_month"],
        "lowest_month_volume": trend_analysis["lowest_month_volume"],
        "top_reaction_monthly_trends": trend_analysis["top_reactions_monthly_trends"],
        "interpretation_guardrails": trend_analysis["interpretation_guardrails"]
    }

    # 7. History of Actions Packet
    p_history_of_actions = {
        "section": "History of Actions",
        "actions_taken": None,
        "official_status": "No safety-related actions, regulatory communications, or labeling changes were provided in the dataset for this reporting period.",
        "rule": "Do NOT invent or fabricate regulatory actions, clinical trial suspensions, or labeling modifications."
    }

    # 8. Case Index Packet (Sample top cases listing)
    case_listing = []
    # Include up to 20 representative cases for listing in evidence
    sample_cases = case_df.head(25)
    for idx, row in sample_cases.iterrows():
        sid = row['safetyreportid']
        case_listing.append({
            "case_id": int(sid),
            "receivedate": str(row.get('receivedate', '')),
            "country": str(row.get('occurcountry') or row.get('primarysource_reportercountry') or 'Unknown'),
            "age": float(row.get('patient_patientonsetage')) if pd.notnull(row.get('patient_patientonsetage')) else "Unknown",
            "sex": str(row.get('patient_patientsex', 'unknown')),
            "serious": str(row.get('serious', '')),
            "reactions": str(row.get('patient_reaction_reactionmeddrapt', '')),
            "outcome": str(row.get('patient_reaction_reactionoutcome', ''))
        })

    p_case_index = {
        "section": "Case Index / Listing",
        "total_cases_indexed": case_analysis["total_cases"],
        "sample_case_listing": case_listing
    }

    packets = {
        "reporting_period": p_reporting_period,
        "narrative_summary": p_narrative_summary,
        "case_analysis": p_case_analysis,
        "reaction_analysis": p_reaction_analysis,
        "alerts": p_alerts,
        "trends": p_trends,
        "history_of_actions": p_history_of_actions,
        "case_index": p_case_index
    }
    
    log_evidence("All 8 section-specific evidence packets assembled successfully.")
    return packets
