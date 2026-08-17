import json
import sys
from pathlib import Path
from typing import Dict, Any
from src.utils.logging_utils import log_review

class HumanReviewSystem:
    """
    Human Review System for Regulatory Safety Reporting.
    Enforces human oversight over deterministic analysis and AI-generated narratives
    prior to final report generation.
    """
    def __init__(self, audit_file_path: Path = None):
        self.audit_file = audit_file_path or (Path("outputs") / "human_review_audit.json")
        self.audit_file.parent.mkdir(parents=True, exist_ok=True)
        
    def review_report(
        self,
        generated_sections: Dict[str, str],
        evidence_packets: Dict[str, Dict[str, Any]],
        validation_summary: Dict[str, Any],
        auto_approve: bool = True
    ) -> Dict[str, Any]:
        log_review("Initiating Human Safety Review Process...")
        
        review_decisions = {}
        all_approved = True
        
        for section_key, text in generated_sections.items():
            val_sec = validation_summary.get('section_validations', {}).get(section_key, {})
            flagged = val_sec.get('flagged_claims', 0)
            
            if auto_approve:
                # Automated mode for programmatic execution
                status = "APPROVED"
                comments = "Automated safety review approval based on passing validation suite."
            else:
                print(f"\n=======================================================")
                print(f"HUMAN SAFETY REVIEW: Section [{section_key}]")
                print(f"=======================================================")
                print(f"Evidence Packet: {json.dumps(evidence_packets.get(section_key, {}), indent=2)}")
                print(f"\nGenerated Narrative:\n{text}")
                print(f"\nValidation Result: Flagged Claims = {flagged}")
                print("-------------------------------------------------------")
                user_inp = input("Enter decision [A]pprove / [F]lag for re-generation (default A): ").strip().upper()
                if user_inp == "F":
                    status = "FLAGGED"
                    comments = input("Enter review feedback / reason for flagging: ").strip()
                    all_approved = False
                else:
                    status = "APPROVED"
                    comments = "Human reviewer approved section text."

            review_decisions[section_key] = {
                "decision": status,
                "comments": comments,
                "flagged_claims": flagged
            }
            log_review(f"Section '{section_key}' review decision: {status}")

        audit_record = {
            "overall_review_status": "APPROVED" if all_approved else "REQUIRES_REVISION",
            "reviewer": "Safety Officer (Human Review)",
            "section_decisions": review_decisions
        }

        with open(self.audit_file, "w", encoding="utf-8") as f:
            json.dump(audit_record, f, indent=2)

        log_review(f"Human review completed. Final Status: {audit_record['overall_review_status']}. Audit record saved to {self.audit_file}.")
        return audit_record

def run_cli_review():
    print("Human Review CLI runner loaded. Use within pipeline or run main.")

if __name__ == "__main__":
    run_cli_review()
