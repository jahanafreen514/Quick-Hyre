import json
from pathlib import Path
from typing import Dict, Any
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from src.config import OUTPUT_DIR, PRODUCT_NAME, APPLICATION_NUMBER, HOLDER_NAME
from src.utils.logging_utils import log_report

def generate_markdown_report(
    generated_sections: Dict[str, str],
    evidence_packets: Dict[str, Dict[str, Any]],
    output_path: Path
) -> str:
    log_report(f"Generating Markdown report at: {output_path}")
    
    p_rp = evidence_packets.get("reporting_period", {})
    p_case = evidence_packets.get("case_analysis", {})
    p_rx = evidence_packets.get("reaction_analysis", {})
    p_alert = evidence_packets.get("alerts", {})
    p_trend = evidence_packets.get("trends", {})
    p_index = evidence_packets.get("case_index", {})
    
    md_lines = []
    md_lines.append(f"# Periodic Adverse Drug Experience Report (PADER-Style Prototype)")
    md_lines.append(f"**Product:** {PRODUCT_NAME} ({p_rp.get('active_ingredient', 'Bisoprolol Fumarate')})  ")
    md_lines.append(f"**Application Number:** NDA {APPLICATION_NUMBER}  ")
    md_lines.append(f"**Marketing Authorization Holder:** {HOLDER_NAME}  ")
    md_lines.append(f"**Reporting Period:** {p_rp.get('reporting_period_start')} to {p_rp.get('reporting_period_end')}  ")
    md_lines.append(f"**Regulatory Framework:** FDA 21 CFR 314.80  \n")
    md_lines.append(f"---\n")

    # Table of Contents
    md_lines.append("## Table of Contents")
    md_lines.append("1. [Reporting Period](#1-reporting-period)")
    md_lines.append("2. [Narrative Summary and Analysis](#2-narrative-summary-and-analysis)")
    md_lines.append("3. [Summary Analysis of Cases](#3-summary-analysis-of-cases)")
    md_lines.append("4. [Reaction / Adverse Event Analysis](#4-reaction--adverse-event-analysis)")
    md_lines.append("5. [Serious Cases / 15-Day Alerts](#5-serious-cases--15-day-alerts)")
    md_lines.append("6. [Trends and Important Observations](#6-trends-and-important-observations)")
    md_lines.append("7. [History of Actions](#7-history-of-actions)")
    md_lines.append("8. [Case Index / Listing](#8-case-index--listing)\n")
    md_lines.append(f"---\n")

    # 1. Reporting Period
    md_lines.append("## 1. Reporting Period")
    md_lines.append(generated_sections.get("reporting_period", ""))
    md_lines.append("\n### Key Metadata Summary")
    md_lines.append(f"| Parameter | Value |")
    md_lines.append(f"| --- | --- |")
    md_lines.append(f"| Product | {PRODUCT_NAME} |")
    md_lines.append(f"| Application Number | NDA {APPLICATION_NUMBER} |")
    md_lines.append(f"| Start Date | {p_rp.get('reporting_period_start')} |")
    md_lines.append(f"| End Date | {p_rp.get('reporting_period_end')} |")
    md_lines.append(f"| Total Unique Cases | {p_rp.get('total_unique_cases_received')} |\n")

    # 2. Narrative Summary
    md_lines.append("## 2. Narrative Summary and Analysis")
    md_lines.append(generated_sections.get("narrative_summary", ""))
    md_lines.append("\n")

    # 3. Summary Analysis of Cases
    md_lines.append("## 3. Summary Analysis of Cases")
    md_lines.append(generated_sections.get("case_analysis", ""))
    md_lines.append("\n### Seriousness Criteria Breakdown")
    md_lines.append("| Seriousness Criteria | Case Count | Percentage (%) |")
    md_lines.append("| --- | --- | --- |")
    for k, v in p_case.get("seriousness_criteria_breakdown", {}).items():
        md_lines.append(f"| {k} | {v['count']} | {v['percentage']}% |")
        
    md_lines.append("\n### Age Group Distribution")
    md_lines.append("| Age Group | Case Count | Percentage (%) |")
    md_lines.append("| --- | --- | --- |")
    for k, v in p_case.get("demographics", {}).get("age_groups", {}).items():
        md_lines.append(f"| {k} | {v['count']} | {v['percentage']}% |")

    md_lines.append("\n### Sex Distribution")
    md_lines.append("| Sex Category | Case Count | Percentage (%) |")
    md_lines.append("| --- | --- | --- |")
    for k, v in p_case.get("demographics", {}).get("sex", {}).items():
        md_lines.append(f"| {k} | {v['count']} | {v['percentage']}% |")
        
    md_lines.append("\n")

    # 4. Reaction / Adverse Event Analysis
    md_lines.append("## 4. Reaction / Adverse Event Analysis")
    md_lines.append(generated_sections.get("reaction_analysis", ""))
    md_lines.append("\n### Top 10 Most Frequently Reported Preferred Terms")
    md_lines.append("| MedDRA Preferred Term (PT) | Unique Case Count | Percentage (%) |")
    md_lines.append("| --- | --- | --- |")
    for item in p_rx.get("top_overall_reactions", []):
        md_lines.append(f"| {item['reaction_pt']} | {item['case_count']} | {item['case_percentage']}% |")

    md_lines.append("\n### Reaction Outcome Summary")
    md_lines.append("| Outcome Category | Case-Reaction Count | Percentage (%) |")
    md_lines.append("| --- | --- | --- |")
    for k, v in p_rx.get("outcomes_breakdown", {}).items():
        md_lines.append(f"| {k.capitalize()} | {v['count']} | {v['percentage']}% |")
        
    md_lines.append("\n")

    # 5. Serious Cases / 15-Day Alerts
    md_lines.append("## 5. Serious Cases / 15-Day Alerts")
    md_lines.append(generated_sections.get("alerts", ""))
    md_lines.append("\n### 15-Day Expedited Case Summary Tabulation")
    md_lines.append("| Category | Count | Percentage of Total Cases (%) |")
    md_lines.append("| --- | --- | --- |")
    md_lines.append(f"| Total 15-Day Expedited Cases | {p_alert.get('total_expedited_alert_cases')} | {p_alert.get('expedited_percentage_of_total')}% |")
    md_lines.append(f"| Serious Expedited Cases | {p_alert.get('serious_expedited')} | 100.0% |")
    md_lines.append(f"| Fatal Expedited Cases | {p_alert.get('fatal_expedited')} | - |")
    md_lines.append(f"| Non-Fatal Serious Expedited Cases | {p_alert.get('non_fatal_expedited')} | - |\n")

    # 6. Trends and Important Observations
    md_lines.append("## 6. Trends and Important Observations")
    md_lines.append(generated_sections.get("trends", ""))
    md_lines.append("\n### Monthly Case Volume Distribution")
    md_lines.append("| Month | Received Case Count |")
    md_lines.append("| --- | --- |")
    for m in p_trend.get("monthly_case_counts", []):
        md_lines.append(f"| {m['month']} | {m['case_count']} |")
    md_lines.append("\n")

    # 7. History of Actions
    md_lines.append("## 7. History of Actions")
    md_lines.append(generated_sections.get("history_of_actions", ""))
    md_lines.append("\n")

    # 8. Case Index / Listing
    md_lines.append("## 8. Case Index / Listing")
    md_lines.append(generated_sections.get("case_index", ""))
    md_lines.append("\n### ICSR Sample Line Listing (First 25 Cases)")
    md_lines.append("| Safety Report ID | Date | Country | Age | Sex | Seriousness | Reactions | Outcome |")
    md_lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for c in p_index.get("sample_case_listing", []):
        rx_str = str(c['reactions'])[:35] + ("..." if len(str(c['reactions'])) > 35 else "")
        md_lines.append(f"| {c['case_id']} | {c['receivedate']} | {c['country']} | {c['age']} | {c['sex']} | {c['serious']} | {rx_str} | {c['outcome']} |")

    content = "\n".join(md_lines)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
        
    return content

def generate_html_report(md_content: str, output_path: Path) -> str:
    log_report(f"Generating HTML report at: {output_path}")
    
    # Convert simple MD to styled HTML with CSS
    import re
    body_html = md_content
    # Headers
    body_html = re.sub(r'^# (.*?)$', r'<h1 class="report-title">\1</h1>', body_html, flags=re.M)
    body_html = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', body_html, flags=re.M)
    body_html = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', body_html, flags=re.M)
    # Bold
    body_html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', body_html)
    # Tables conversion (basic HTML table parser for MD tables)
    lines = body_html.split('\n')
    in_table = False
    new_lines = []
    
    for line in lines:
        if line.startswith('|'):
            if not in_table:
                in_table = True
                new_lines.append('<table class="data-table"><thead>')
                cells = [c.strip() for c in line.split('|')[1:-1]]
                new_lines.append('<tr>' + ''.join([f'<th>{c}</th>' for c in cells]) + '</tr></thead><tbody>')
            elif '---' in line:
                continue
            else:
                cells = [c.strip() for c in line.split('|')[1:-1]]
                new_lines.append('<tr>' + ''.join([f'<td>{c}</td>' for c in cells]) + '</tr>')
        else:
            if in_table:
                in_table = False
                new_lines.append('</tbody></table>')
            new_lines.append(f'<p>{line}</p>' if line.strip() and not line.startswith('<h') and not line.startswith('<hr') else line)
            
    if in_table:
        new_lines.append('</tbody></table>')
        
    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>PADER Report - {PRODUCT_NAME}</title>
<style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #2d3748; max-width: 1000px; margin: 0 auto; padding: 40px; background-color: #f7fafc; }}
    .report-title {{ color: #1a365d; font-size: 28px; border-bottom: 3px solid #2b6cb0; padding-bottom: 10px; margin-bottom: 25px; }}
    h2 {{ color: #2c5282; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; margin-top: 35px; }}
    h3 {{ color: #2b6cb0; margin-top: 20px; }}
    .data-table {{ width: 100%; border-collapse: collapse; margin: 20px 0; background: #ffffff; box-shadow: 0 1px 3px rgba(0,0,0,0.1); border-radius: 6px; overflow: hidden; }}
    .data-table th {{ background-color: #2b6cb0; color: white; text-align: left; padding: 12px 15px; font-weight: 600; font-size: 14px; }}
    .data-table td {{ padding: 10px 15px; border-bottom: 1px solid #e2e8f0; font-size: 13.5px; }}
    .data-table tr:nth-child(even) {{ background-color: #f8fafc; }}
    .data-table tr:hover {{ background-color: #edf2f7; }}
    p {{ margin-bottom: 15px; text-align: justify; }}
    strong {{ color: #1a202c; }}
    hr {{ border: none; border-top: 1px solid #cbd5e0; margin: 30px 0; }}
</style>
</head>
<body>
{''.join(new_lines)}
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(full_html)
        
    return full_html

def generate_pdf_report(
    generated_sections: Dict[str, str],
    evidence_packets: Dict[str, Dict[str, Any]],
    output_path: Path
):
    log_report(f"Generating PDF report at: {output_path}")
    doc = SimpleDocTemplate(str(output_path), pagesize=letter, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle('ReportTitle', parent=styles['Heading1'], fontSize=20, leading=24, textColor=colors.HexColor('#1a365d'), spaceAfter=15)
    h2_style = ParagraphStyle('ReportH2', parent=styles['Heading2'], fontSize=14, leading=18, textColor=colors.HexColor('#2c5282'), spaceBefore=15, spaceAfter=10)
    body_style = ParagraphStyle('ReportBody', parent=styles['Normal'], fontSize=9.5, leading=13.5, textColor=colors.HexColor('#2d3748'), spaceAfter=8)
    
    elements = []
    
    # Title
    elements.append(Paragraph(f"Periodic Adverse Drug Experience Report (PADER-Style Prototype)", title_style))
    elements.append(Paragraph(f"<b>Product:</b> {PRODUCT_NAME} | <b>Application:</b> NDA {APPLICATION_NUMBER} | <b>Holder:</b> {HOLDER_NAME}", body_style))
    elements.append(Paragraph(f"<b>Reporting Period:</b> 2024-12-27 to 2025-12-26 | <b>Regulation:</b> FDA 21 CFR 314.80", body_style))
    elements.append(Spacer(1, 15))
    
    # Sections
    sections = [
        ("1. Reporting Period", "reporting_period"),
        ("2. Narrative Summary and Analysis", "narrative_summary"),
        ("3. Summary Analysis of Cases", "case_analysis"),
        ("4. Reaction / Adverse Event Analysis", "reaction_analysis"),
        ("5. Serious Cases / 15-Day Alerts", "alerts"),
        ("6. Trends and Important Observations", "trends"),
        ("7. History of Actions", "history_of_actions"),
        ("8. Case Index / Listing", "case_index")
    ]
    
    for title, key in sections:
        elements.append(Paragraph(title, h2_style))
        txt = generated_sections.get(key, "")
        elements.append(Paragraph(txt.replace('\n', '<br/>'), body_style))
        elements.append(Spacer(1, 10))
        
    doc.build(elements)
    log_report("PDF report generated successfully.")

def generate_all_reports(
    generated_sections: Dict[str, str],
    evidence_packets: Dict[str, Dict[str, Any]]
) -> Dict[str, Path]:
    md_path = OUTPUT_DIR / "report_output.md"
    html_path = OUTPUT_DIR / "report_output.html"
    pdf_path = OUTPUT_DIR / "report_output.pdf"
    
    md_content = generate_markdown_report(generated_sections, evidence_packets, md_path)
    generate_html_report(md_content, html_path)
    generate_pdf_report(generated_sections, evidence_packets, pdf_path)
    
    return {
        "md": md_path,
        "html": html_path,
        "pdf": pdf_path
    }
