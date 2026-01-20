from crewai import Task

class AutomatedOutreachTasks:
    def lead_discovery_task(self, agent, target_topic, search_depth):
        return Task(
            description=(
                f"USER INPUT QUERY: '{target_topic}'\n"
                f"Search Depth: {search_depth}\n\n"
                "1. Find real-world technical leads that explicitly match or are clearly related to the USER INPUT QUERY.\n"
                "2. SCOPE: GitHub, LinkedIn, Blogs, Official Docs.\n"
                "3. STRICTLY follow the Relevance Rule: Problem must be EXACTLY same or CLEARLY RELATED.\n"
                "4. Output structured lead evidence with CONFIDENCE SCORING (GREEN/YELLOW/RED)."
            ),
            expected_output=(
                "STRICT STRUCTURED FORMAT (See Agent Goal for full template):\n"
                "Lead Name: ...\n"
                "Lead Type: ...\n"
                "URL: ...\n"
                "Confidence Level: ...\n"
                "Evidence Link: ...\n"
                "Tech Stack Details: ...\n"
                "Problem Description: ...\n"
                "Problem Type: ...\n"
                "Relation Justification: ..."
            ),
            agent=agent
        )

    def poc_blueprint_task(self, agent, lead_evidence):
        return Task(
            description=(
                f"Analyze this Lead Evidence and CONFIDENCE SCORE:\n{lead_evidence}\n\n"
                "Generate a Proof-of-Concept Blueprint strictly based on the evidence.\n"
                "FOLLOW POC LOGIC:\n"
                "- GREEN: Tightly scoped POC for exact problem.\n"
                "- YELLOW: Hypothesis-driven POC with assumptions.\n"
                "- RED: Exploratory POC for validation."
            ),
            expected_output=(
                "Markdown formatted POC Blueprint:\n"
                "# Proof-of-Concept Blueprint\n"
                "## Problem Statement\n"
                "## Objective\n"
                "## Assumptions (if any)\n"
                "## Proposed Architecture\n"
                "## Key Components\n"
                "## Validation Criteria\n"
                "## Expected Outcomes"
            ),
            agent=agent
        )
