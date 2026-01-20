# Implementation Plan - Automated Outreach: POC Blueprint Engine

## Goal Description
Build a specialized, technical outreach tool that identifies real-world technical leads and generates actionable Proof-of-Concept (POC) blueprints. The system features a high-fidelity "Cyberpunk-Dark" UI and leverages a streamlined 2-agent orchestration to minimize latency and maximize technical depth.

## Current Architecture
The system utilizes **CrewAI** to orchestrate two specialized agents:
1.  **Technical Scout**: Scans GitHub, LinkedIn, and technical blogs to find leads matching a specific tech topic. It outputs structured evidence with confidence levels (GREEN/YELLOW/RED).
2.  **POC Architect**: Analyzes the scout's evidence and generates a structured Markdown POC blueprint tailored to the problem identified.

## UI Design System (Cyberpunk-Dark)
- **Framework**: Streamlit.
- **Visuals**: Neon Cyan accents (`#00F2FF`), Glow effects, Glassmorphism cards.
- **Layout**: 
    - **Mission Control (Sidebar)**: Input for "Target Tech Topic" and "Search Depth".
    - **Review Deck (Main)**: 
        - **Lead Profiles**: Visual cards with "Identity & Source" and "Technical Intelligence".
        - **POC Blueprint Engine**: Real-time display of the generated blueprint.

## Proposed Changes

### [DONE] Core Orchestration
- [x] Implement `AutomatedOutreachAgents` with `technical_scout` and `poc_architect`.
- [x] Implement `AutomatedOutreachTasks` with strict output formatting.
- [x] Integrate `AntigravityBrowserTool` for web research.

### [DONE] User Interface
- [x] Cyberpunk CSS implementation in `main.py`.
- [x] Custom lead card rendering with confidence indicators.
- [x] 2-column layout for side-by-side analysis.

### [PLANNED] Enhancements
- [ ] **Email Ghostwriter**: Add a third agent to generate personalized outreach emails based on the POC blueprint.
- [ ] **Multi-Source Scraping**: Improve the `Technical Scout` to better handle LinkedIn profiles (currently restricted by browser tool limitations).
- [ ] **Export Feature**: Add buttons to export the POC Blueprint as a PDF or Markdown file.

## Verification Plan

### Automated Tests
- `verify_openai.py`: Check API connectivity and basic LLM response.
- `test_tool.py`: Verify the `AntigravityBrowserTool` can fetch and process web content.

### Manual Verification
1.  **Run Application**: `streamlit run main.py`
2.  **Test Query**: Enter "Rust Async Runtime Memory Leaks" in the sidebar.
3.  **Validate Output**:
    - Ensure **Lead Profiles** appear with valid URLs and evidence.
    - Ensure **POC Blueprint** is generated in Markdown and matches the technical context.
    - Confirm the **Confidence Meter** updates based on results.

