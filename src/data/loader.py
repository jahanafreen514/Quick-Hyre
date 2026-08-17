import os
import pandas as pd
from typing import Tuple
from src.config import DEFAULT_DATASET_PATHS
from src.utils.logging_utils import log_data

def find_dataset_file(custom_path: str = None) -> str:
    if custom_path and os.path.exists(custom_path):
        return custom_path
    
    for p in DEFAULT_DATASET_PATHS:
        if os.path.exists(p):
            return p
            
    raise FileNotFoundError(
        "ICSR Safety Dataset file not found! "
        "Please ensure 'Bisoprolol_icsr_sample_1068rows.xlsx' is present."
    )

def load_icsr_dataset(file_path: str = None) -> Tuple[pd.DataFrame, str]:
    path = find_dataset_file(file_path)
    log_data(f"Loading ICSR dataset from: {path}")
    
    if path.endswith('.xlsx') or path.endswith('.xls'):
        df = pd.read_excel(path)
    elif path.endswith('.csv'):
        df = pd.read_csv(path)
    else:
        # Fallback try read_excel then read_csv
        try:
            df = pd.read_excel(path)
        except Exception:
            df = pd.read_csv(path)
            
    log_data(f"Dataset successfully loaded. Total rows: {len(df)}, Total columns: {len(df.columns)}")
    return df, path
