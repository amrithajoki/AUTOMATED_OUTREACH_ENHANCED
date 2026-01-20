import re

def parse_leads(raw_text):
    """
    Parses the agent's structured text output into a list of lead dictionaries.
    More robust version that handles markdown and varying separators.
    """
    leads = []
    current_lead = {}
    
    # Cleaning the text slightly
    lines = raw_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Match "Key: Value" or "**Key:** Value" or "### Key: Value"
        match = re.match(r'^(?:[*#\s]*)([\w\s/]+):\s*(.*)$', line)
        
        if match:
            key = match.group(1).strip()
            value = match.group(2).strip()
            
            # Clean markdown from value (like trailing **)
            value = value.strip('*#` ')
            
            # If we see "Lead Name" or "Name", it usually signals a new lead
            if "name" in key.lower() and current_lead:
                # Save previous lead if it has enough data
                if len(current_lead) > 2:
                    leads.append(current_lead)
                current_lead = {}
            
            # Normalize key and save
            norm_k = key.lower().replace(" ", "").replace("_", "")
            
            # Simplified normalization map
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
            
            if mapped_key:
                # Special handling for URLs to extract just the link
                if mapped_key in ["URL", "Evidence Link"]:
                    url_match = re.search(r'(https?://[^\s)\]]+)', value)
                    if url_match:
                        value = url_match.group(1)
                
                current_lead[mapped_key] = value
            else:
                current_lead[key] = value
        else:
            # If it's a continuation line (and not a separator)
            if current_lead and (not line.startswith('-') or len(line) < 5) and (not line.startswith('=') or len(line) < 5):
                # Append to the last added key
                last_key = list(current_lead.keys())[-1] if current_lead else None
                if last_key:
                    clean_line = line.strip('*#` ')
                    current_lead[last_key] = (current_lead[last_key] + " " + clean_line).strip()

    # Add the last lead
    if current_lead and len(current_lead) > 2:
        leads.append(current_lead)
        
    return leads

# Test Cases
test_input_1 = """
-------------------------------------
**Lead Name:** Kubernetes Security Repo
**Lead Type:** Repository
**URL:** https://github.com/example/k8s-security
**Confidence Level:** GREEN
**Evidence Link:** [Issue #123](https://github.com/example/k8s-security/issues/123)
**Tech Stack Details:** Go, Kubernetes
**Problem Description:** Vulnerability in ingress controller
**Problem Type:** Exact Match
**Relation Justification:** N/A
-------------------------------------
"""

test_input_2 = """
Lead Name: AWS GuardDuty Insights
Lead Type: Website
URL: https://aws.amazon.com/guardduty/
Confidence Level: YELLOW
Evidence Link: https://aws.amazon.com/blogs/security/new-guardduty-features/
Tech Stack Details: AWS
Problem Description: 
Need for better threat detection
Problem Type: Related
Relation Justification: Discusses automated outreach for security events.
"""

print("Test Case 1:")
leads1 = parse_leads(test_input_1)
for i, lead in enumerate(leads1):
    print(f"Lead {i+1}: {lead}")

print("\nTest Case 2:")
leads2 = parse_leads(test_input_2)
for i, lead in enumerate(leads2):
    print(f"Lead {i+1}: {lead}")
