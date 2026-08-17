import pandas as pd
from typing import Dict, Any, List
from src.utils.logging_utils import log_analysis

def extract_reactions_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    records = []
    for idx, row in df.iterrows():
        sid = row['safetyreportid']
        is_serious = str(row.get('serious', '')).strip().lower() == 'serious'
        
        raw_pts = str(row.get('patient_reaction_reactionmeddrapt', ''))
        raw_outcomes = str(row.get('patient_reaction_reactionoutcome', ''))
        
        pts = [p.strip() for p in raw_pts.split(',') if p.strip() and p.strip().lower() != 'nan']
        outcomes = [o.strip() for o in raw_outcomes.split(',') if o.strip() and o.strip().lower() != 'nan']
        
        for i, pt in enumerate(pts):
            outc = outcomes[i] if i < len(outcomes) else 'unknown'
            records.append({
                'safetyreportid': sid,
                'reaction_pt': pt,
                'outcome': outc.lower(),
                'is_serious': is_serious,
                'receivedate': row.get('receivedate')
            })
            
    rx_df = pd.DataFrame(records)
    return rx_df

def analyze_reactions(df: pd.DataFrame, case_df: pd.DataFrame, top_n: int = 20) -> Dict[str, Any]:
    log_analysis("Computing Preferred Term reaction frequency and serious reaction rankings...")
    total_cases = len(case_df)
    
    rx_df = extract_reactions_dataframe(df)
    
    # Deduplicate to (safetyreportid, reaction_pt) to ensure case-level reaction counts
    unique_rx_df = rx_df.drop_duplicates(subset=['safetyreportid', 'reaction_pt'])
    
    total_reaction_instances = len(rx_df)
    total_unique_case_reactions = len(unique_rx_df)
    
    # 1. Overall Most Frequent Reactions (by unique case count)
    overall_counts = unique_rx_df['reaction_pt'].value_counts()
    top_overall = []
    for pt, cnt in overall_counts.head(top_n).items():
        top_overall.append({
            'reaction_pt': str(pt),
            'case_count': int(cnt),
            'case_percentage': round((int(cnt) / total_cases) * 100, 2) if total_cases > 0 else 0.0
        })
        
    # 2. Most Frequent Serious Reactions
    serious_rx_df = unique_rx_df[unique_rx_df['is_serious']]
    serious_case_count = len(case_df[case_df['serious_clean'] == 'serious'])
    serious_counts = serious_rx_df['reaction_pt'].value_counts()
    top_serious = []
    for pt, cnt in serious_counts.head(top_n).items():
        top_serious.append({
            'reaction_pt': str(pt),
            'serious_case_count': int(cnt),
            'serious_case_percentage': round((int(cnt) / serious_case_count) * 100, 2) if serious_case_count > 0 else 0.0
        })

    res = {
        'total_reaction_instances_across_rows': total_reaction_instances,
        'total_unique_case_reaction_pairs': total_unique_case_reactions,
        'top_reactions_overall': top_overall,
        'top_serious_reactions': top_serious,
        'total_distinct_preferred_terms': int(unique_rx_df['reaction_pt'].nunique()),
        'soc_note': "System Organ Class (SOC) data is not present in the supplied dataset. Analysis is provided strictly at the MedDRA Preferred Term (PT) level without external SOC mapping."
    }
    
    log_analysis(f"Reaction analysis complete: {res['total_distinct_preferred_terms']} distinct Preferred Terms analyzed.")
    return res
