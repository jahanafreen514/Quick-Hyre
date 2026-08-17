import os
import json
from src.config import (
    LLM_PROVIDER, OPENAI_API_KEY, OPENAI_MODEL,
    GEMINI_API_KEY, GEMINI_MODEL
)
from src.utils.logging_utils import log_ai

class DeterministicFallbackLLM:
    """
    Guaranteed deterministic narrative generator.
    Converts structured evidence JSON packets into clean, professional regulatory
    narrative paragraphs without requiring live internet/API calls.
    Used when API key is not present or as a reliable fail-safe.
    """
    def generate(self, prompt_text: str, evidence: dict) -> str:
        section = evidence.get("section", "Report Section")
        
        if section == "Reporting Period":
            return (
                f"This Periodic Adverse Drug Experience Report (PADER) covers the reporting interval "
                f"from {evidence.get('reporting_period_start')} to {evidence.get('reporting_period_end')}. "
                f"The report summarizes worldwide post-marketing safety data received for {evidence.get('product_name')} "
                f"({evidence.get('active_ingredient')}) under Application Number {evidence.get('application_number')}, "
                f"held by {evidence.get('marketing_authorization_holder')}. A total of {evidence.get('total_unique_cases_received')} "
                f"unique Individual Case Safety Reports (ICSRs) were evaluated during this period."
            )
            
        elif section == "Narrative Summary and Analysis":
            top_rx_str = ", ".join([f"{r['reaction_pt']} ({r['case_count']} cases)" for r in evidence.get("top_reported_reactions", [])])
            return (
                f"During the reporting interval from {evidence.get('reporting_period')}, a total of {evidence.get('total_cases')} "
                f"unique safety cases were received for {evidence.get('product')}. Of these, {evidence.get('serious_cases')} "
                f"cases ({evidence.get('serious_percentage')}%) were classified as serious, and {evidence.get('non_serious_cases')} "
                f"case ({evidence.get('non_serious_percentage')}%) was classified as non-serious. All {evidence.get('expedited_15_day_cases')} "
                f"serious cases met 15-day expedited reporting criteria. The most frequently reported adverse reactions were {top_rx_str}. "
                f"A total of {evidence.get('fatal_cases')} cases reported a fatal outcome. All reported events are summarized strictly "
                f"from spontaneous post-marketing surveillance data."
            )
            
        elif section == "Summary Analysis of Cases":
            age_info = ", ".join([f"{k}: {v['count']} ({v['percentage']}%)" for k, v in evidence.get("demographics", {}).get("age_groups", {}).items()])
            sex_info = ", ".join([f"{k}: {v['count']} ({v['percentage']}%)" for k, v in evidence.get("demographics", {}).get("sex", {}).items()])
            crit_info = ", ".join([f"{k}: {v['count']}" for k, v in evidence.get("seriousness_criteria_breakdown", {}).items()])
            
            return (
                f"A total of {evidence.get('total_unique_cases')} unique ICSRs were submitted during the reporting window. "
                f"Analysis of patient age groups revealed the following distribution: {age_info}. "
                f"Distribution by sex was: {sex_info}. "
                f"Seriousness criteria reported (independent, non-mutually exclusive flags) were: {crit_info}. "
                f"{evidence.get('geographic_methodology_note')}"
            )
            
        elif section == "Reaction / Adverse Event Analysis":
            top_ov = ", ".join([f"{r['reaction_pt']} (n={r['case_count']})" for r in evidence.get("top_overall_reactions", [])[:5]])
            top_ser = ", ".join([f"{r['reaction_pt']} (n={r['serious_case_count']})" for r in evidence.get("top_serious_reactions", [])[:5]])
            outc_str = ", ".join([f"{k}: {v['count']} ({v['percentage']}%)" for k, v in evidence.get("outcomes_breakdown", {}).items()])
            
            return (
                f"Across all dataset records, a total of {evidence.get('total_reaction_instances')} reaction instances "
                f"corresponding to {evidence.get('total_unique_case_reactions')} unique case-reaction pairs across "
                f"{evidence.get('total_distinct_preferred_terms')} distinct MedDRA Preferred Terms were evaluated. "
                f"The most commonly reported Preferred Terms overall were {top_ov}. "
                f"The most common serious reactions were {top_ser}. "
                f"Clinical reaction outcomes were reported as: {outc_str}. "
                f"\n\nNote: {evidence.get('system_organ_class_note')}"
            )
            
        elif section == "Serious Cases / 15-Day Alerts":
            top_al = ", ".join([f"{r['reaction_pt']} ({r['count']})" for r in evidence.get("top_alert_reactions", [])[:5]])
            return (
                f"A total of {evidence.get('total_expedited_alert_cases')} ICSRs met 15-day expedited reporting criteria "
                f"during the reporting period, representing {evidence.get('expedited_percentage_of_total')}% of all received cases. "
                f"This population comprised {evidence.get('serious_expedited')} serious cases, of which {evidence.get('fatal_expedited')} "
                f"were fatal reports and {evidence.get('non_fatal_expedited')} were non-fatal serious reports. "
                f"The most frequent reactions among expedited reports were {top_al}. "
                f"\n\nNote: {evidence.get('expectedness_note')}"
            )
            
        elif section == "Trends and Important Observations":
            peak = f"{evidence.get('peak_reporting_month')} ({evidence.get('peak_month_volume')} cases)"
            lowest = f"{evidence.get('lowest_reporting_month')} ({evidence.get('lowest_month_volume')} cases)"
            return (
                f"Monthly case volume distribution demonstrated fluctuations across the 1-year reporting interval. "
                f"Peak reporting occurred in {peak}, while the lowest case volume was observed in {lowest}. "
                f"{evidence.get('interpretation_guardrails')}"
            )
            
        elif section == "History of Actions":
            return (
                f"History of Safety-Related Actions: {evidence.get('official_status')} "
                f"{evidence.get('rule')}"
            )
            
        elif section == "Case Index / Listing":
            return (
                f"This section provides an indexed listing of all {evidence.get('total_cases_indexed')} unique Individual Case "
                f"Safety Reports received during the reporting period. Below is the structured line listing detailing Case ID, "
                f"reporting date, country of occurrence, patient age, sex, seriousness classification, reported MedDRA Preferred Terms, "
                f"and clinical outcomes."
            )
            
        else:
            return f"Section summary for {section} based on approved evidence packet."

class LLMClient:
    def __init__(self, provider: str = None):
        self.provider = (provider or LLM_PROVIDER).lower()
        self.fallback = DeterministicFallbackLLM()
        
    def generate_section_text(self, prompt_text: str, evidence: dict) -> str:
        log_ai(f"Requesting section narrative via provider '{self.provider}'...")
        
        # 1. Gemini Provider
        if self.provider == "gemini" and GEMINI_API_KEY:
            try:
                from google import genai
                client = genai.Client(api_key=GEMINI_API_KEY)
                response = client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt_text,
                )
                log_ai("Successfully generated section narrative using Gemini API.")
                return response.text.strip()
            except Exception as e:
                log_ai(f"Gemini API call failed or unavailable ({e}). Switching to deterministic fallback engine.", level=30)
                return self.fallback.generate(prompt_text, evidence)
                
        # 2. OpenAI Provider
        elif self.provider == "openai" and OPENAI_API_KEY:
            try:
                import openai
                client = openai.OpenAI(api_key=OPENAI_API_KEY)
                response = client.chat.completions.create(
                    model=OPENAI_MODEL,
                    messages=[
                        {"role": "system", "content": "You are an AI safety writing assistant generating an evidence-grounded PADER-style regulatory safety-reporting prototype."},
                        {"role": "user", "content": prompt_text}
                    ],
                    temperature=0.1
                )
                log_ai("Successfully generated section narrative using OpenAI API.")
                return response.choices[0].message.content.strip()
            except Exception as e:
                log_ai(f"OpenAI API call failed or unavailable ({e}). Switching to deterministic fallback engine.", level=30)
                return self.fallback.generate(prompt_text, evidence)
                
        # 3. Deterministic Provider (Default fallback)
        else:
            log_ai("Using deterministic fallback engine (no API key required).")
            return self.fallback.generate(prompt_text, evidence)
