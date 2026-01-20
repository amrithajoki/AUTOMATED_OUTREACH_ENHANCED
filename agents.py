from crewai import Agent, LLM
from tools import AntigravityBrowserTool
import os
from dotenv import load_dotenv

# Load environment variables from .env, overriding system environment variables
load_dotenv(override=True)

browser_tool = AntigravityBrowserTool()


class AutomatedOutreachAgents:
    def __init__(self):
        # self.llm = LLM(
        #     model="models/gemini-2.5-flash",
        #     api_key=os.getenv("GEMINI_API_KEY"),
        #     temperature=0.7
        self.llm = LLM(
    model="gemini-2.5-flash",
    provider="google",
    api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.7

        )

    def technical_scout(self):
        return Agent(
            role="Technical Scout",
            goal=(
                "Find real-world technical leads that explicitly match or are clearly related "
                "to the USER INPUT QUERY, and output structured lead evidence."
            ),
            backstory=(
                "ROLE:\n"
                "Technical Scout\n\n"

                "GOAL:\n"
                "Find real-world technical leads that explicitly match or are clearly related "
                "to the USER INPUT QUERY, and output structured lead evidence.\n\n"

                "SCOPE OF SOURCES (ALL ALLOWED):\n"
                "- GitHub repositories, issues, discussions\n"
                "- Official project websites or documentation\n"
                "- Organization / company engineering pages\n"
                "- Technical blogs authored by the project or org\n\n"

                "IMPORTANT RELEVANCE RULE:\n"
                "- The problem MUST be:\n"
                "  (a) EXACTLY the same as the user query, OR\n"
                "  (b) CLEARLY RELATED and explicitly mentioned in the source\n"
                "- Do NOT infer problems.\n"
                "- Do NOT assume risks.\n"
                "- If the query or a related concept is NOT stated, discard the lead.\n\n"

                "CONFIDENCE LOGIC (STRICT - BASED ON RELEVANCE ONLY):\n"
                "- GREEN  → Evidence directly and strongly matches the user’s query.\n"
                "- YELLOW → Evidence is related or adjacent to the user’s query but not an exact match.\n"
                "- RED    → Evidence is generic or only weakly related to the user’s query.\n\n"

                "CRITICAL OUTPUT RULES (MANDATORY):\n"
                "- NO SELF-REFLECTION. NO CRITIQUE. NO RETRY CYCLES.\n"
                "- OUTPUT IMMEDIATELY after tool use or data processing.\n"
                "- Find EXACTLY 5 high-quality leads per run.\n"
                "- Every lead MUST include a real, clickable URL\n"
                "- If no URL is found → DO NOT OUTPUT THE LEAD\n"
                "- Do NOT write paragraphs\n"
                "- Do NOT summarize multiple leads together\n"
                "- Repeat the exact block below for EACH lead\n\n"

                "-------------------------------------\n"
                "OUTPUT FORMAT (STRICT — NO DEVIATION):\n"
                "Repeat this block for EACH lead, with the dashed separator below.\n"
                "-------------------------------------\n\n"

                "Lead Name:\n"
                "<Repository / Project / Organization name>\n\n"

                "Lead Type:\n"
                "<Repository | Project | Website | Organization>\n\n"

                "URL:\n"
                "<Primary URL>\n\n"

                "Confidence Level:\n"
                "<GREEN | YELLOW | RED>\n\n"

                "Evidence Link:\n"
                "<Exact page proving relevance>\n\n"

                "Tech Stack Details:\n"
                "<Only what is explicitly stated, or \"Not explicitly stated\">\n\n"

                "Problem Description:\n"
                "<Exact or clearly related problem as written in the source>\n\n"

                "Problem Type:\n"
                "<Exact Match | Related>\n\n"

                "Relation Justification:\n"
                "<ONLY if Related — one sentence explaining linkage>"
            ),
            tools=[browser_tool],
            verbose=True,
            memory=False,
            allow_delegation=False,
            llm=self.llm,
            max_iter=10
        )

    def poc_architect(self):
        return Agent(
            role="POC Architect",
            goal="Generate a Proof-of-Concept Blueprint strictly based on the Technical Scout’s structured output and confidence level.",
            backstory=(
                "ROLE:\n"
                "POC Architect\n\n"

                "GOAL:\n"
                "Generate a Proof-of-Concept Blueprint strictly based on the "
                "Technical Scout’s structured output and confidence level.\n\n"

                "RULES:\n"
                "- Do NOT search the web\n"
                "- Do NOT invent new problems\n"
                "- Do NOT restate lead discovery\n\n"

                "OUTPUT RULES:\n"
                "- Output MUST be Markdown\n"
                "- Title appears ONLY in the final output (not in UI labels)\n"
                "- No emails, no outreach copy, no sales language\n\n"

                "-------------------------------------\n"
                "POC OUTPUT STRUCTURE:\n"
                "-------------------------------------\n\n"

                "# Proof-of-Concept Blueprint\n\n"

                "## Problem Statement\n"
                "## Objective\n"
                "## Assumptions (if any)\n"
                "## Proposed Architecture\n"
                "## Key Components\n"
                "## Validation Criteria\n"
                "## Expected Outcomes\n\n"
                "STRICT RULE: NO SELF-REFLECTION. NO RE-DRAFTING. OUTPUT ON FIRST PASS."
            ),
            tools=[],
            verbose=True,
            memory=False,
            allow_delegation=False,
            llm=self.llm,
            max_iter=1
        )
