import os
import zipfile
from pathlib import Path

def create_submission_zip(output_zip_name: str = "haritha_chirakala_genar_challenge.zip"):
    project_dir = Path(__file__).resolve().parent
    zip_path = project_dir / output_zip_name
    
    print(f"Creating submission package ZIP: {zip_path}")
    
    # Prohibited files & folders
    EXCLUDE_DIRS = {
        "venv", ".venv", "env", "__pycache__", "node_modules", ".git", ".pytest_cache", ".idea", ".vscode"
    }
    EXCLUDE_FILES = {
        ".env", "Bisoprolol_icsr_sample_1068rows.xlsx", "Bisoprolol_icsr_sample_1068rows.csv",
        output_zip_name, "inspect_data.py", "inspect_reactions.py", "detailed_stats.py",
        "audit_wording.py", "verify_report_content.py"
    }
    EXCLUDE_EXTENSIONS = {
        ".pyc", ".pyo", ".pyd", ".ds_store", ".crdownload"
    }
    
    added_files_count = 0
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(project_dir):
            # Prune excluded directories
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            
            for file in files:
                file_path = Path(root) / file
                rel_path = file_path.relative_to(project_dir)
                
                # Check exclusions
                if file in EXCLUDE_FILES:
                    continue
                if file_path.suffix.lower() in EXCLUDE_EXTENSIONS:
                    continue
                if any(part in EXCLUDE_DIRS for part in rel_path.parts):
                    continue
                    
                zipf.write(file_path, arcname=rel_path)
                added_files_count += 1
                
    size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"\n=======================================================")
    print(f"  Submission Package ZIP Created Successfully!")
    print(f"  Filename:   {zip_path.name}")
    print(f"  Total Files: {added_files_count}")
    print(f"  Total Size:  {size_mb:.2f} MB (Target: <= 30 MB)")
    print(f"=======================================================\n")
    
    if size_mb > 30.0:
        print("WARNING: Package size exceeds 30 MB threshold!")
    else:
        print("PASS: ZIP size complies with Submission Guide (< 30 MB limit).")

if __name__ == "__main__":
    create_submission_zip()
