import re
from typing import Dict, Any, List
from src.utils.logging_utils import log_validation

class ClaimValidator:
    """
    Deterministic validator that extracts numerical claims from generated LLM narratives
    and checks them against the source evidence packet.
    """
    def __init__(self):
        pass

    def extract_numbers_with_context(self, text: str) -> List[Dict[str, Any]]:
        # Regex to capture numbers (integers, floats, percentages)
        pattern = r'\b(\d{1,3}(?:,\d{3})*|\d+)(?:\.(\d+))?%?\b'
        matches = []
        for m in re.finditer(pattern, text):
            raw_str = m.group(0)
            clean_str = raw_str.replace(',', '').replace('%', '')
            try:
                val = float(clean_str) if '.' in clean_str else int(clean_str)
                # context window
                start = max(0, m.start() - 30)
                end = min(len(text), m.end() + 30)
                snippet = text[start:end].replace('\n', ' ')
                matches.append({
                    'raw': raw_str,
                    'value': val,
                    'snippet': snippet
                })
            except ValueError:
                continue
        return matches

    def validate_section_claims(self, section_key: str, generated_text: str, evidence: dict) -> Dict[str, Any]:
        log_validation(f"Validating factual claims for section '{section_key}'...")
        
        extracted = self.extract_numbers_with_context(generated_text)
        
        # Flatten evidence numerical values into a lookup set
        evidence_values = set()
        
        def collect_values(obj):
            if isinstance(obj, (int, float)):
                evidence_values.add(obj)
                # If int, add float equivalent as well
                if isinstance(obj, int):
                    evidence_values.add(float(obj))
                elif isinstance(obj, float):
                    evidence_values.add(round(obj, 1))
                    evidence_values.add(round(obj, 2))
            elif isinstance(obj, str):
                # parse numeric strings or dates like 2024-12-27
                date_nums = re.findall(r'\b\d+\b', obj)
                for dn in date_nums:
                    try:
                        evidence_values.add(int(dn))
                        evidence_values.add(float(dn))
                    except ValueError:
                        pass
                try:
                    v = float(obj.replace(',', '').replace('%', ''))
                    evidence_values.add(v)
                except ValueError:
                    pass
            elif isinstance(obj, dict):
                for k, v in obj.items():
                    collect_values(v)
            elif isinstance(obj, list):
                for item in obj:
                    collect_values(item)
                    
        collect_values(evidence)

        validated_claims = []
        passed_count = 0
        flagged_count = 0

        # Known standard constants (e.g. section numbers 21 CFR 314.80, age bounds 0-17, 18-44, 45-64, 65+, top 5, top 10, 100%, 15-day)
        standard_constants = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 17, 18, 21, 44, 45, 64, 65, 80, 81, 314, 100, 100.0, 0.0}

        for claim in extracted:
            val = claim['value']
            if val in standard_constants or val in evidence_values:
                status = "PASS"
                passed_count += 1
            else:
                status = "FLAG_FOR_HUMAN_REVIEW"
                flagged_count += 1
                
            validated_claims.append({
                'extracted_value': claim['raw'],
                'context': claim['snippet'],
                'status': status
            })

        overall_status = "PASS" if flagged_count == 0 else "REVIEW_RECOMMENDED"
        
        res = {
            'section_key': section_key,
            'overall_status': overall_status,
            'total_numbers_checked': len(extracted),
            'passed_claims': passed_count,
            'flagged_claims': flagged_count,
            'claim_details': validated_claims
        }
        
        log_validation(f"Section '{section_key}' validation result: {overall_status} ({passed_count} passed, {flagged_count} flagged).")
        return res
