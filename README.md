# AML Inner Circle — Cayman Islands Regulatory Library

A clean, searchable web directory of all 161 Cayman Islands financial regulations published by the Monetary Authority (CIMA). Built for compliance professionals.

---

## Overview

The Regulatory Library mirrors the structure of the [CIMA Acts & Regulations](https://www.cima.ky/acts-and-regulations) page but replaces raw PDF links with professional inline briefs — so users can instantly understand what a document covers without opening it.

**Stack:** Pure HTML + Vanilla CSS + JavaScript. No frameworks, no build tools.

---

## Project Structure

```
regulation-tracker/
├── index.html              # Main web page (single file app)
├── regulations.json        # Generated data file (all 161 regulations + briefs)
├── logo.png                # AML Inner Circle logo
├── build_briefs_json.py    # Script: generates regulations.json from /briefs/
├── generate_briefs.py      # Script: original brief generation from PDFs
├── process_regulations.py  # Script: raw PDF processing
├── briefs/                 # Markdown brief files (one per regulation)
│   ├── aml-financial-crime/
│   ├── banking-trust/
│   ├── insurance/
│   ├── investment-funds/
│   ├── securities-investment/
│   ├── companies-corporate/
│   ├── directors-governance/
│   ├── virtual-assets/
│   ├── monetary-authority/
│   ├── money-services/
│   └── other-regulatory/
└── pdfs/                   # Source PDF files from CIMA
```

---

## How to Run

```bash
cd "/Users/madhanr/AML Inner Circle/regulation-tracker"
python3 -m http.server 8000
```

Open **http://localhost:8000** in your browser.

> ⚠️ Must be served via HTTP (not opened as a file) because `regulations.json` is loaded via `fetch()`.

---

## How to Update

### 1. Edit or Add a Brief

Briefs live in `/briefs/<category>/`. Each is a markdown file with YAML frontmatter:

```markdown
---
title: "Regulation Name"
type: "Regulation"          # Act | Regulation | Order | Rules | Bill
category: "AML & Financial Crime"
topics: ["AML", "CDD"]
entities: ["All Regulated Entities"]
---

## Summary
...

## Key Regulatory Themes
- Customer Due Diligence (CDD)
- Record Keeping

## Legislative History
...
```

### 2. Regenerate the JSON

After editing any brief, run:

```bash
python3 build_briefs_json.py
```

This scans all 11 category folders, parses each markdown file, and outputs `regulations.json`.

### 3. Refresh the Browser

Hard refresh (`Cmd+Shift+R`) to load the updated data.

---

## Design

| Element | Value |
|---------|-------|
| Background | Black (`#0e0e0e`) |
| Accents | Silver (`#C0C0C0`) |
| Header Font | [Special Elite](https://fonts.google.com/specimen/Special+Elite) |
| Body Font | [Geologica](https://fonts.google.com/specimen/Geologica) |
| Source | CIMA — https://www.cima.ky/acts-and-regulations |

---

## Categories

| Category | Folder |
|----------|--------|
| AML & Financial Crime | `aml-financial-crime` |
| Banking & Trust | `banking-trust` |
| Insurance | `insurance` |
| Investment Funds | `investment-funds` |
| Securities & Investment | `securities-investment` |
| Companies & Corporate | `companies-corporate` |
| Directors & Governance | `directors-governance` |
| Virtual Assets | `virtual-assets` |
| Monetary Authority | `monetary-authority` |
| Money Services | `money-services` |
| Other Regulatory | `other-regulatory` |

---

## Brief Display

Clicking **View Brief** on any regulation opens a slide-in panel with:

- **Metadata** — Type, Category, Topics, Applies to
- **Summary** — What the document does, in plain language
- **Key Areas Covered** — Compliance topic tags
- **Legislative History** — Amendment trail (where available)
- **Download PDF** — Link to the original CIMA source document

---

*AML Inner Circle — The professional community for AML practitioners*  
*www.amlinnercircle.com*
