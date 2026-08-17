import pandas as pd
from typing import Dict, Any
from src.utils.logging_utils import log_analysis

def analyze_cases(case_df: pd.DataFrame) -> Dict[str, Any]:
    log_analysis("Computing case-level volume, seriousness, and reporting period...")
    
    total_cases = len(case_df)
    
    # Serious vs Non-serious
    serious_series = case_df['serious_clean'].value_counts()
    serious_cases = int(serious_series.get('serious', 0))
    non_serious_cases = int(serious_series.get('not serious', 0))
    
    serious_pct = round((serious_cases / total_cases) * 100, 2) if total_cases > 0 else 0.0
    non_serious_pct = round((non_serious_cases / total_cases) * 100, 2) if total_cases > 0 else 0.0

    # Seriousness criteria counts (independent flags, not mutually exclusive)
    seriousness_criteria = {}
    criteria_cols = [
        ('seriousnessdeath', 'Death'),
        ('seriousnesslifethreatening', 'Life-threatening'),
        ('seriousnesshospitalization', 'Hospitalization / Prolonged Hospitalization'),
        ('seriousnessdisabling', 'Disabling / Incapacitating'),
        ('seriousnesscongenitalanomali', 'Congenital Anomaly / Birth Defect'),
        ('seriousnessother', 'Other Medically Important Condition')
    ]
    
    for col, label in criteria_cols:
        if col in case_df.columns:
            cnt = int((case_df[col].astype(str).str.strip().str.lower() == 'yes').sum())
            seriousness_criteria[label] = {
                'count': cnt,
                'percentage': round((cnt / total_cases) * 100, 2) if total_cases > 0 else 0.0
            }
            
    # Reporting Period
    min_date = case_df['receivedate_parsed'].min()
    max_date = case_df['receivedate_parsed'].max()
    
    start_date_str = min_date.strftime('%Y-%m-%d') if pd.notnull(min_date) else "Unknown"
    end_date_str = max_date.strftime('%Y-%m-%d') if pd.notnull(max_date) else "Unknown"
    
    res = {
        'total_cases': total_cases,
        'serious_cases': serious_cases,
        'serious_percentage': serious_pct,
        'non_serious_cases': non_serious_cases,
        'non_serious_percentage': non_serious_pct,
        'seriousness_criteria': seriousness_criteria,
        'reporting_period_start': start_date_str,
        'reporting_period_end': end_date_str
    }
    
    log_analysis(f"Case analysis complete: {total_cases} total cases ({serious_cases} serious [{serious_pct}%], {non_serious_cases} non-serious [{non_serious_pct}%]).")
    return res
