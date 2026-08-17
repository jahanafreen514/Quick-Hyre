import pytest
from src.data.loader import load_icsr_dataset
from src.data.validator import validate_and_clean_dataset
from src.analysis.case_analysis import analyze_cases
from src.analysis.demographic_analysis import analyze_demographics, bucket_onset_age
from src.analysis.reaction_analysis import analyze_reactions
from src.analysis.outcome_analysis import analyze_outcomes
from src.analysis.alert_analysis import analyze_alerts
from src.analysis.trend_analysis import analyze_trends

@pytest.fixture(scope="module")
def dataset_dfs():
    df, path = load_icsr_dataset()
    df, case_df, meta = validate_and_clean_dataset(df)
    return df, case_df

def test_bucket_onset_age():
    assert bucket_onset_age(10) == "0-17"
    assert bucket_onset_age(18) == "18-44"
    assert bucket_onset_age(45) == "45-64"
    assert bucket_onset_age(70) == "65+"
    assert bucket_onset_age(None) == "Unknown"

def test_case_analysis(dataset_dfs):
    df, case_df = dataset_dfs
    res = analyze_cases(case_df)
    assert res['total_cases'] == 1024
    assert res['serious_cases'] == 1023
    assert res['non_serious_cases'] == 1
    assert res['reporting_period_start'] == "2024-12-27"
    assert res['reporting_period_end'] == "2025-12-26"

def test_demographic_analysis(dataset_dfs):
    df, case_df = dataset_dfs
    res = analyze_demographics(case_df)
    age = res['age_group_breakdown']
    assert age['65+']['count'] == 675
    assert age['45-64']['count'] == 204
    assert age['18-44']['count'] == 45
    assert age['0-17']['count'] == 16
    assert age['Unknown']['count'] == 84
    
    sex = res['sex_breakdown']
    assert sex['Female']['count'] == 503
    assert sex['Male']['count'] == 493

def test_reaction_analysis(dataset_dfs):
    df, case_df = dataset_dfs
    res = analyze_reactions(df, case_df)
    top1 = res['top_reactions_overall'][0]
    assert top1['reaction_pt'] == "Acute kidney injury"
    assert top1['case_count'] == 80
    assert "System Organ Class (SOC) data is not present" in res['soc_note']

def test_alert_analysis(dataset_dfs):
    df, case_df = dataset_dfs
    res = analyze_alerts(df, case_df)
    assert res['total_expedited_cases'] == 1023
    assert res['fatal_expedited_cases'] == 67
    assert res['non_fatal_expedited_cases'] == 956

def test_trend_analysis(dataset_dfs):
    df, case_df = dataset_dfs
    res = analyze_trends(df, case_df)
    assert res['peak_reporting_month'] == "2025-07"
    assert res['peak_month_volume'] == 109
