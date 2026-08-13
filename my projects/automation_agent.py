import os
import shutil
from pathlib import Path
from datetime import datetime

class AutomationAgent:
    def __init__(self, target_directory):
        self.target_dir = Path(target_directory)
        # Define the agent's sorting rules/knowledge base
        self.rules = {
            "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"],
            "Documents": [".pdf", ".docx", ".txt", ".csv", ".xlsx", ".pptx", ".md"],
            "Code": [".py", ".js", ".html", ".css", ".json", ".cpp", ".sql"],
            "Archives": [".zip", ".tar", ".gz", ".rar", ".dmg"],
            "Applications": [".exe", ".app", ".pkg", ".sh"]
        }
        self.memory_log = []

    def log(self, action: str, detail: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {action}: {detail}"
        self.memory_log.append(entry)
        print(entry)

    def run(self):
        self.log("THOUGHT", f"Scanning target workspace directory: {self.target_dir.absolute()}")
        
        if not self.target_dir.exists():
            self.log("ERROR", "Target directory does not exist.")
            return self.memory_log

        # Ensure category folders exist
        for category in self.rules.keys():
            cat_path = self.target_dir / category
            cat_path.mkdir(exist_ok=True)

        files_moved = 0
        
        # Autonomous loop to inspect and sort each file
        for item in self.target_dir.iterdir():
            if item.is_file() and item.name != "automation_agent.py":
                ext = item.suffix.lower()
                moved = False
                
                for category, extensions in self.rules.items():
                    if ext in extensions:
                        dest_path = self.target_dir / category / item.name
                        
                        # Handle duplicate filenames safely
                        if dest_path.exists():
                            dest_path = self.target_dir / category / f"{item.stem}_{int(datetime.now().timestamp())}{ext}"
                        
                        self.log("ACTION", f"Moving '{item.name}' -> '{category}/'")
                        shutil.move(str(item), str(dest_path))
                        files_moved += 1
                        moved = True
                        break
                
                if not moved:
                    self.log("OBSERVATION", f"Skipped '{item.name}' (Unmatched extension: {ext})")

        summary = f"Cleanup complete! Successfully organized {files_moved} files into structured directories."
        self.log("FINAL_ANSWER", summary)
        return self.memory_log

if __name__ == "__main__":
    # Target your local Downloads folder or any test folder path
    target_path = Path.home() / "Downloads"
    
    print("🤖 ========================================")
    print("🤖 Autonomous File Automation Agent Active")
    print("🤖 ========================================")
    
    agent = AutomationAgent(target_path)
    agent.run()