#!/usr/bin/env python3
"""
Process CIMA Cayman Islands regulations:
- Categorize into topic groups
- Add metadata tags
- Clean raw text
- Generate summaries
- Save processed .md files with YAML frontmatter into topic subfolders
- Generate index.json for the website
"""

import os
import re
import json
import shutil

# ===== CONFIGURATION =====
INPUT_DIR = "/Users/madhanr/AML Inner Circle/regulation-tracker/markdown_outputs"
OUTPUT_DIR = "/Users/madhanr/AML Inner Circle/regulation-tracker/processed"
PDF_DIR = "/Users/madhanr/AML Inner Circle/regulation-tracker/pdfs"
INDEX_FILE = os.path.join(OUTPUT_DIR, "index.json")

# ===== TOPIC CATEGORIES =====
CATEGORIES = {
    "aml-financial-crime": {
        "name": "AML & Financial Crime",
        "icon": "🔒",
        "description": "Anti-money laundering, proceeds of crime, counter-terrorism financing, and proliferation financing regulations.",
        "keywords": ["anti-money laundering", "proceeds of crime", "proliferation financing", "terrorism"]
    },
    "banking-trust": {
        "name": "Banking & Trust",
        "icon": "🏦",
        "description": "Regulations governing banks, trust companies, licensing, and related fees.",
        "keywords": ["banks and trust compan"]
    },
    "insurance": {
        "name": "Insurance",
        "icon": "📊",
        "description": "Insurance industry regulation including licensing, solvency, reporting, and fees.",
        "keywords": ["insurance"]
    },
    "investment-funds": {
        "name": "Investment Funds",
        "icon": "💰",
        "description": "Mutual funds, private funds, and related licensing, fees, and annual return regulations.",
        "keywords": ["mutual fund", "private fund", "retail mutual"]
    },
    "securities-investment": {
        "name": "Securities & Investment",
        "icon": "📈",
        "description": "Securities investment business regulations including licensing, conduct, and financial requirements.",
        "keywords": ["securities investment"]
    },
    "companies-corporate": {
        "name": "Companies & Corporate",
        "icon": "🏢",
        "description": "Company management, limited liability companies, partnerships, beneficial ownership, and foundations.",
        "keywords": [
            "companies management", "companies (amendment", "companies (winding",
            "limited liabilit", "beneficial ownership", "foundation",
            "companies management"
        ]
    },
    "directors-governance": {
        "name": "Directors & Governance",
        "icon": "👤",
        "description": "Directors registration, licensing, and corporate governance regulations.",
        "keywords": ["directors registration"]
    },
    "virtual-assets": {
        "name": "Virtual Assets",
        "icon": "💱",
        "description": "Virtual asset service provider regulation, licensing, and compliance requirements.",
        "keywords": ["virtual asset"]
    },
    "monetary-authority": {
        "name": "Monetary Authority",
        "icon": "🏛️",
        "description": "CIMA's own enabling legislation and administrative regulations.",
        "keywords": ["monetary authority"]
    },
    "money-services": {
        "name": "Money Services",
        "icon": "💸",
        "description": "Money services business regulation, licensing, and compliance.",
        "keywords": ["money service"]
    },
    "other-regulatory": {
        "name": "Other Regulatory",
        "icon": "📋",
        "description": "Special economic zones, cooperative societies, development bank, dormant accounts, FOI, insolvency, public authorities, and other legislation.",
        "keywords": []  # Catchall
    }
}

# ===== TAG DEFINITIONS =====
def get_doc_type(title):
    t = title.lower()
    if "bill" in t:
        return "Bill"
    if "order" in t:
        return "Order"
    if "rule" in t:
        return "Rules"
    if "regulation" in t:
        return "Regulation"
    return "Act"

def get_category(title):
    t = title.lower()
    for cat_id, cat in CATEGORIES.items():
        if cat_id == "other-regulatory":
            continue
        for kw in cat["keywords"]:
            if kw in t:
                return cat_id
    return "other-regulatory"

def get_topics(title, category):
    t = title.lower()
    topics = []
    
    if category == "aml-financial-crime":
        if "anti-money" in t or "aml" in t:
            topics.extend(["AML", "CDD", "KYC"])
        if "proceeds of crime" in t:
            topics.extend(["Financial Crime", "Reporting", "STR"])
        if "terrorism" in t:
            topics.extend(["CFT", "Sanctions"])
        if "proliferation" in t:
            topics.extend(["PF", "Sanctions"])
        if not topics:
            topics.append("AML")
    elif category == "banking-trust":
        topics.append("Licensing")
        if "fee" in t:
            topics.append("Fees")
    elif category == "insurance":
        topics.append("Insurance")
        if "fee" in t or "application" in t:
            topics.append("Fees")
        if "report" in t:
            topics.append("Reporting")
        if "solvency" in t or "capital" in t:
            topics.append("Solvency")
    elif category == "investment-funds":
        topics.append("Funds")
        if "fee" in t:
            topics.append("Fees")
        if "annual return" in t:
            topics.append("Reporting")
        if "mutual" in t:
            topics.append("Mutual Funds")
        if "private" in t:
            topics.append("Private Funds")
    elif category == "securities-investment":
        topics.append("Securities")
        if "conduct" in t:
            topics.append("Conduct")
        if "fee" in t or "licence" in t or "license" in t:
            topics.append("Licensing")
        if "financial requirement" in t:
            topics.append("Financial Requirements")
    elif category == "companies-corporate":
        topics.append("Corporate")
        if "beneficial ownership" in t:
            topics.extend(["Beneficial Ownership", "Transparency"])
        if "limited liability" in t:
            topics.append("LLC/LLP")
        if "foundation" in t:
            topics.append("Foundations")
        if "winding up" in t:
            topics.append("Insolvency")
    elif category == "directors-governance":
        topics.extend(["Governance", "Directors"])
    elif category == "virtual-assets":
        topics.extend(["Virtual Assets", "VASP"])
    elif category == "monetary-authority":
        topics.append("CIMA")
        if "fine" in t:
            topics.append("Enforcement")
    elif category == "money-services":
        topics.extend(["Money Services", "MSB"])
    else:
        if "special economic" in t:
            topics.append("Special Economic Zones")
        elif "cooperative" in t:
            topics.append("Cooperatives")
        elif "development bank" in t:
            topics.append("Development")
        elif "dormant" in t:
            topics.append("Dormant Accounts")
        elif "freedom of information" in t:
            topics.append("FOI")
        elif "insolvency" in t:
            topics.append("Insolvency")
        elif "public auth" in t or "public management" in t:
            topics.append("Public Finance")
        elif "foreign bankruptcy" in t:
            topics.append("Insolvency")
        else:
            topics.append("General")
    
    return list(dict.fromkeys(topics))  # deduplicate preserving order

def get_regulated_entities(title, category):
    t = title.lower()
    entities = []
    if category == "banking-trust" or "bank" in t:
        entities.append("Banks")
    if "trust" in t:
        entities.append("Trust Companies")
    if "insurance" in t or "insurer" in t:
        entities.append("Insurers")
    if "mutual fund" in t:
        entities.append("Mutual Funds")
    if "private fund" in t:
        entities.append("Private Funds")
    if "securities" in t:
        entities.append("Securities Firms")
    if "virtual asset" in t:
        entities.append("VASPs")
    if "money service" in t:
        entities.append("MSBs")
    if "companies management" in t:
        entities.append("Company Managers")
    if "limited liability" in t:
        entities.append("LLCs/LLPs")
    if category == "aml-financial-crime":
        entities.append("All Regulated Entities")
    if not entities:
        entities.append("General")
    return list(dict.fromkeys(entities))

def get_obligation_type(title, doc_type):
    t = title.lower()
    obligations = []
    if "fee" in t or "application" in t:
        obligations.append("Fees & Applications")
    if "licence" in t or "license" in t or "registration" in t:
        obligations.append("Licensing")
    if "report" in t or "return" in t or "disclosure" in t:
        obligations.append("Reporting")
    if "fine" in t or "enforcement" in t:
        obligations.append("Enforcement")
    if "solvency" in t or "capital" in t or "financial requirement" in t:
        obligations.append("Financial Requirements")
    if "conduct" in t:
        obligations.append("Conduct of Business")
    if doc_type == "Order":
        obligations.append("Commencement")
    if not obligations:
        if doc_type == "Act":
            obligations.append("Primary Legislation")
        elif doc_type == "Regulation":
            obligations.append("Subsidiary Regulation")
        else:
            obligations.append("General")
    return obligations

# ===== TEXT CLEANING =====
def clean_text(raw_text, title):
    lines = raw_text.split("\n")
    cleaned_lines = []
    
    for line in lines:
        stripped = line.strip()
        
        # Skip empty lines (we'll add controlled spacing later)
        if not stripped:
            if cleaned_lines and cleaned_lines[-1] != "":
                cleaned_lines.append("")
            continue
            
        # Skip page number lines like "Page 2 Act 14 of 2023" or "Page 2 SL 8 of 2024"
        if re.match(r'^Page\s+\d+', stripped):
            continue
            
        # Skip standalone "c" that appears as artifacts
        if stripped == "c":
            continue
            
        # Skip lines that are just "CAYMAN ISLANDS" repeated
        if stripped == "CAYMAN ISLANDS":
            continue
            
        # Skip lines that are just the revision marker
        if re.match(r'^Revised as at .+\d{4}$', stripped):
            continue
            
        # Skip standalone section markers
        if re.match(r'^c$', stripped):
            continue
        
        cleaned_lines.append(stripped)
    
    text = "\n".join(cleaned_lines)
    
    # Remove multiple consecutive blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Try to detect and format section headings
    # PART I - PRELIMINARY → ## PART I — PRELIMINARY
    text = re.sub(r'^(PART\s+[IVXLCDM]+[\s\-—–]+.+)$', r'## \1', text, flags=re.MULTILINE)
    
    # Section numbers like "1." or "12." at start of line
    text = re.sub(r'^(\d+)\.\s+(.+)$', r'### \1. \2', text, flags=re.MULTILINE)
    
    # SCHEDULE headings
    text = re.sub(r'^(SCHEDULE\s*.*)$', r'## \1', text, flags=re.MULTILINE)
    
    return text.strip()

# ===== SUMMARY GENERATION =====
def generate_summary(title, doc_type, category, topics):
    """Generate a concise summary based on the title and metadata."""
    cat_name = CATEGORIES[category]["name"]
    topic_str = ", ".join(topics[:3])
    
    # Build summary based on doc type
    if doc_type == "Act":
        return f"Primary legislation governing {topic_str.lower()} in the Cayman Islands. This act establishes the legal framework and key obligations for regulated entities under {cat_name}."
    elif doc_type == "Regulation":
        if "amendment" in title.lower():
            return f"Subsidiary regulation amending existing requirements related to {topic_str.lower()}. Part of the {cat_name} regulatory framework."
        elif "fee" in title.lower():
            return f"Sets out the fees and charges applicable to {topic_str.lower()} under the {cat_name} framework."
        elif "annual return" in title.lower():
            return f"Prescribes annual return filing requirements for regulated entities under the {cat_name} framework."
        else:
            return f"Subsidiary regulation setting out detailed requirements for {topic_str.lower()} under the {cat_name} framework in the Cayman Islands."
    elif doc_type == "Order":
        if "commencement" in title.lower():
            return f"Commencement order bringing into force provisions of related {cat_name} legislation."
        return f"Executive order under the {cat_name} regulatory framework."
    elif doc_type == "Rules":
        return f"Procedural rules governing {topic_str.lower()} under the {cat_name} framework."
    elif doc_type == "Bill":
        return f"Proposed legislation to amend the {cat_name} regulatory framework. Subject to parliamentary approval."
    else:
        return f"Regulatory document related to {topic_str.lower()} in the Cayman Islands."

# ===== MAIN PROCESSING =====
def process_all():
    # Clean output dir
    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    
    # Create topic subdirectories
    for cat_id in CATEGORIES:
        os.makedirs(os.path.join(OUTPUT_DIR, cat_id), exist_ok=True)
    
    md_files = sorted([f for f in os.listdir(INPUT_DIR) if f.endswith(".md")])
    total = len(md_files)
    print(f"Processing {total} regulation files...")
    
    index_data = {
        "metadata": {
            "source": "Cayman Islands Monetary Authority (CIMA)",
            "source_url": "https://www.cima.ky/acts-and-regulations",
            "total_documents": total,
            "categories": {}
        },
        "regulations": []
    }
    
    # Populate category metadata
    for cat_id, cat in CATEGORIES.items():
        index_data["metadata"]["categories"][cat_id] = {
            "name": cat["name"],
            "icon": cat["icon"],
            "description": cat["description"],
            "count": 0
        }
    
    for i, filename in enumerate(md_files, 1):
        title = os.path.splitext(filename)[0]
        filepath = os.path.join(INPUT_DIR, filename)
        
        # Read raw content
        with open(filepath, "r", encoding="utf-8") as f:
            raw_text = f.read()
        
        # Categorize and tag
        doc_type = get_doc_type(title)
        category = get_category(title)
        topics = get_topics(title, category)
        entities = get_regulated_entities(title, category)
        obligations = get_obligation_type(title, doc_type)
        summary = generate_summary(title, doc_type, category, topics)
        
        # Clean the text
        cleaned_text = clean_text(raw_text, title)
        
        # Remove the first heading line if it duplicates the title (from our extraction step)
        if cleaned_text.startswith(f"# {title}"):
            cleaned_text = cleaned_text[len(f"# {title}"):].strip()
        
        # Build PDF link
        pdf_filename = title + ".pdf"
        pdf_url = ""
        if os.path.exists(os.path.join(PDF_DIR, pdf_filename)):
            pdf_url = f"pdfs/{pdf_filename}"
        
        # Build YAML frontmatter
        frontmatter = f"""---
title: "{title}"
category: "{category}"
category_name: "{CATEGORIES[category]['name']}"
icon: "{CATEGORIES[category]['icon']}"
type: "{doc_type}"
topics:
{chr(10).join(f'  - "{t}"' for t in topics)}
regulated_entities:
{chr(10).join(f'  - "{e}"' for e in entities)}
obligation_type:
{chr(10).join(f'  - "{o}"' for o in obligations)}
summary: "{summary}"
source_url: "https://www.cima.ky/acts-and-regulations"
---"""
        
        # Build processed markdown
        processed_md = f"""{frontmatter}

# {title}

> **{doc_type}** | {CATEGORIES[category]['icon']} {CATEGORIES[category]['name']}

**Summary:** {summary}

**Topics:** {' · '.join(topics)}
**Regulated Entities:** {' · '.join(entities)}
**Obligation Type:** {' · '.join(obligations)}

---

{cleaned_text}
"""
        
        # Write to topic subfolder
        out_path = os.path.join(OUTPUT_DIR, category, filename)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(processed_md)
        
        # Update index
        index_data["metadata"]["categories"][category]["count"] += 1
        index_data["regulations"].append({
            "title": title,
            "filename": filename,
            "category": category,
            "category_name": CATEGORIES[category]["name"],
            "icon": CATEGORIES[category]["icon"],
            "type": doc_type,
            "topics": topics,
            "regulated_entities": entities,
            "obligation_type": obligations,
            "summary": summary,
            "pdf_url": pdf_url,
            "path": f"{category}/{filename}"
        })
        
        if i % 20 == 0 or i == total:
            print(f"[{i}/{total}] Processed")
    
    # Write index.json
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index_data, f, indent=2, ensure_ascii=False)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"✅ Processed {total} regulations into {OUTPUT_DIR}")
    print(f"📄 Index saved to {INDEX_FILE}")
    print(f"\nCategory breakdown:")
    for cat_id, cat in index_data["metadata"]["categories"].items():
        if cat["count"] > 0:
            print(f"  {cat['icon']} {cat['name']}: {cat['count']} docs")

if __name__ == "__main__":
    process_all()
