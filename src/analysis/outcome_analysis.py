import pandas as pd
from typing import Dict, Any
from src.analysis.reaction_analysis import extract_reactions_dataframe
from src.utils.logging_utils import log_analysis

def analyze_outcomes(df: pd.DataFrame) -> Dict[str, Any]:
    log_analysis("Computing reaction outcome distribution...")
    rx_df = extract_reactions_dataframe(df)
    
    # Unique (case, reaction_pt) to avoid duplicate rows inflating outcomes
    unique_rx_df = rx_df.drop_duplicates(subset=['safetyreportid', 'reaction_pt'])
    total_case_reactions = len(unique_rx_df)
    
    outcome_series = unique_rx_df['outcome'].value_counts()
    
    outcomes_breakdown = {}
    for outc, cnt in outcome_series.items():
        outcomes_breakdown[str(outc)] = {
            'count': int(cnt),
            'percentage': round((int(cnt) / total_case_reactions) * 100, 2) if total_case_reactions > 0 else 0.0
        }
        
    res = {
        'total_case_reactions_analyzed': total_case_reactions,
        'outcome_breakdown': outcomes_breakdown
    }
    
    log_analysis(f"Outcome analysis complete: {len(outcomes_breakdown)} distinct outcome categories.")
    return res
