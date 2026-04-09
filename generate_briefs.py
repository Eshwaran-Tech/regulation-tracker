#!/usr/bin/env python3
"""
Step 4: Generate concise briefs for each CIMA regulation.
Reads the full markdown text, extracts key structural elements,
and writes a clean, readable brief to a new folder.
"""

import os
import re
import json

INPUT_DIR = "/Users/madhanr/AML Inner Circle/regulation-tracker/markdown_outputs"
PROCESSED_DIR = "/Users/madhanr/AML Inner Circle/regulation-tracker/processed"
OUTPUT_DIR = "/Users/madhanr/AML Inner Circle/regulation-tracker/briefs"
INDEX_FILE = os.path.join(PROCESSED_DIR, "index.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# Load index for metadata
with open(INDEX_FILE, "r") as f:
    index = json.load(f)

meta_map = {}
for r in index["regulations"]:
    meta_map[r["title"]] = r

def extract_publishing_details(text):
    """Extract the publishing/enactment details block."""
    lines = text.split("\n")
    details = []
    in_details = False
    for line in lines:
        stripped = line.strip()
        if "PUBLISHING DETAILS" in stripped or "publishing details" in stripped.lower():
            in_details = True
            continue
        if in_details:
            if stripped and not stripped.startswith("Page ") and stripped != "c":
                # Stop if we hit the Arrangement section
                if "Arrangement of" in stripped or "ARRANGEMENT OF" in stripped:
                    break
                details.append(stripped)
            if len(details) > 12:
                break
    return "\n".join(details).strip() if details else ""

def extract_arrangement(text):
    """Extract the Arrangement of Sections/Regulations (table of contents)."""
    lines = text.split("\n")
    toc = []
    in_arrangement = False
    arrangement_keyword = None
    
    for line in lines:
        stripped = line.strip()
        
        # Detect start
        if not in_arrangement:
            if re.match(r'^Arrangement of (Sections|Regulations|Clauses)', stripped, re.IGNORECASE):
                in_arrangement = True
                arrangement_keyword = stripped
                continue
            continue
        
        # Skip blank lines and page artifacts
        if not stripped or stripped == "c" or stripped.startswith("Page "):
            continue
        
        # Skip repeated header lines
        if "Arrangement of" in stripped:
            continue
        if "CAYMAN ISLANDS" in stripped:
            continue
        
        # Stop if we hit the actual content (Section 1, regulation 1, etc.)
        if re.match(r'^(1\.|1 )\s*(Short title|Citation|This)', stripped):
            break
        
        # Stop if we've been going too long (content started)
        if len(toc) > 80:
            break
        
        # Clean up the dots/leaders
        cleaned = re.sub(r'\.{3,}.*$', '', stripped).strip()
        cleaned = re.sub(r'\s+\d+$', '', cleaned).strip()
        
        if cleaned and len(cleaned) > 2:
            toc.append(cleaned)
    
    return toc

def extract_parts(text):
    """Extract PART headings from the document body."""
    parts = []
    seen = set()
    
    for match in re.finditer(r'^(?:PART|Part)\s+(\d+[A-Z]?|[IVXLCDM]+[A-Z]?)\s*[-–—]?\s*(.+)$', text, re.MULTILINE):
        part_num = match.group(1).strip()
        part_title = match.group(2).strip()
        key = f"{part_num}:{part_title}"
        if key not in seen:
            seen.add(key)
            parts.append(f"Part {part_num} — {part_title}")
    
    return parts

def extract_key_sections(text):
    """Extract notable section titles from the body."""
    sections = []
    seen = set()
    
    # Look for numbered section headings
    for match in re.finditer(r'^(\d+[A-Z]?)\.\s+(.{5,80})$', text, re.MULTILINE):
        sec_title = match.group(2).strip()
        # Skip generic/repetitive items
        if sec_title.lower() in seen:
            continue
        if any(skip in sec_title.lower() for skip in [
            "short title", "citation", "commencement", "interpretation",
            "repeal", "transitional", "amendment of"
        ]):
            continue
        seen.add(sec_title.lower())
        sections.append(sec_title)
        if len(sections) >= 15:
            break
    
    return sections

def detect_key_themes(text, title):
    """Detect key regulatory themes from the content."""
    t = text.lower()
    themes = []
    
    theme_map = {
        "Customer Due Diligence (CDD)": ["customer due diligence", "cdd", "know your customer"],
        "Suspicious Transaction Reporting": ["suspicious transaction", "suspicious activity", "str report"],
        "Risk Assessment": ["risk assessment", "risk-based approach", "risk management"],
        "Record Keeping": ["record-keeping", "record keeping", "maintain records"],
        "Licensing Requirements": ["licence application", "license application", "grant of licence"],
        "Fit & Proper": ["fit and proper", "fitness and propriety"],
        "Beneficial Ownership": ["beneficial owner", "beneficial ownership"],
        "Sanctions Compliance": ["sanction", "designated person", "freezing order"],
        "Penalties & Offences": ["offence", "penalty", "fine", "imprisonment"],
        "Financial Reporting": ["annual return", "financial statement", "reporting requirement"],
        "Capital & Solvency": ["capital requirement", "solvency", "minimum capital"],
        "Corporate Governance": ["governance", "board of directors", "senior officer"],
        "Compliance Officer": ["compliance officer", "money laundering reporting officer", "mlro"],
        "Data Protection": ["personal data", "data protection", "confidential"],
        "Enforcement Actions": ["administrative fine", "enforcement", "regulatory action"],
        "Wire Transfer Rules": ["wire transfer", "fund transfer"],
        "Politically Exposed Persons": ["politically exposed", "pep"],
        "Correspondent Banking": ["correspondent bank", "shell bank"],
    }
    
    for theme, keywords in theme_map.items():
        for kw in keywords:
            if kw in t:
                themes.append(theme)
                break
    
    return themes[:8]  # Cap at 8 themes

def get_doc_scope(title, text):
    """Try to determine what this document actually does."""
    t = title.lower()
    
    if "commencement" in t and "order" in t:
        # Find which act it commences
        match = re.search(r'(?:brings? into force|commence|appoint)', text[:2000], re.IGNORECASE)
        return "This order brings into force (commences) the provisions of the related act or specified sections thereof."
    
    if "amendment" in t:
        if "regulation" in t:
            return "This regulation amends an existing set of regulations by inserting, deleting, or substituting specific provisions."
        return "This act amends an existing piece of primary legislation by modifying, inserting, or repealing specific sections."
    
    if "fee" in t:
        return "This regulation prescribes the fees, charges, and application costs payable by regulated entities."
    
    if "annual return" in t:
        return "This regulation sets out the requirements and procedures for filing annual returns with CIMA."
    
    if "validation" in t:
        return "This act validates and confirms certain actions, appointments, or decisions made under previous legislation."
    
    if "revision" in t:
        return "This is a consolidated revision incorporating all amendments made to the original legislation up to the revision date."
    
    if "bill" in t:
        return "This is a proposed piece of legislation that has been introduced but may not yet be enacted into law."
    
    if "saving" in t or "transitional" in t:
        return "This regulation provides savings and transitional provisions to ensure continuity when new legislation replaces old."
    
    return ""

def generate_brief(title, raw_text):
    """Generate a structured brief for a regulation."""
    meta = meta_map.get(title, {})
    
    category_name = meta.get("category_name", "")
    icon = meta.get("icon", "📄")
    doc_type = meta.get("type", "Document")
    topics = meta.get("topics", [])
    entities = meta.get("regulated_entities", [])
    obligations = meta.get("obligation_type", [])
    summary = meta.get("summary", "")
    pdf_url = meta.get("pdf_url", "")
    
    # Extract content
    publishing = extract_publishing_details(raw_text)
    arrangement = extract_arrangement(raw_text)
    parts = extract_parts(raw_text)
    key_sections = extract_key_sections(raw_text)
    themes = detect_key_themes(raw_text, title)
    scope = get_doc_scope(title, raw_text)
    
    # Build the brief
    brief = f"""---
title: "{title}"
type: "{doc_type}"
category: "{category_name}"
topics: [{', '.join(f'"{t}"' for t in topics)}]
entities: [{', '.join(f'"{e}"' for e in entities)}]
---

# {icon} {title}

> **{doc_type}** · {category_name}

## At a Glance

| Field | Detail |
|-------|--------|
| **Document Type** | {doc_type} |
| **Category** | {icon} {category_name} |
| **Topics** | {' · '.join(topics)} |
| **Applies To** | {' · '.join(entities)} |
| **Obligation Type** | {' · '.join(obligations)} |

## Summary

{summary}
"""

    if scope:
        brief += f"\n**Scope:** {scope}\n"

    if publishing:
        brief += f"""
## Legislative History

{publishing}
"""

    if themes:
        brief += "\n## Key Regulatory Themes\n\n"
        for theme in themes:
            brief += f"- ✅ {theme}\n"

    if parts:
        brief += "\n## Structure (Parts)\n\n"
        for part in parts:
            brief += f"- **{part}**\n"
    elif arrangement:
        brief += "\n## Structure (Arrangement of Sections)\n\n"
        for item in arrangement:
            # Indent sub-items
            if re.match(r'^\d+[A-Z]?\.\s', item):
                brief += f"  - {item}\n"
            elif re.match(r'^Part\s|^PART\s|^Schedule|^SCHEDULE', item, re.IGNORECASE):
                brief += f"- **{item}**\n"
            else:
                brief += f"  - {item}\n"

    if key_sections and not arrangement:
        brief += "\n## Key Provisions\n\n"
        for sec in key_sections:
            brief += f"- {sec}\n"

    if pdf_url:
        brief += f"\n## Source Document\n\n📄 [Download PDF ({title}.pdf)]({pdf_url})\n"
    
    brief += f"""
---

*This brief was generated from the official CIMA legislative text for AML Inner Circle.*
*Source: [CIMA Acts & Regulations](https://www.cima.ky/acts-and-regulations)*
"""
    
    return brief

# ===== MAIN =====
md_files = sorted([f for f in os.listdir(INPUT_DIR) if f.endswith(".md")])
total = len(md_files)
print(f"Generating briefs for {total} regulations...")

for i, filename in enumerate(md_files, 1):
    title = os.path.splitext(filename)[0]
    filepath = os.path.join(INPUT_DIR, filename)
    
    with open(filepath, "r", encoding="utf-8") as f:
        raw_text = f.read()
    
    brief = generate_brief(title, raw_text)
    
    out_path = os.path.join(OUTPUT_DIR, filename)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(brief)
    
    if i % 20 == 0 or i == total:
        print(f"[{i}/{total}] Generated")

print(f"\n{'='*60}")
print(f"✅ Generated {total} briefs in {OUTPUT_DIR}")
