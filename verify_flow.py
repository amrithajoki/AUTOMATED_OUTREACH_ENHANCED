import os
from dotenv import load_dotenv
from crewai import Crew
from agents import AutomatedOutreachAgents
from tasks import AutomatedOutreachTasks

# Load environment variables
load_dotenv()

# Sanity check
assert os.getenv("GOOGLE_API_KEY"), "GOOGLE_API_KEY missing"
os.environ.pop("OPENAI_API_KEY", None)

print("Starting Verification Flow...")

agents = AutomatedOutreachAgents()
tasks = AutomatedOutreachTasks()

target_topic = "Rust Async Runtime Memory Leaks"
search_depth = 5

# --- Phase 1: Technical Scout ---
print("\n--- Phase 1: Technical Scout ---")
scout_agent = agents.technical_scout()
discovery_task = tasks.lead_discovery_task(scout_agent, target_topic, search_depth)

crew_scout = Crew(
    agents=[scout_agent],
    tasks=[discovery_task],
    verbose=True,
    memory=False
)

discovery_result = crew_scout.kickoff()
print("\n[Discovery Result]\n", discovery_result)

# --- Phase 2: POC Architect ---
print("\n--- Phase 2: POC Architect ---")
architect_agent = agents.poc_architect()
blueprint_task = tasks.poc_blueprint_task(architect_agent, str(discovery_result))

crew_architect = Crew(
    agents=[architect_agent],
    tasks=[blueprint_task],
    verbose=True,
    memory=False
)

final_blueprint = crew_architect.kickoff()
print("\n[Final Blueprint]\n", final_blueprint)

print("\n--- Verification Complete ---")
