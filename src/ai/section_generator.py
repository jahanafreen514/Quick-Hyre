from typing import Dict, Any
from src.ai.llm_client import LLMClient
from src.ai.prompts import prepare_section_prompt
from src.utils.logging_utils import log_ai

def generate_all_report_sections(evidence_packets: Dict[str, Dict[str, Any]], provider: str = None) -> Dict[str, str]:
    log_ai("Generating narratives for all report sections...")
    client = LLMClient(provider=provider)
    
    generated_sections = {}
    section_keys = [
        "reporting_period",
        "narrative_summary",
        "case_analysis",
        "reaction_analysis",
        "alerts",
        "trends",
        "history_of_actions",
        "case_index"
    ]
    
    for key in section_keys:
        packet = evidence_packets.get(key, {})
        prompt_text = prepare_section_prompt(key, packet)
        narrative = client.generate_section_text(prompt_text, packet)
        generated_sections[key] = narrative
        log_ai(f"Section '{key}' generated successfully ({len(narrative)} characters).")
        
    log_ai("All report section narratives generated.")
    return generated_sections
