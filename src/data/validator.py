import pandas as pd
from typing import Dict, Any, Tuple
from src.utils.logging_utils import log_validation

REQUIRED_COLUMNS = [
    'safetyreportid',
    'receivedate',
    'serious',
    'patient_reaction_reactionmeddrapt'
]

def validate_and_clean_dataset(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    log_validation("Validating dataset structure and column integrity...")
    
    # 1. Column existence check
    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset missing mandatory required columns: {missing_cols}")
        
    validation_meta = {}

    # 2. Check row counts and duplicate safetyreportid
    total_rows = len(df)
    unique_cases = df['safetyreportid'].nunique()
    duplicate_case_ids = total_rows - unique_cases
    
    log_validation(f"Total dataset rows: {total_rows}")
    log_validation(f"Unique case count (safetyreportid): {unique_cases}")
    log_validation(f"Rows with recurring safetyreportid: {duplicate_case_ids}")
    
    validation_meta['total_rows'] = total_rows
    validation_meta['unique_cases'] = unique_cases
    validation_meta['duplicate_rows_detected'] = duplicate_case_ids

    # 3. Clean receivedate
    df['receivedate_str'] = df['receivedate'].astype(str).str.split('.').str[0]
    df['receivedate_parsed'] = pd.to_datetime(df['receivedate_str'], format='%Y%m%d', errors='coerce')
    
    invalid_dates = df['receivedate_parsed'].isnull().sum()
    if invalid_dates > 0:
        log_validation(f"Warning: {invalid_dates} rows have unparseable receivedate.", level=30)
        
    validation_meta['invalid_receivedates'] = int(invalid_dates)

    # 4. Clean seriousness field
    df['serious_clean'] = df['serious'].astype(str).str.strip().str.lower()
    
    # 5. Extract case-level metadata dataframe (1 row per unique safetyreportid)
    case_df = df.drop_duplicates(subset=['safetyreportid']).copy()
    
    log_validation("Dataset validation and cleaning completed successfully.")
    return df, case_df, validation_meta
