import pytest
from src.data.loader import load_icsr_dataset, find_dataset_file
from src.data.validator import validate_and_clean_dataset

def test_dataset_loading_and_validation():
    df, path = load_icsr_dataset()
    assert len(df) == 1068
    
    df_clean, case_df, meta = validate_and_clean_dataset(df)
    assert meta['total_rows'] == 1068
    assert meta['unique_cases'] == 1024
    assert len(case_df) == 1024
