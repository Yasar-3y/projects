bjbimport os
from pathlib import Path
import re
from datetime import datetime

class SupportTriageAgent:
    def __init__(self, tickets_folder):
        self.tickets_folder = Path(tickets_folder)
        self.memory_log = []
        
        # Classification rules mapping keywords to operational categories
        self.category_rules = {
            "Bug Report": ["crash", "error", "bug", "broken", "fail", "frozen"],
            "Billing Inquiry": ["charge", "invoice", "refund", "subscription", "payment", "receipt"],
            "Feature Request": ["add", "feature", "suggestion", "wish", "integrate", "support for"],
            "Account Access": ["login", "password", "locked", "signin", "auth", "credential"]
        }

    def log(self, step_type: str, content: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] {step_type}: {content}"
        self.memory_log.append(entry)
        print(entry)

    def classify_ticket(self, text: str):
        text_lower = text.lower()
        matched_category = "General Inquiry"
        priority = "Normal"
        
        # Determine category based on keyword occurrence
        for category, keywords in self.category_rules.items():
            for kw in keywords:
                if kw in text_lower:
                    matched_category = category
                    break
            if matched_category != "General Inquiry":
                break

        # Determine urgency priority
        if any(urgent_word in text_lower for urgent_word in ["urgent", "immediately", "critical", "down", "locked out"]):
            priority = "High / Critical"
        elif matched_category == "Billing Inquiry":
            priority = "Medium"

        return matched_category, priority

    def run(self):
        self.log("THOUGHT", "Initializing Autonomous Customer Support Triage Agent...")
        
        # Auto-create sample folder and mock support tickets if missing
        if not self.tickets_folder.exists() or not list(self.tickets_folder.glob("*.txt")):
            self.tickets_folder.mkdir(parents=True, exist_ok=True)
            self.log("ACTION", "Generating mock customer support tickets for simulation...")
            
            (self.tickets_folder / "ticket_101.txt").write_text(
                "Customer: Sarah Connor\nMessage: My app keeps crashing with a fatal error code every time I click export."
            )
            (self.tickets_folder / "ticket_102.txt").write_text(
                "Customer: Marcus Vance\nMessage: I was double charged for my monthly subscription invoice. Need a refund urgently."
            )
            (self.tickets_folder / "ticket_103.txt").write_text(
                "Customer: Elena Rostova\nMessage: Can you guys add a dark mode option to the web dashboard interface?"
            )

        processed_tickets = []
        for file_path in self.tickets_folder.glob("*.txt"):
            self.log("ACTION", f"Ingesting support ticket: {file_path.name}")
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            category, priority = self.classify_ticket(content)
            processed_tickets.append({
                "file": file_path.name,
                "category": category,
                "priority": priority
            })
            self.log("OBSERVATION", f"Ticket '{file_path.name}' classified as [{category}] with priority [{priority}]")

        self.log("FINAL_ANSWER", f"Batch triage complete. Successfully routed {len(processed_tickets)} support tickets.")
        return processed_tickets

if __name__ == "__main__":
    print("🎧 ==================================================")
    print("🎧 Autonomous Customer Support Triage Agent Active")
    print("🎧 ==================================================\n")
    
    target_dir = "support_tickets_queue"
    agent = SupportTriageAgent(target_dir)
    results = agent.run()

    print("\n📋 ==================================================")
    print("📋 SUPPORT TICKET ROUTING LEADERBOARD")
    print("📋 ==================================================")
    for res in results:
        print(f"Ticket: {res['file']} | Category: {res['category']} | Priority: {res['priority']}")
        print("-" * 55)
