#!/usr/bin/env python3
"""Download and normalize core research sources for local RAG indexing.

Outputs:
- scientific_papers/meta/*.xml|*.json|*.html
- scientific_papers/pdf/*.pdf
- scientific_papers/txt/*.txt
- scientific_papers/meta/sources_manifest.json
- RESEARCH_INDEX.md
"""

from __future__ import annotations

import json
import re
import textwrap
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
PAPERS_DIR = ROOT / "scientific_papers"
META_DIR = PAPERS_DIR / "meta"
PDF_DIR = PAPERS_DIR / "pdf"
TXT_DIR = PAPERS_DIR / "txt"

for directory in (META_DIR, PDF_DIR, TXT_DIR):
    directory.mkdir(parents=True, exist_ok=True)


@dataclass
class SourceSpec:
    key: str
    title_hint: str
    strategy: str  # pmc | doi_frontiers
    pmc_id: str | None = None
    doi: str | None = None
    full_url: str | None = None
    pdf_url: str | None = None
    notes: str | None = None


SOURCES: list[SourceSpec] = [
    SourceSpec(
        key="membrane_lipid_replacement_2021",
        title_hint="Membrane Lipid Replacement and Its Clinical Utility in Restoring Mitochondrial Function",
        strategy="pmc",
        pmc_id="PMC8707623",
        notes="Core MLR source requested in plan.",
    ),
    SourceSpec(
        key="adipose_linoleic_acid_2015",
        title_hint="Increase in Adipose Tissue Linoleic Acid of US Adults in the Last Half Century",
        strategy="pmc",
        pmc_id="PMC4642429",
        notes="Core LA bioaccumulation source (Guyenet/Carlson).",
    ),
    SourceSpec(
        key="energy_model_insulin_resistance_2025",
        title_hint="The energy model of insulin resistance",
        strategy="doi_frontiers",
        doi="10.3389/fnut.2025.1532961",
        full_url="https://www.frontiersin.org/journals/nutrition/articles/10.3389/fnut.2025.1532961/full",
        pdf_url="https://www.frontiersin.org/journals/nutrition/articles/10.3389/fnut.2025.1532961/pdf",
        notes="Correct DOI discovered via Crossref; replaces non-resolving 10.3389/fnut.2025.1604027.",
    ),
    SourceSpec(
        key="soybean_oil_testosterone_leydig_2021",
        title_hint="Effects of increasing intake of soybean oil on synthesis of testosterone in Leydig cells",
        strategy="pmc",
        pmc_id="PMC8157704",
        notes="Direct source for CYP11A1/CYP17A1 suppression claims in soybean-oil context.",
    ),
    SourceSpec(
        key="rapeseed_canola_shrsp_2022",
        title_hint="Rapeseed (canola) oil aggravates metabolic syndrome-like conditions",
        strategy="pmc",
        pmc_id="PMC8866840",
        notes="Canola-focused supporting source; includes testosterone-related outcomes.",
    ),
]

SESSION = requests.Session()
SESSION.headers.update(
    {
        "User-Agent": "FitnessCoachResearchIndexer/1.0 (+local personal use)",
        "Accept-Language": "en-US,en;q=0.9",
    }
)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def clean_text(value: str) -> str:
    value = re.sub(r"\r\n?", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def write_text(path: Path, content: str) -> None:
    path.write_text(clean_text(content) + "\n", encoding="utf-8")


def get_crossref_metadata(doi: str) -> dict[str, Any]:
    url = f"https://api.crossref.org/works/{doi}"
    resp = SESSION.get(url, timeout=60)
    if resp.status_code != 200:
        return {"doi": doi, "crossref_status": resp.status_code}

    msg = resp.json().get("message", {})
    title = ""
    if isinstance(msg.get("title"), list) and msg["title"]:
        title = msg["title"][0]
    return {
        "doi": doi,
        "title": title,
        "publisher": msg.get("publisher"),
        "container_title": (msg.get("container-title") or [""])[0],
        "issued": msg.get("issued"),
        "type": msg.get("type"),
        "URL": msg.get("URL"),
    }


def parse_pmc_xml(xml_text: str) -> dict[str, Any]:
    soup = BeautifulSoup(xml_text, "xml")

    def first_text(selector: str) -> str | None:
        node = soup.select_one(selector)
        if not node:
            return None
        return node.get_text(" ", strip=True)

    title = first_text("article-title")
    journal = first_text("journal-title")

    doi = None
    for aid in soup.find_all("article-id"):
        if aid.get("pub-id-type") == "doi":
            doi = aid.get_text(strip=True)
            break

    pmid = None
    for aid in soup.find_all("article-id"):
        if aid.get("pub-id-type") == "pmid":
            pmid = aid.get_text(strip=True)
            break

    year = None
    pub_year = soup.select_one("pub-date year")
    if pub_year:
        year = pub_year.get_text(strip=True)

    abstract_node = soup.find("abstract")
    body_node = soup.find("body")

    abstract_text = abstract_node.get_text("\n", strip=True) if abstract_node else ""
    body_text = body_node.get_text("\n", strip=True) if body_node else ""

    combined = []
    if abstract_text:
        combined.append("ABSTRACT\n" + abstract_text)
    if body_text:
        combined.append("BODY\n" + body_text)

    return {
        "title": title,
        "journal": journal,
        "year": year,
        "doi": doi,
        "pmid": pmid,
        "has_full_body": bool(body_node),
        "text": "\n\n".join(combined),
    }


def fetch_pmc(spec: SourceSpec) -> dict[str, Any]:
    assert spec.pmc_id
    pmc_id = spec.pmc_id

    efetch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmc_id}"
    efetch_resp = SESSION.get(efetch_url, timeout=90)
    efetch_resp.raise_for_status()

    xml_path = META_DIR / f"{spec.key}.xml"
    xml_path.write_text(efetch_resp.text, encoding="utf-8")

    parsed = parse_pmc_xml(efetch_resp.text)

    txt_path = TXT_DIR / f"{spec.key}.txt"
    write_text(
        txt_path,
        textwrap.dedent(
            f"""
            SOURCE_KEY: {spec.key}
            STRATEGY: pmc_efetch
            PMC_ID: {pmc_id}
            TITLE: {parsed.get('title') or spec.title_hint}
            JOURNAL: {parsed.get('journal') or ''}
            YEAR: {parsed.get('year') or ''}
            DOI: {parsed.get('doi') or ''}
            PMID: {parsed.get('pmid') or ''}
            HAS_FULL_BODY: {parsed.get('has_full_body')}

            {parsed.get('text') or 'No text extracted.'}
            """
        ),
    )

    oa_url = f"https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id={pmc_id}"
    oa_resp = SESSION.get(oa_url, timeout=60)
    oa_resp.raise_for_status()
    oa_xml_path = META_DIR / f"{spec.key}.oa.xml"
    oa_xml_path.write_text(oa_resp.text, encoding="utf-8")

    open_access = "idIsNotOpenAccess" not in oa_resp.text

    record = {
        "key": spec.key,
        "strategy": spec.strategy,
        "pmc_id": pmc_id,
        "title": parsed.get("title") or spec.title_hint,
        "journal": parsed.get("journal"),
        "year": parsed.get("year"),
        "doi": parsed.get("doi"),
        "pmid": parsed.get("pmid"),
        "open_access_feed": open_access,
        "full_text_extracted": bool(parsed.get("has_full_body")),
        "text_path": str(txt_path.relative_to(ROOT)),
        "xml_path": str(xml_path.relative_to(ROOT)),
        "oa_xml_path": str(oa_xml_path.relative_to(ROOT)),
        "notes": spec.notes,
        "downloaded_at": now_iso(),
    }
    return record


def extract_frontiers_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    title = ""
    meta_title = soup.find("meta", attrs={"property": "og:title"})
    if meta_title and meta_title.get("content"):
        title = meta_title["content"]

    article = soup.find("article")
    if article:
        body_text = article.get_text("\n", strip=True)
    else:
        body_text = soup.get_text("\n", strip=True)

    header = f"TITLE: {title}\n" if title else ""
    return header + body_text


def fetch_frontiers(spec: SourceSpec) -> dict[str, Any]:
    assert spec.doi and spec.full_url and spec.pdf_url

    meta = get_crossref_metadata(spec.doi)

    full_resp = SESSION.get(spec.full_url, timeout=90)
    full_resp.raise_for_status()

    html_path = META_DIR / f"{spec.key}.full.html"
    html_path.write_text(full_resp.text, encoding="utf-8")

    txt_path = TXT_DIR / f"{spec.key}.txt"
    write_text(
        txt_path,
        textwrap.dedent(
            f"""
            SOURCE_KEY: {spec.key}
            STRATEGY: doi_frontiers
            DOI: {spec.doi}
            TITLE: {meta.get('title') or spec.title_hint}
            JOURNAL: {meta.get('container_title') or ''}

            {extract_frontiers_text(full_resp.text)}
            """
        ),
    )

    pdf_path = PDF_DIR / f"{spec.key}.pdf"
    pdf_status = "not_downloaded"
    try:
        pdf_resp = SESSION.get(spec.pdf_url, timeout=120)
        if pdf_resp.status_code == 200 and pdf_resp.headers.get("content-type", "").lower().startswith("application/pdf"):
            pdf_path.write_bytes(pdf_resp.content)
            pdf_status = "downloaded"
        else:
            pdf_status = f"failed_status_{pdf_resp.status_code}"
    except Exception as exc:  # noqa: BLE001
        pdf_status = f"error: {exc}"

    record = {
        "key": spec.key,
        "strategy": spec.strategy,
        "doi": spec.doi,
        "title": meta.get("title") or spec.title_hint,
        "journal": meta.get("container_title"),
        "publisher": meta.get("publisher"),
        "text_path": str(txt_path.relative_to(ROOT)),
        "html_path": str(html_path.relative_to(ROOT)),
        "pdf_path": str(pdf_path.relative_to(ROOT)) if pdf_status == "downloaded" else None,
        "pdf_status": pdf_status,
        "notes": spec.notes,
        "downloaded_at": now_iso(),
    }

    meta_path = META_DIR / f"{spec.key}.crossref.json"
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    record["crossref_path"] = str(meta_path.relative_to(ROOT))
    return record


def render_index(manifest: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Research Index")
    lines.append("")
    lines.append(f"Generated: {manifest['generated_at']}")
    lines.append("")
    lines.append("## Sources")
    lines.append("")

    for src in manifest["sources"]:
        lines.append(f"### {src.get('title') or src['key']}")
        lines.append(f"- `key`: {src['key']}")
        if src.get("strategy"):
            lines.append(f"- `strategy`: {src['strategy']}")
        if src.get("pmc_id"):
            lines.append(f"- `pmc_id`: {src['pmc_id']}")
        if src.get("pmid"):
            lines.append(f"- `pmid`: {src['pmid']}")
        if src.get("doi"):
            lines.append(f"- `doi`: {src['doi']}")
        if src.get("journal"):
            lines.append(f"- `journal`: {src['journal']}")
        if src.get("year"):
            lines.append(f"- `year`: {src['year']}")
        if src.get("text_path"):
            lines.append(f"- `text_path`: {src['text_path']}")
        if src.get("xml_path"):
            lines.append(f"- `xml_path`: {src['xml_path']}")
        if src.get("html_path"):
            lines.append(f"- `html_path`: {src['html_path']}")
        if src.get("pdf_path"):
            lines.append(f"- `pdf_path`: {src['pdf_path']}")
        if src.get("pdf_status"):
            lines.append(f"- `pdf_status`: {src['pdf_status']}")
        if src.get("open_access_feed") is not None:
            lines.append(f"- `open_access_feed`: {src['open_access_feed']}")
        if src.get("full_text_extracted") is not None:
            lines.append(f"- `full_text_extracted`: {src['full_text_extracted']}")
        if src.get("notes"):
            lines.append(f"- `notes`: {src['notes']}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    manifest: dict[str, Any] = {
        "generated_at": now_iso(),
        "root": str(ROOT),
        "sources": [],
    }

    for spec in SOURCES:
        try:
            if spec.strategy == "pmc":
                record = fetch_pmc(spec)
            elif spec.strategy == "doi_frontiers":
                record = fetch_frontiers(spec)
            else:
                raise RuntimeError(f"Unknown strategy: {spec.strategy}")
            record["status"] = "ok"
        except Exception as exc:  # noqa: BLE001
            record = {
                "key": spec.key,
                "strategy": spec.strategy,
                "status": "error",
                "error": str(exc),
                "notes": spec.notes,
            }
        manifest["sources"].append(record)

    manifest_path = META_DIR / "sources_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    index_md = ROOT / "RESEARCH_INDEX.md"
    index_md.write_text(render_index(manifest), encoding="utf-8")

    print(f"Wrote manifest: {manifest_path}")
    print(f"Wrote index: {index_md}")
    ok_count = sum(1 for s in manifest["sources"] if s.get("status") == "ok")
    print(f"Completed: {ok_count}/{len(manifest['sources'])} sources downloaded successfully")


if __name__ == "__main__":
    main()
