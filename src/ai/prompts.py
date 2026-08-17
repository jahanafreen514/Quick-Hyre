import json
from pathlib import Path
from src.config import PROMPTS_DIR
from src.utils.logging_utils import log_ai

def load_prompt_template(section_key: str) -> str:
    file_path = PROMPTS_DIR / f"{section_key}.txt"
    if not file_path.exists():
        log_ai(f"Warning: Prompt file {file_path} not found. Using default prompt format.", level=30)
        return (
            "You are a regulatory safety writing assistant.\n"
            "Summarize the following evidence packet in a professional, neutral regulatory tone:\n"
            "{evidence_json}\n"
        )
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()

def prepare_section_prompt(section_key: str, evidence_packet: dict) -> str:
    template = load_prompt_template(section_key)
    evidence_json = json.dumps(evidence_packet, indent=2)
    prompt = template.format(evidence_json=evidence_json)
    return prompt
