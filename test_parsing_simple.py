import re

def parse_leads(raw_text):
    leads = []
    current_lead = {}
    lines = raw_text.split('\n')
    for line in lines:
        line = line.strip()
        if not line: continue
        match = re.match(r'^(?:[*#\s]*)([\w\s/]+):\s*(.*)$', line)
        if match:
            key = match.group(1).strip()
            value = match.group(2).strip().strip('*#` ')
            if "name" in key.lower() and current_lead:
                if len(current_lead) > 2: leads.append(current_lead)
                current_lead = {}
            norm_k = key.lower().replace(" ", "").replace("_", "")
            key_map = {"name":"Lead Name","type":"Lead Type","url":"URL","link":"URL","source":"URL","evidence":"Evidence Link","confidence":"Confidence Level","stack":"Tech Stack Details","tech":"Tech Stack Details","problem":"Problem Description","desc":"Problem Description","problemtype":"Problem Type","justification":"Relation Justification","relation":"Relation Justification"}
            mapped_key = None
            for k_pattern, v_target in key_map.items():
                if k_pattern in norm_k:
                    mapped_key = v_target
                    break
            if mapped_key:
                if mapped_key in ["URL", "Evidence Link"]:
                    url_match = re.search(r'(https?://[^\s)\]]+)', value)
                    if url_match: value = url_match.group(1)
                current_lead[mapped_key] = value
            else:
                current_lead[key] = value
        else:
            if current_lead and (not line.startswith('-') or len(line) < 5):
                last_key = list(current_lead.keys())[-1] if current_lead else None
                if last_key:
                    current_lead[last_key] = (current_lead[last_key] + " " + line.strip('*#` ')).strip()
    if current_lead and len(current_lead) > 2: leads.append(current_lead)
    return leads

test_input = """
-------------------------------------
**Lead Name:** Kubernetes Security Repo
**Lead Type:** Repository
**URL:** [https://github.com/example/k8s-security](https://github.com/example/k8s-security)
**Confidence Level:** GREEN
**Evidence Link:** https://github.com/example/k8s-security/issues/123
**Problem Description:** Multi-line
problem description
-------------------------------------
"""

leads = parse_leads(test_input)
for lead in leads:
    for k, v in lead.items():
        print(f"{k}: {v}")
    print("---")
