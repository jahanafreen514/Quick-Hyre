import pandas as pd
from typing import Dict, Any, List
from src.analysis.reaction_analysis import extract_reactions_dataframe
from src.utils.logging_utils import log_analysis

def analyze_trends(df: pd.DataFrame, case_df: pd.DataFrame) -> Dict[str, Any]:
    log_analysis("Computing monthly time-series trends and reaction variations...")
    
    # Monthly case volume
    case_df_copy = case_df.copy()
    case_df_copy['month'] = case_df_copy['receivedate_parsed'].dt.strftime('%Y-%m')
    
    monthly_counts = case_df_copy.groupby('month')['safetyreportid'].nunique().to_dict()
    
    sorted_months = sorted(monthly_counts.keys())
    monthly_trend_list = []
    for m in sorted_months:
        monthly_trend_list.append({
            'month': m,
            'case_count': int(monthly_counts[m])
        })
        
    # Peak and lowest month
    peak_month = max(monthly_counts, key=monthly_counts.get) if monthly_counts else "N/A"
    lowest_month = min(monthly_counts, key=monthly_counts.get) if monthly_counts else "N/A"

    # Monthly top reaction trends
    rx_df = extract_reactions_dataframe(df)
    rx_df['month'] = rx_df['receivedate'].astype(str).str[:6]
    rx_df['month_formatted'] = pd.to_datetime(rx_df['month'], format='%Y%m', errors='coerce').dt.strftime('%Y-%m')
    
    unique_rx_month = rx_df.drop_duplicates(subset=['safetyreportid', 'reaction_pt', 'month_formatted'])
    
    # Top 3 reactions trend across months
    top_3_pts = unique_rx_month['reaction_pt'].value_counts().head(3).index.tolist()
    reaction_monthly_trends = {}
    for pt in top_3_pts:
        pt_df = unique_rx_month[unique_rx_month['reaction_pt'] == pt]
        pt_counts = pt_df.groupby('month_formatted')['safetyreportid'].nunique().to_dict()
        reaction_monthly_trends[pt] = {m: int(pt_counts.get(m, 0)) for m in sorted_months}

    res = {
        'monthly_case_counts': monthly_trend_list,
        'peak_reporting_month': peak_month,
        'peak_month_volume': int(monthly_counts[peak_month]) if peak_month in monthly_counts else 0,
        'lowest_reporting_month': lowest_month,
        'lowest_month_volume': int(monthly_counts[lowest_month]) if lowest_month in monthly_counts else 0,
        'top_reactions_monthly_trends': reaction_monthly_trends,
        'interpretation_guardrails': (
            "All temporal and monthly patterns represent observed report submission volumes. "
            "Under post-marketing pharmacovigilance principles, numerical fluctuations do not establish "
            "causality, changes in reporting rate, or emerging safety signals without formal epidemiological investigation."
        )
    }
    
    log_analysis(f"Trend analysis complete: {len(monthly_trend_list)} monthly periods analyzed. Peak: {peak_month} ({res['peak_month_volume']} cases).")
    return res
