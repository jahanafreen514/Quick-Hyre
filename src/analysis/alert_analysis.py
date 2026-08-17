import pandas as pd
from typing import Dict, Any
from src.analysis.reaction_analysis import extract_reactions_dataframe
from src.utils.logging_utils import log_analysis

def analyze_alerts(df: pd.DataFrame, case_df: pd.DataFrame) -> Dict[str, Any]:
    log_analysis("Computing 15-day expedited alert cases and sub-tabulations...")
    
    total_cases = len(case_df)
    expedited_df = case_df[case_df['fulfillexpeditecriteria'].astype(str).str.strip().str.lower() == 'yes']
    total_expedited = len(expedited_df)
    
    serious_expedited = len(expedited_df[expedited_df['serious_clean'] == 'serious'])
    non_serious_expedited = len(expedited_df[expedited_df['serious_clean'] == 'not serious'])
    
    fatal_expedited = len(expedited_df[expedited_df['seriousnessdeath'].astype(str).str.strip().str.lower() == 'yes'])
    non_fatal_expedited = serious_expedited - fatal_expedited
    
    # Reactions among alert cases
    rx_df = extract_reactions_dataframe(df)
    expedited_sids = set(expedited_df['safetyreportid'])
    expedited_rx_df = rx_df[rx_df['safetyreportid'].isin(expedited_sids)].drop_duplicates(subset=['safetyreportid', 'reaction_pt'])
    
    top_alert_rx = []
    alert_rx_counts = expedited_rx_df['reaction_pt'].value_counts().head(10)
    for pt, cnt in alert_rx_counts.items():
        top_alert_rx.append({
            'reaction_pt': str(pt),
            'count': int(cnt),
            'percentage': round((int(cnt) / total_expedited) * 100, 2) if total_expedited > 0 else 0.0
        })

    res = {
        'total_expedited_cases': total_expedited,
        'expedited_percentage_of_total': round((total_expedited / total_cases) * 100, 2) if total_cases > 0 else 0.0,
        'serious_expedited_cases': serious_expedited,
        'non_serious_expedited_cases': non_serious_expedited,
        'fatal_expedited_cases': fatal_expedited,
        'non_fatal_expedited_cases': non_fatal_expedited,
        'top_alert_reactions': top_alert_rx,
        'expectedness_note': (
            "No Company Core Data Sheet (CCDS) or approved U.S. product labeling was supplied in the dataset. "
            "Therefore, expectedness (labelled vs unlabelled) status cannot be determined deterministically "
            "and is out of scope for Version 0."
        )
    }
    
    log_analysis(f"Alert analysis complete: {total_expedited} expedited cases ({fatal_expedited} fatal, {non_fatal_expedited} non-fatal serious).")
    return res
