#!/usr/bin/env python3
"""
Parse all brief markdown files from /briefs/ subdirectories and generate
a single regulations.json with embedded HTML brief content for the
regulation tracker page.
"""

import json
import os
import re
import yaml
from pathlib import Path

BRIEFS_DIR = Path(__file__).parent / "briefs"
OUTPUT_FILE = Path(__file__).parent / "regulations.json"

# Category metadata — matches existing index.html DATA structure
CATEGORY_META = {
    "aml-financial-crime": {
        "name": "AML & Financial Crime",
        "icon": "🔒",
        "description": "Anti-money laundering, proceeds of crime, counter-terrorism financing, and proliferation financing regulations.",
    },
    "banking-trust": {
        "name": "Banking & Trust",
        "icon": "🏦",
        "description": "Regulations governing banks, trust companies, licensing, and related fees.",
    },
    "insurance": {
        "name": "Insurance",
        "icon": "📊",
        "description": "Insurance industry regulation including licensing, solvency, reporting, and fees.",
    },
    "investment-funds": {
        "name": "Investment Funds",
        "icon": "💰",
        "description": "Mutual funds, private funds, and related licensing, fees, and annual return regulations.",
    },
    "securities-investment": {
        "name": "Securities & Investment",
        "icon": "📈",
        "description": "Securities investment business regulations including licensing, conduct, and financial requirements.",
    },
    "companies-corporate": {
        "name": "Companies & Corporate",
        "icon": "🏢",
        "description": "Company management, limited liability companies, partnerships, beneficial ownership, and foundations.",
    },
    "directors-governance": {
        "name": "Directors & Governance",
        "icon": "👤",
        "description": "Directors registration, licensing, and corporate governance regulations.",
    },
    "virtual-assets": {
        "name": "Virtual Assets",
        "icon": "💱",
        "description": "Virtual asset service provider regulation, licensing, and compliance requirements.",
    },
    "monetary-authority": {
        "name": "Monetary Authority",
        "icon": "🏛️",
        "description": "CIMA's own enabling legislation and administrative regulations.",
    },
    "money-services": {
        "name": "Money Services",
        "icon": "💸",
        "description": "Money services business regulation, licensing, and compliance.",
    },
    "other-regulatory": {
        "name": "Other Regulatory",
        "icon": "📋",
        "description": "Special economic zones, cooperative societies, development bank, dormant accounts, FOI, insolvency, public authorities, and other legislation.",
    },
}


def parse_frontmatter(content: str):
    """Extract YAML frontmatter and body from markdown content."""
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                fm = yaml.safe_load(parts[1])
                body = parts[2].strip()
                return fm or {}, body
            except yaml.YAMLError:
                pass
    return {}, content.strip()


def extract_brief_data(md_body: str) -> dict:
    """Extract structured data from brief markdown for professional display."""
    data = {
        "summary": "",
        "scope": "",
        "legislative_history": "",
        "themes": [],
    }

    # Extract summary
    summary_match = re.search(r"## Summary\s*\n+(.+?)(?=\n##|\Z)", md_body, re.DOTALL)
    if summary_match:
        raw = summary_match.group(1).strip()
        lines = [l.strip() for l in raw.split("\n") if l.strip()]
        summary_parts = []
        scope_parts = []
        for line in lines:
            clean = re.sub(r"\*\*(.+?)\*\*", r"\1", line)
            if clean.startswith("Scope:"):
                scope_parts.append(clean.replace("Scope:", "").strip())
            else:
                summary_parts.append(clean)
        data["summary"] = " ".join(summary_parts)
        data["scope"] = " ".join(scope_parts)

    # Extract key themes
    themes_match = re.search(r"## Key Regulatory Themes\s*\n+(.+?)(?=\n##|\Z)", md_body, re.DOTALL)
    if themes_match:
        raw = themes_match.group(1).strip()
        for line in raw.split("\n"):
            line = line.strip()
            if line.startswith("- "):
                theme = line[2:].strip()
                # Remove emoji checkmarks
                theme = re.sub(r"^[✅❌⚠️🔒📊💰📈🏢👤💱🏛️💸📋🏦]\s*", "", theme)
                if theme:
                    data["themes"].append(theme)

    # Extract legislative history
    history_match = re.search(r"## Legislative History\s*\n+(.+?)(?=\n##|\Z)", md_body, re.DOTALL)
    if history_match:
        raw = history_match.group(1).strip()
        # Clean up and join into readable text
        lines = [l.strip() for l in raw.split("\n") if l.strip()]
        data["legislative_history"] = " ".join(lines)

    return data


def build_brief_html(data: dict, reg_info: dict) -> str:
    """Build professional compliance brief HTML from extracted data."""
    parts = []

    # Metadata bar
    meta_items = []
    meta_items.append(f'<span class="brief-meta-item"><strong>Type</strong> {reg_info["type"]}</span>')
    meta_items.append(f'<span class="brief-meta-item"><strong>Category</strong> {reg_info["category_name"]}</span>')
    if reg_info.get("topics"):
        meta_items.append(f'<span class="brief-meta-item"><strong>Topics</strong> {" · ".join(reg_info["topics"])}</span>')
    entities = reg_info.get("entities", [])
    if entities and entities != ["General"]:
        meta_items.append(f'<span class="brief-meta-item"><strong>Applies to</strong> {", ".join(entities)}</span>')
    parts.append(f'<div class="brief-meta-bar">{"".join(meta_items)}</div>')

    # Summary
    if data["summary"]:
        parts.append(f'<div class="brief-summary-block"><p>{data["summary"]}</p></div>')

    # Scope
    if data["scope"]:
        parts.append(f'<p class="brief-scope">{data["scope"]}</p>')

    # Key areas covered
    if data["themes"]:
        theme_tags = "".join(f'<span class="brief-theme">{t}</span>' for t in data["themes"])
        parts.append(f'<div class="brief-themes-section"><h4 class="brief-section-label">Key Areas Covered</h4><div class="brief-themes-grid">{theme_tags}</div></div>')

    # Legislative history
    if data["legislative_history"]:
        parts.append(f'<div class="brief-history-section"><h4 class="brief-section-label">Legislative History</h4><p class="brief-history-text">{data["legislative_history"]}</p></div>')

    return "\n".join(parts)


def detect_type_from_title(title: str) -> str:
    """Detect regulation type from title."""
    title_lower = title.lower()
    if "bill" in title_lower:
        return "Bill"
    if "order" in title_lower:
        return "Order"
    if "rules" in title_lower:
        return "Rules"
    if "regulation" in title_lower:
        return "Regulation"
    if "act" in title_lower:
        return "Act"
    return "Regulation"


def detect_obligation(doc_type: str, title: str) -> list:
    """Detect obligation type from document type and title."""
    title_lower = title.lower()
    obligations = []
    if doc_type == "Act":
        obligations.append("Primary Legislation")
    elif doc_type == "Bill":
        obligations.append("General")
    elif doc_type == "Order" and "commencement" in title_lower:
        obligations.append("Commencement")
    elif doc_type == "Rules":
        obligations.append("General")
    else:
        if "fee" in title_lower:
            obligations.append("Fees & Applications")
        if "licen" in title_lower:
            obligations.append("Licensing")
        if "report" in title_lower or "annual return" in title_lower:
            obligations.append("Reporting")
        if "conduct" in title_lower:
            obligations.append("Conduct of Business")
        if "financial requirement" in title_lower or "capital" in title_lower or "solvency" in title_lower:
            obligations.append("Financial Requirements")
        if "administrative fine" in title_lower:
            obligations.append("Enforcement")
        if not obligations:
            obligations.append("Subsidiary Regulation")
    return obligations


def detect_entities(category: str, title: str) -> list:
    """Detect regulated entities from category and title."""
    title_lower = title.lower()
    if category == "aml-financial-crime":
        return ["All Regulated Entities"]
    if category in ("banking-trust",):
        if "bank" in title_lower and "trust" in title_lower:
            return ["Banks", "Trust Companies"]
        if "trust" in title_lower:
            return ["Trust Companies"]
        return ["Banks"]
    if category == "insurance":
        return ["Insurers"]
    if category == "investment-funds":
        if "private" in title_lower:
            return ["Private Funds"]
        return ["Mutual Funds"]
    if category == "securities-investment":
        return ["Securities Firms"]
    if category == "virtual-assets":
        return ["VASPs"]
    if category == "money-services":
        return ["MSBs"]
    if "llc" in title_lower or "llp" in title_lower or "partnership" in title_lower or "liability" in title_lower:
        return ["LLCs/LLPs"]
    if "company manage" in title_lower:
        return ["Company Managers"]
    return ["General"]


def build_json():
    regulations = []
    category_counts = {}

    for cat_dir in sorted(BRIEFS_DIR.iterdir()):
        if not cat_dir.is_dir():
            continue
        cat_slug = cat_dir.name
        if cat_slug not in CATEGORY_META:
            continue

        cat_meta = CATEGORY_META[cat_slug]
        count = 0

        for md_file in sorted(cat_dir.iterdir()):
            if not md_file.name.endswith(".md"):
                continue

            content = md_file.read_text(encoding="utf-8")
            fm, body = parse_frontmatter(content)

            title = fm.get("title", md_file.stem)
            doc_type = fm.get("type", detect_type_from_title(title))
            topics = fm.get("topics", [])
            entities = fm.get("entities", detect_entities(cat_slug, title))

            # Generate professional brief HTML
            brief_data = extract_brief_data(body)
            reg_info_for_brief = {
                "type": doc_type,
                "category_name": cat_meta["name"],
                "topics": topics,
                "entities": entities,
            }
            brief_html = build_brief_html(brief_data, reg_info_for_brief)

            # Build summary from first paragraph or frontmatter
            summary_match = re.search(r"## Summary\s*\n+(.+?)(?=\n#|\n\n##|\Z)", body, re.DOTALL)
            summary = ""
            if summary_match:
                summary = summary_match.group(1).strip().split("\n")[0]
            if not summary:
                summary = f"{doc_type} under the {cat_meta['name']} framework."

            reg = {
                "title": title,
                "filename": md_file.name,
                "category": cat_slug,
                "category_name": cat_meta["name"],
                "icon": cat_meta["icon"],
                "type": doc_type,
                "topics": topics,
                "regulated_entities": entities,
                "obligation_type": detect_obligation(doc_type, title),
                "summary": summary,
                "pdf_url": f"pdfs/{md_file.stem}.pdf",
                "path": f"{cat_slug}/{md_file.name}",
                "brief_html": brief_html,
            }
            regulations.append(reg)
            count += 1

        category_counts[cat_slug] = count

    # Build metadata
    metadata = {
        "source": "Cayman Islands Monetary Authority (CIMA)",
        "source_url": "https://www.cima.ky/acts-and-regulations",
        "total_documents": len(regulations),
        "categories": {},
    }
    for slug, meta in CATEGORY_META.items():
        metadata["categories"][slug] = {
            "name": meta["name"],
            "icon": meta["icon"],
            "description": meta["description"],
            "count": category_counts.get(slug, 0),
        }

    output = {"metadata": metadata, "regulations": regulations}

    OUTPUT_FILE.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"✅ Generated {OUTPUT_FILE} with {len(regulations)} regulations")


if __name__ == "__main__":
    build_json()
