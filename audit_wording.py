import os
from pathlib import Path

root_dir = Path(r"c:\Users\hairt\Downloads\QUICKHYRE")
target_terms = ["compliant regulatory PADER", "fully regulatory-compliant", "regulatory-compliant PADER", "compliant PADER"]

found_files = []
for p in root_dir.rglob("*"):
    if p.is_file() and p.suffix in [".py", ".md", ".txt", ".yaml", ".json", ".html"]:
        if "haritha_chirakala_genar_challenge.zip" in str(p):
            continue
        try:
            content = p.read_text(encoding="utf-8")
            for term in target_terms:
                if term.lower() in content.lower():
                    found_files.append((p, term))
        except Exception:
            pass

print(f"Found {len(found_files)} occurrences:")
for p, term in found_files:
    print(f"  {p.relative_to(root_dir)}: '{term}'")
