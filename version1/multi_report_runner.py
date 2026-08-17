import sys
import yaml
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data.loader import load_icsr_dataset
from src.data.validator import validate_and_clean_dataset
from src.analysis.case_analysis import analyze_cases
from src.analysis.demographic_analysis import analyze_demographics
from src.analysis.reaction_analysis import analyze_reactions
from src.analysis.outcome_analysis import analyze_outcomes
from src.analysis.alert_analysis import analyze_alerts
from src.analysis.trend_analysis import analyze_trends
from src.utils.logging_utils import setup_logger

logger = setup_logger("v1_multi_report")

class Version1ReportEngine:
    """
    Version 1 Configuration-Driven Multi-Report Engine.
    Executes reporting tasks for PADER, PSUR, PBRER, DSUR, or CSR based on declarative YAML specs.
    """
    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        with open(self.config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)
            
    def run(self, dataset_path: str = None):
        print(f"\n=======================================================")
        print(f"   Version 1 Engine — Generating: {self.config['title']} ({self.config['report_type']})")
        print(f"   Regulatory Framework: {self.config['regulatory_framework']}")
        print(f"=======================================================\n")
        
        df, _ = load_icsr_dataset(dataset_path)
        df, case_df, _ = validate_and_clean_dataset(df)
        
        # Dispatch deterministic analyses as requested by config sections
        available_analyses = {
            "case_analysis": lambda: analyze_cases(case_df),
            "demographic_analysis": lambda: analyze_demographics(case_df),
            "reaction_analysis": lambda: analyze_reactions(df, case_df),
            "outcome_analysis": lambda: analyze_outcomes(df),
            "alert_analysis": lambda: analyze_alerts(df, case_df),
            "trend_analysis": lambda: analyze_trends(df, case_df)
        }
        
        computed_results = {}
        for section in self.config.get("sections", []):
            sec_id = section["id"]
            sec_title = section["title"]
            req_list = section.get("required_analyses", [])
            print(f"[*] Processing section [{sec_id}] '{sec_title}' requiring analyses: {req_list}")
            
            for req in req_list:
                if req not in computed_results and req in available_analyses:
                    computed_results[req] = available_analyses[req]()

        print(f"\n[+] Version 1 dynamic report processing completed successfully for {self.config['report_type']}.\n")
        return computed_results

if __name__ == "__main__":
    pader_cfg = Path(__file__).parent.parent / "configs" / "pader.yaml"
    if pader_cfg.exists():
        engine = Version1ReportEngine(str(pader_cfg))
        engine.run()
    else:
        print("Config file not found.")
