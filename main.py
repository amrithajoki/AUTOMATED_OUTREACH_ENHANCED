import streamlit as st
from crewai import Crew, Process
from agents import AutomatedOutreachAgents
from tasks import AutomatedOutreachTasks
import time
from dotenv import load_dotenv

# Load environment variables from .env, overriding system environment variables
load_dotenv(override=True)

# --- UI Configuration (Cyberpunk Theme) ---
st.set_page_config(layout="wide", page_title="Automated Outreach")

st.markdown("""
<style>
    /* Main Background */
    .stApp { background-color: #0E1117; color: #E0E0E0; font-family: 'Courier New', monospace; }
    
    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #161B22; border-right: 1px solid #30363D; }
    [data-testid="stSidebar"] * { color: #8B949E !important; }
    
    /* Headers & Text */
    h1, h2, h3 { color: #00F2FF !important; text-shadow: 0 0 5px #00F2FF; }  /* Neon Cyan */
    
    /* Inputs */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background-color: #0D1117 !important; 
        color: #00F2FF !important;
        border: 1px solid #30363D !important;
    }
    
    /* Buttons */
    .stButton>button { 
        background-color: #00F2FF; 
        color: #000000; 
        font-weight: bold;
        border: none; 
        border-radius: 4px; 
        box-shadow: 0 0 10px #00F2FF40;
    }
    .stButton>button:hover { background-color: #33F4FF; box-shadow: 0 0 20px #00F2FF60; }
    
    /* Cards & Containers */
    .glass-card { 
        background-color: rgba(22, 27, 34, 0.7); 
        padding: 20px; 
        border: 1px solid #30363D; 
        border-radius: 8px; 
        backdrop-filter: blur(5px);
        margin-bottom: 20px;
    }
    
    /* Confidence Meter Colors */
    .status-green { color: #00FF00 !important; font-weight: bold; }
    .status-yellow { color: #FFFF00 !important; font-weight: bold; }
    .status-red { color: #FF0000 !important; font-weight: bold; }

    /* Lead Evidence Structure */
    .lead-card { 
        background-color: rgba(22, 27, 34, 0.4); 
        border: 1px solid #30363D; 
        border-radius: 12px; 
        margin-bottom: 30px; 
        overflow: hidden;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
    }
    .lead-header {
        background: linear-gradient(90deg, #1A1F26 0%, #0D1117 100%);
        border-bottom: 1px solid #30363D;
        padding: 12px 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .lead-header-title {
        color: #00F2FF !important;
        font-weight: bold;
        font-size: 1.1em;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .lead-body { padding: 20px; }
    .lead-section { margin-bottom: 15px; }
    .lead-section-title {
        color: #8B949E;
        font-size: 0.75em;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 10px;
        border-bottom: 1px solid #21262D;
        padding-bottom: 5px;
    }
    .lead-row { display: flex; margin-bottom: 8px; align-items: flex-start; }
    .lead-label { color: #8B949E; font-size: 0.85em; min-width: 140px; padding-top: 2px; }
    .lead-value { color: #E0E0E0; font-family: 'Courier New', monospace; flex: 1; font-size: 0.95em; }
    .lead-value a { color: #00F2FF !important; text-decoration: none; border-bottom: 1px dashed #00F2FF; }
    .lead-value i { color: #8B949E; font-style: normal; }
</style>
""", unsafe_allow_html=True)

import re
import html

def parse_leads(raw_text):
    """
    Parses the agent's structured text output into a list of lead dictionaries.
    More robust version that handles markdown and varying separators.
    """
    leads = []
    current_lead = {}
    
    # Cleaning the text slightly and removing code block wrappers if any
    raw_text = re.sub(r'```[a-z]*\n?', '', raw_text)
    raw_text = raw_text.replace('```', '')
    
    lines = raw_text.split('\n')
    
    # Define known field keywords to detect field transitions even without newlines
    keywords = ["name", "type", "url", "link", "source", "evidence", "confidence", "stack", "tech", "problem", "desc", "justification", "relation"]

    for line in lines:
        line = line.strip()
        if not line or line.startswith('-') or line.startswith('='):
            continue
            
        # Match "Key: Value" or "**Key:** Value" or "### Key: Value"
        # We look for a colon that isn't preceded by http (to avoid splitting URLs)
        match = re.match(r'^(?:[*#\s]*)([\w\s/]+):\s*(.*)$', line)
        
        if match:
            key = match.group(1).strip()
            value = match.group(2).strip()
            
            # Clean markdown from value
            value = value.strip('*#` ')
            
            # If we see "Lead Name" or "Name", it signals a new lead
            if "name" in key.lower() and current_lead:
                if len(current_lead) >= 2:
                    leads.append(current_lead)
                current_lead = {}
            
            # Normalize key
            norm_k = key.lower().replace(" ", "").replace("_", "")
            
            key_map = {
                "name": "Lead Name",
                "type": "Lead Type",
                "url": "URL",
                "link": "URL",
                "source": "URL",
                "evidence": "Evidence Link",
                "confidence": "Confidence Level",
                "stack": "Tech Stack Details",
                "tech": "Tech Stack Details",
                "problem": "Problem Description",
                "desc": "Problem Description",
                "problemtype": "Problem Type",
                "justification": "Relation Justification",
                "relation": "Relation Justification"
            }
            
            mapped_key = None
            for k_pattern, v_target in key_map.items():
                if k_pattern in norm_k:
                    mapped_key = v_target
                    break
            
            target_key = mapped_key if mapped_key else key
            
            # Special handling for URLs
            if target_key in ["URL", "Evidence Link"]:
                url_match = re.search(r'(https?://[^\s)\]]+)', value)
                if url_match:
                    value = url_match.group(1)
            
            current_lead[target_key] = value
        else:
            # Continuation line
            if current_lead:
                last_key = list(current_lead.keys())[-1]
                
                # If this line looks like it MIGHT be a new key (but missing colon/regex match)
                # and it's not a continuation, skip or handle separately. 
                # For now, just append as clean line.
                clean_line = line.strip('*#` ')
                current_lead[last_key] = (current_lead[last_key] + " " + clean_line).strip()

    if current_lead and len(current_lead) >= 2:
        leads.append(current_lead)
        
    return leads

# --- Sidebar: Mission Control ---
st.sidebar.title("QUERY STATION")
st.sidebar.markdown("---")

target_topic = st.sidebar.text_input("TARGET TECH TOPIC", "Type here")
search_depth = st.sidebar.slider("SEARCH DEPTH (Signal Strength)", 1, 3, 2)

st.sidebar.markdown("---")
start_btn = st.sidebar.button("INITIATE SEQUENCE")

# --- Main Layout ---
st.title("AUTOMATED OUTREACH")
# st.markdown("### POC Blueprint Engine")
st.markdown("---")

if start_btn:
    try:
        # --- Phase 1: Technical Scout ---
        with st.spinner("🛰️ SCOUT AGENT: Scanning for Technical Signals..."):
            agents = AutomatedOutreachAgents()
            tasks = AutomatedOutreachTasks()

            scout_agent = agents.technical_scout()
            discovery_task = tasks.lead_discovery_task(scout_agent, target_topic, search_depth)

            crew_scout = Crew(
                agents=[scout_agent],
                tasks=[discovery_task],
                verbose=True,
                memory=False,
                process=Process.sequential
            )
            
            discovery_result = crew_scout.kickoff()
            
            # --- Anti-Rate Limit Buffer ---
            st.info("🕒 Cooling down LLM signals (5s pause)...")
            time.sleep(5)

        # --- Phase 2: POC Architect ---
        with st.spinner("🧩 ARCHITECT AGENT: Draft Proof-of-Concept Blueprint..."):
            architect_agent = agents.poc_architect()
            blueprint_task = tasks.poc_blueprint_task(architect_agent, str(discovery_result))

            crew_architect = Crew(
                agents=[architect_agent],
                tasks=[blueprint_task],
                verbose=True,
                memory=False,
                process=Process.sequential
            )
            
            final_blueprint = crew_architect.kickoff()

        st.success("✅ MISSION COMPLETE")
        
        # --- Review Deck (2-Column Layout) ---
        col1, col2 = st.columns([1, 1.5])

        with col1:
            st.subheader("📡 LEAD PROFILES")
            
            leads = parse_leads(str(discovery_result))
            
            if not leads:
                 # Clean discovery result from common wrapping tags
                 clean_res = str(discovery_result).replace("```", "").replace("`", "")
                 st.markdown(f'<div class="glass-card" style="color: #8B949E; white-space: pre-wrap;">{clean_res}</div>', unsafe_allow_html=True)
            else:
                for lead in leads:
                    # Determine Confidence Level Color
                    conf = lead.get("Confidence Level", "RED").upper()
                    conf_dot = "🟢" if "GREEN" in conf else "🟡" if "YELLOW" in conf else "🔴"
                    
                    name = lead.get("Lead Name", "UNKNOWN SIGNAL")
                    
                    # Escape all strings to avoid breaking HTML
                    e_name = html.escape(str(name))
                    e_type = html.escape(str(lead.get("Lead Type", "N/A")))
                    e_url = lead.get("URL", "")
                    e_evidence = lead.get("Evidence Link", "")
                    e_stack = html.escape(str(lead.get("Tech Stack Details", "Not explicitly stated")))
                    e_problem = html.escape(str(lead.get("Problem Description", "N/A")))
                    e_justification = html.escape(str(lead.get("Relation Justification", "")))
                    
                    # Determine link outputs
                    url_link = f'<a href="{e_url}" target="_blank">View Source</a>' if e_url and e_url.startswith("http") else f'<i>{html.escape(str(e_url)) if e_url else "N/A"}</i>'
                    ev_link = f'<a href="{e_evidence}" target="_blank">View Evidence</a>' if e_evidence and e_evidence.startswith("http") else f'<i>{html.escape(str(e_evidence)) if e_evidence else "N/A"}</i>'

                    # CRITICAL: Template must have ZERO leading indentation for Streamlit 
                    # to reliably render it as HTML instead of a markdown code block.
                    card_html = f'''
<div class="lead-card">
<div class="lead-header">
<span class="lead-header-title">🛰️ {e_name}</span>
<span>{conf_dot} {conf}</span>
</div>
<div class="lead-body">
<div class="lead-section">
<div class="lead-section-title">IDENTITY & SOURCE</div>
<div class="lead-row">
<div class="lead-label">TYPE:</div>
<div class="lead-value">{e_type}</div>
</div>
<div class="lead-row">
<div class="lead-label">SOURCE URL:</div>
<div class="lead-value">{url_link}</div>
</div>
<div class="lead-row">
<div class="lead-label">EVIDENCE:</div>
<div class="lead-value">{ev_link}</div>
</div>
</div>
<div class="lead-section">
<div class="lead-section-title">TECHNICAL INTELLIGENCE</div>
<div class="lead-row">
<div class="lead-label">TECH STACK:</div>
<div class="lead-value">{e_stack}</div>
</div>
<div class="lead-row">
<div class="lead-label">PROBLEM:</div>
<div class="lead-value" style="color: #00F2FF;">{e_problem}</div>
</div>
<div class="lead-row">
<div class="lead-label">JUSTIFICATION:</div>
<div class="lead-value"><i>{e_justification if e_justification else "Direct match or inferred relation."}</i></div>
</div>
</div>
</div>
</div>
'''
                    st.markdown(card_html, unsafe_allow_html=True)
            
            # Simulated Confidence Meter logic for display
            clean_result = str(discovery_result).lower()
            if "green" in clean_result:
                st.markdown("### CONFIDENCE: <span class='status-green'>🟢 GREEN</span> (Direct Match)", unsafe_allow_html=True)
            elif "yellow" in clean_result:
                st.markdown("### CONFIDENCE: <span class='status-yellow'>🟡 YELLOW</span> (Related / Adjacent)", unsafe_allow_html=True)
            else:
                st.markdown("### CONFIDENCE: <span class='status-red'>🔴 RED</span> (Weak Connection)", unsafe_allow_html=True)

        with col2:
            st.subheader("🛠️ POC Blueprint Engine")
            st.text_area("Copy Markdown", value=str(final_blueprint), height=600)

    except Exception as e:
        error_msg = str(e)
        if "rate_limit" in error_msg.lower() or "429" in error_msg:
            st.error("🚨 RATE LIMIT EXCEEDED")
            st.warning("LLM provider is temporarily unavailable. Please wait or reduce search depth.")

        else:
            st.error(f"❌ SYSTEM FAILURE: {e}")
            st.warning("Check API Rate Limits or Network Connection.")
        st.stop()
