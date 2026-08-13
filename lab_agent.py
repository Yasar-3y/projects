import os
from pathlib import Path
import re
from datetime import datetime

class ClinicalLabAgent:
    def __init__(self, records_folder):
        self.records_folder = Path(records_folder)
        self.memory_log = []
        # Standard clinical reference ranges for heuristic validation
        self.reference_ranges = {
            "glucose": (70, 99),        # mg/dL (Normal fasting)
            "cholesterol": (0, 200),    # mg/dL (Desired < 200)
            "hemoglobin": (13.5, 17.5), # g/dL (Adult baseline)
            "heart_rate": (60, 100)     # bpm
        }

    def log(self, step_type: str, content: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {step_type}: {content}"
        self.memory_log.append(entry)
        print(entry)

    def analyze_text(self, text: str):
        text_lower = text.lower()
        findings = []
        risk_flag = "NORMAL"

        # Extract metrics using regular expression pattern matching
        for biomarker, (low, high) in self.reference_ranges.items():
            pattern = rf"{biomarker}[:\s]*(\d+\.?\d*)"
            match = re.search(pattern, text_lower)
            if match:
                val = float(match.group(1))
                if val < low:
                    findings.append(f"{biomarker.title()} is LOW at {val} (Normal: {low}-{high})")
                    risk_flag = "ATTENTION REQUIRED"
                elif val > high:
                    findings.append(f"{biomarker.title()} is ELEVATED at {val} (Normal: {low}-{high})")
                    risk_flag = "ATTENTION REQUIRED"
                else:
                    findings.append(f"{biomarker.title()} is normal at {val}")
                    
        if not findings:
            findings.append("No standard clinical biomarkers matched extraction patterns.")
            
        return risk_flag, findings

    def run(self):
        self.log("THOUGHT", "Initializing Clinical Lab Report & Biomarker Analysis Agent...")
        
        # Auto-create sample folder and mock lab reports if missing
        if not self.records_folder.exists() or not list(self.records_folder.glob("*.txt")):
            self.records_folder.mkdir(parents=True, exist_ok=True)
            self.log("ACTION", "Generating mock patient lab reports for testing...")
            
            (self.records_folder / "lab_report_john_doe.txt").write_text(
                "Patient: John Doe\nTest Date: 2026-06-12\nResults:\n- glucose: 142 mg/dL\n- cholesterol: 228 mg/dL\n- hemoglobin: 14.2 g/dL"
            )
            (self.records_folder / "lab_report_jane_smith.txt").write_text(
                "Patient: Jane Smith\nTest Date: 2026-06-14\nResults:\n- glucose: 88 mg/dL\n- cholesterol: 175 mg/dL\n- hemoglobin: 13.8 g/dL"
            )

        reports_analyzed = []
        for file_path in self.records_folder.glob("*.txt"):
            self.log("ACTION", f"Parsing diagnostic report: {file_path.name}")
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            status, findings = self.analyze_text(content)
            reports_analyzed.append({
                "file": file_path.name,
                "status": status,
                "findings": findings
            })
            self.log("OBSERVATION", f"Report '{file_path.name}' evaluated. Status: {status}")

        self.log("FINAL_ANSWER", f"Batch analysis complete. Processed {len(reports_analyzed)} patient lab reports.")
        return reports_analyzed

if __name__ == "__main__":
    print("🩺 ==================================================")
    print("🩺 Autonomous Clinical Lab Report Agent Active")
    print("🩺 ==================================================\n")
    
    target_dir = "patient_labs"
    agent = ClinicalLabAgent(target_dir)
    results = agent.run()

    print("\n📊 ==================================================")
    print("📊 CLINICAL BIOMARKER AUDIT & SUMMARY REPORT")
    print("📊 ==================================================")
    for res in results:
        print(f"File: {res['file']} | Overall Status: {res['status']}")
        for finding in res['findings']:
            print(f"   * {finding}")
        print("-" * 50)