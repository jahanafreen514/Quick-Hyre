from typing import Dict, Any
from src.validation.claim_validator import ClaimValidator
from src.utils.logging_utils import log_validation

def validate_full_report(
    generated_sections: Dict[str, str],
    evidence_packets: Dict[str, Dict[str, Any]]
) -> Dict[str, Any]:
    log_validation("Executing full report claim validation suite...")
    validator = ClaimValidator()
    
    section_results = {}
    total_flagged = 0
    total_passed = 0
    
    for section_key, text in generated_sections.items():
        evidence = evidence_packets.get(section_key, {})
        v_res = validator.validate_section_claims(section_key, text, evidence)
        section_results[section_key] = v_res
        total_flagged += v_res['flagged_claims']
        total_passed += v_res['passed_claims']
        
    report_status = "APPROVED" if total_flagged == 0 else "REQUIRES_HUMAN_REVIEW"
    
    summary = {
        'overall_report_status': report_status,
        'total_claims_passed': total_passed,
        'total_claims_flagged': total_flagged,
        'section_validations': section_results
    }
    
    log_validation(f"Report validation completed. Overall status: {report_status} ({total_passed} claims passed, {total_flagged} flagged).")
    return summary
