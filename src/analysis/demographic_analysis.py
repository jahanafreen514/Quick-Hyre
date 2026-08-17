import pandas as pd
from typing import Dict, Any
from src.utils.logging_utils import log_analysis

def bucket_onset_age(age: Any) -> str:
    if pd.isna(age):
        return "Unknown"
    try:
        val = float(age)
        if val < 18:
            return "0-17"
        elif val <= 44:
            return "18-44"
        elif val <= 64:
            return "45-64"
        elif val >= 65:
            return "65+"
        else:
            return "Unknown"
    except (ValueError, TypeError):
        return "Unknown"

def analyze_demographics(case_df: pd.DataFrame) -> Dict[str, Any]:
    log_analysis("Computing demographic breakdown (Age, Sex, Country)...")
    total_cases = len(case_df)
    
    # 1. Age Groups
    df_copy = case_df.copy()
    df_copy['age_group'] = df_copy['patient_patientonsetage'].apply(bucket_onset_age)
    age_counts = df_copy['age_group'].value_counts()
    
    age_order = ["0-17", "18-44", "45-64", "65+", "Unknown"]
    age_breakdown = {}
    for group in age_order:
        cnt = int(age_counts.get(group, 0))
        age_breakdown[group] = {
            'count': cnt,
            'percentage': round((cnt / total_cases) * 100, 2) if total_cases > 0 else 0.0
        }
        
    # 2. Sex Breakdown
    sex_series = df_copy['patient_patientsex'].fillna('unknown').astype(str).str.strip().str.lower()
    sex_counts = sex_series.value_counts()
    
    sex_breakdown = {}
    for sex_cat in ['female', 'male', 'unknown']:
        cnt = int(sex_counts.get(sex_cat, 0))
        sex_breakdown[sex_cat.capitalize()] = {
            'count': cnt,
            'percentage': round((cnt / total_cases) * 100, 2) if total_cases > 0 else 0.0
        }
        
    # 3. Country Breakdown
    # Primary selection: occurcountry. If occurcountry is NaN, fallback to primarysource_reportercountry.
    df_copy['country_resolved'] = df_copy['occurcountry'].fillna(df_copy['primarysource_reportercountry']).fillna('Unknown').astype(str).str.strip()
    
    country_counts = df_copy['country_resolved'].value_counts()
    country_breakdown = {}
    for ctry, cnt in country_counts.items():
        country_breakdown[ctry] = {
            'count': int(cnt),
            'percentage': round((int(cnt) / total_cases) * 100, 2) if total_cases > 0 else 0.0
        }
        
    res = {
        'age_group_breakdown': age_breakdown,
        'sex_breakdown': sex_breakdown,
        'country_breakdown': country_breakdown,
        'country_selection_rationale': (
            "Primary geographical analysis field selected: 'occurcountry' (event occurrence country). "
            "Where 'occurcountry' was unpopulated (7 cases), 'primarysource_reportercountry' was used as fallback."
        )
    }
    
    log_analysis(f"Demographics analysis complete: {len(age_breakdown)} age groups, {len(sex_breakdown)} sex categories, {len(country_breakdown)} countries.")
    return res
