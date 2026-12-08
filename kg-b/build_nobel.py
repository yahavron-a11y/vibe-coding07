"""Build nobel.xlsx from Wikipedia tables.

Run with:
    uv run --with pandas --with lxml --with openpyxl --with requests python build_nobel.py
"""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

import pandas as pd
import requests
from lxml import html as lxml_html
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

HEADERS = {
    "User-Agent": (
        "NobelExcelBuilder/1.0 "
        "(https://en.wikipedia.org/; educational dataset script)"
    )
}

URL_BY_COUNTRY = "https://en.wikipedia.org/wiki/List_of_Nobel_laureates_by_country"
URL_LAUREATES = "https://en.wikipedia.org/wiki/List_of_Nobel_laureates"

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = BASE_DIR / "nobel.xlsx"

# Canonical mapping from Wikipedia Nobel country labels to countries.xlsx Info[Country]
COUNTRY_ALIASES: dict[str, str] = {
    "Russia/ USSR": "Russia",
    "Russia and Soviet Union": "Russia",
    "Czechia": "Czech Republic",
    "East Timor": "Timor-Leste",
    "China, People's Republic of": "China",
    "China, Republic of": "Taiwan",
    "Congo, Democratic Republic": "Democratic Republic of the Congo",
    "Myanmar (Burma)": "Myanmar",
}

CATEGORY_ORDER = [
    "Physics",
    "Chemistry",
    "Physiology or Medicine",
    "Literature",
    "Peace",
    "Economic Sciences",
]


def resolve_countries_xlsx() -> Path:
    candidates = [
        BASE_DIR.parent / "kg-a" / "countries.xlsx",
        BASE_DIR / "countries.xlsx",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(
        f"countries.xlsx not found in any of: {[str(p) for p in candidates]}"
    )


def load_info_countries(path: Path) -> set[str]:
    df_info = pd.read_excel(path, sheet_name="Info")
    return {
        str(c).strip()
        for c in df_info["Country"].dropna()
        if str(c).strip()
    }


def clean_text(val: object) -> str | None:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return None
    s = str(val)
    s = re.sub(r"\[[^\]]*\]", "", s)
    s = s.replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s or None


def canonical_country(raw: str | None) -> str | None:
    s = clean_text(raw)
    if not s:
        return None
    return COUNTRY_ALIASES.get(s, s)


def strip_accents(s: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)
    )


def norm_href(href: str | None) -> str | None:
    if not href:
        return None
    href = re.sub(r"^https?://en\.wikipedia\.org", "", href)
    return unquote(href).strip() or None


def norm_category(raw: str) -> str:
    s = (clean_text(raw) or "").replace("Physiologyor", "Physiology or")
    sl = s.lower()
    if "physics" in sl:
        return "Physics"
    if "chemistry" in sl:
        return "Chemistry"
    if "medicine" in sl or "physiology" in sl:
        return "Physiology or Medicine"
    if "literature" in sl:
        return "Literature"
    if "peace" in sl:
        return "Peace"
    if "econ" in sl:
        return "Economic Sciences"
    return s


def name_tokens(s: str) -> list[str]:
    s = strip_accents(s).lower()
    s = re.sub(r"\(\d+\)|\[[^\]]*\]|\*", "", s)
    s = re.sub(r"\b(jr|sr|ii|iii|iv)\b\.?", "", s)
    return re.findall(r"[a-z]+", s)


def fetch_html(url: str) -> tuple[str, str, str]:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    retrieved = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return resp.url, resp.text, retrieved


def parse_by_country(
    html_text: str, info_countries: set[str]
) -> tuple[pd.DataFrame, list[str]]:
    """Parse Summary wikitable from List_of_Nobel_laureates_by_country."""
    doc = lxml_html.fromstring(html_text)
    tables = doc.xpath('//div[@id="mw-content-text"]//table[contains(@class, "wikitable")]')
    if not tables:
        raise ValueError("Could not find Summary wikitable on List_of_Nobel_laureates_by_country")
    summary_tbl = tables[0]

    rows: list[dict[str, object]] = []
    skipped: list[str] = []
    seen: set[str] = set()

    for tr in summary_tbl.xpath(".//tr")[1:]:
        tds = tr.xpath("./td")
        if len(tds) < 2:
            continue
        raw_country = clean_text(tds[0].text_content())
        raw_count = clean_text(tds[1].text_content())
        if not raw_country or not raw_count:
            continue

        country = canonical_country(raw_country)
        if not country or country not in info_countries:
            skipped.append(f"{raw_country} ({raw_count})")
            continue
        if country in seen:
            continue

        # Parse count without inventing numbers:
        # - For "426 (429)", the first number (426) is laureates, parenthetical is prizes.
        # - For a range like "1–6" (Taiwan), use the upper bound (6) matching Wikipedia's
        #   table rank and the #China,_Republic_of section count.
        m_range = re.match(r"^(\d+)\s*[–-]\s*(\d+)", raw_count)
        m_single = re.match(r"^(\d+)", raw_count)
        if m_range:
            count = int(m_range.group(2))
        elif m_single:
            count = int(m_single.group(1))
        else:
            continue

        rows.append({"Country": country, "Laureates": count})
        seen.add(country)

    df = pd.DataFrame(rows, columns=["Country", "Laureates"])
    return df, skipped


def parse_country_laureate_index(
    html_text: str, info_countries: set[str]
) -> list[dict[str, object]]:
    """Parse H3 country sections in List_of_Nobel_laureates_by_country."""
    doc = lxml_html.fromstring(html_text)
    content = doc.xpath('//div[@id="mw-content-text"]')[0]
    nodes = content.xpath(".//*[self::h2 or self::h3 or self::ol or self::ul]")

    curr_h2: str | None = None
    curr_h3: str | None = None
    records: list[dict[str, object]] = []

    category_patterns = [
        ("Physiology or Medicine", r"\bPhysiology or Medicine\b|\bMedicine\b"),
        ("Physics", r"\bPhysics\b"),
        ("Chemistry", r"\bChemistry\b"),
        ("Literature", r"\bLiterature\b"),
        ("Peace", r"\bPeace\b"),
        ("Economic Sciences", r"\bEconomic Sciences\b|\bEconomics\b"),
    ]

    for el in nodes:
        if el.tag == "h2":
            curr_h2 = clean_text(el.text_content())
            curr_h3 = None
        elif el.tag == "h3":
            if curr_h2 and "category" in curr_h2.lower():
                curr_h3 = clean_text(el.text_content())
        elif el.tag in ("ol", "ul") and curr_h3:
            country = canonical_country(curr_h3)
            if not country or country not in info_countries:
                continue
            for li in el.xpath("./li"):
                txt = clean_text(li.text_content()) or ""
                if not txt:
                    continue
                a_tags = [
                    a
                    for a in li.xpath(".//a[@href]")
                    if not (a.get("href") or "").startswith("#")
                    and "cite_note" not in (a.get("href") or "")
                ]
                href = norm_href(a_tags[0].get("href")) if a_tags else None
                name_part = txt.split(",")[0].strip()
                is_birth_only = "*" in name_part
                has_born_in = "born in" in txt.lower()
                clean_name = name_part.replace("*", "").strip()
                years = [int(y) for y in re.findall(r"\b(19\d\d|20\d\d)\b", txt)]

                cat: str | None = None
                for cat_name, pat in category_patterns:
                    if re.search(pat, txt, re.I):
                        cat = cat_name
                        break

                for y in years:
                    records.append(
                        {
                            "country": country,
                            "name": clean_name,
                            "tokens": name_tokens(clean_name),
                            "href": href,
                            "year": y,
                            "category": cat,
                            "is_birth_only": is_birth_only,
                            "has_born_in": has_born_in,
                        }
                    )

    return records


def match_laureate_country(
    name: str,
    year: int,
    category: str,
    href: str | None,
    index: list[dict[str, object]],
) -> str | None:
    """Match a laureate award to its primary canonical country from by_country index."""
    toks = name_tokens(name)
    # country -> (is_birth_only, has_born_in)
    hits: dict[str, tuple[bool, bool]] = {}

    for rec in index:
        if rec["year"] != year:
            continue
        matched = False
        if href and rec["href"] and href == rec["href"]:
            matched = True
        elif not rec["category"] or rec["category"] == category:
            ctoks: list[str] = rec["tokens"]  # type: ignore[assignment]
            if toks and ctoks:
                if toks == ctoks:
                    matched = True
                elif toks[-1] == ctoks[-1] and (
                    toks[0] == ctoks[0]
                    or (len(toks[0]) == 1 and ctoks[0].startswith(toks[0]))
                    or (len(ctoks[0]) == 1 and toks[0].startswith(ctoks[0]))
                ):
                    matched = True
                elif (
                    len(toks) >= 2
                    and len(ctoks) >= 2
                    and toks[-1] == ctoks[-1]
                    and (
                        len(set(toks) & set(ctoks)) >= 2
                        or toks[0][:4] == ctoks[0][:4]
                    )
                ):
                    matched = True
                elif (
                    len(toks) >= 2
                    and len(ctoks) >= 2
                    and toks[0] == ctoks[0]
                    and toks[1] == ctoks[1]
                ):
                    matched = True
                elif (
                    "civil" in toks
                    and "civil" in ctoks
                    and "liberties" in toks
                    and "liberties" in ctoks
                ):
                    matched = True

        if matched:
            c = str(rec["country"])
            cand = (bool(rec["is_birth_only"]), bool(rec["has_born_in"]))
            if c not in hits or cand < hits[c]:
                hits[c] = cand

    if not hits:
        return None

    # Rank: non-asterisk (False < True) first, then native/non-"born in" (False < True), then alphabetical
    best_country = min(hits.items(), key=lambda kv: (kv[1][0], kv[1][1], kv[0]))[0]
    return best_country


def parse_laureates_and_categories(
    laureates_html: str,
    country_index: list[dict[str, object]],
    min_year: int = 2000,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Parse List_of_Nobel_laureates for both Laureates (2000-today) and ByCategory (all-time)."""
    doc = lxml_html.fromstring(laureates_html)
    tables = doc.xpath('//div[@id="mw-content-text"]//table[contains(@class, "wikitable")]')
    if not tables:
        raise ValueError("Could not find main wikitable on List_of_Nobel_laureates")
    tbl = tables[0]

    raw_headers = [clean_text(th.text_content()) or "" for th in tbl.xpath(".//tr[1]/th")]
    headers = [raw_headers[0]] + [norm_category(h) for h in raw_headers[1:]]

    cat_counts: dict[str, int] = {c: 0 for c in CATEGORY_ORDER}
    laureate_rows: list[dict[str, object]] = []

    for tr in tbl.xpath(".//tr")[1:]:
        tds = tr.xpath("./td|./th")
        if not tds:
            continue
        yr_txt = clean_text(tds[0].text_content()) or ""
        if not re.match(r"^\d{4}$", yr_txt):
            continue
        year = int(yr_txt)

        for col_idx in range(1, min(len(tds), len(headers))):
            cat = headers[col_idx]
            td = tds[col_idx]
            cell_txt = clean_text(td.text_content())
            if (
                not cell_txt
                or cell_txt in ("—", "–", "-", "None")
                or "not awarded" in cell_txt.lower()
                or "cancelled" in cell_txt.lower()
            ):
                continue

            parts = [p.strip() for p in re.split(r";\s*", cell_txt) if p.strip()]
            cat_counts[cat] = cat_counts.get(cat, 0) + len(parts)

            if year >= min_year:
                a_tags = [
                    a
                    for a in td.xpath(".//a[@href]")
                    if not (a.get("href") or "").startswith("#")
                    and "cite_note" not in (a.get("href") or "")
                ]
                for idx_p, part in enumerate(parts):
                    clean_name = re.sub(r"\s*\(\d+\)\s*$", "", part).strip()
                    href = (
                        norm_href(a_tags[idx_p].get("href"))
                        if idx_p < len(a_tags)
                        else None
                    )
                    country = match_laureate_country(
                        clean_name, year, cat, href, country_index
                    )
                    laureate_rows.append(
                        {
                            "Name": clean_name,
                            "Year": year,
                            "Category": cat,
                            "Country": country,
                        }
                    )

    df_laureates = pd.DataFrame(
        laureate_rows, columns=["Name", "Year", "Category", "Country"]
    )
    df_by_category = pd.DataFrame(
        [{"Category": cat, "Count": cat_counts[cat]} for cat in CATEGORY_ORDER],
        columns=["Category", "Count"],
    )
    return df_laureates, df_by_category


def write_sheet_table(
    wb: Workbook,
    sheet_name: str,
    table_name: str,
    df: pd.DataFrame,
    is_first: bool = False,
) -> None:
    ws = wb.active if is_first else wb.create_sheet(title=sheet_name)
    ws.title = sheet_name

    headers = list(df.columns)
    ws.append(headers)

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(
        start_color="1F4E78", end_color="1F4E78", fill_type="solid"
    )
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="left", vertical="center")

    for row_vals in df.itertuples(index=False, name=None):
        cleaned_row = [None if pd.isna(v) else v for v in row_vals]
        ws.append(cleaned_row)

    for row_idx in range(2, len(df) + 2):
        for col_idx, col_name in enumerate(headers, start=1):
            cell = ws.cell(row=row_idx, column=col_idx)
            val = cell.value
            if val is None:
                continue
            if col_name in ("Laureates", "Count") and isinstance(val, int):
                cell.number_format = "#,##0"
            elif col_name == "Year" and isinstance(val, int):
                cell.number_format = "0"

    last_col = get_column_letter(len(headers))
    last_row = max(len(df) + 1, 2)
    ref = f"A1:{last_col}{last_row}"
    tbl = Table(displayName=table_name, ref=ref)
    tbl.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2",
        showFirstColumn=False,
        showLastColumn=False,
        showRowStripes=True,
        showColumnStripes=False,
    )
    ws.add_table(tbl)

    ws.freeze_panes = "A2"
    for col_idx, col_name in enumerate(headers, start=1):
        max_len = len(str(col_name))
        for row_idx in range(2, len(df) + 2):
            v = ws.cell(row=row_idx, column=col_idx).value
            if v is not None:
                max_len = max(max_len, len(str(v)))
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 65)


def main() -> None:
    countries_path = resolve_countries_xlsx()
    info_countries = load_info_countries(countries_path)

    by_country_url, by_country_html, by_country_ts = fetch_html(URL_BY_COUNTRY)
    laureates_url, laureates_html, laureates_ts = fetch_html(URL_LAUREATES)

    df_by_country, skipped_countries = parse_by_country(
        by_country_html, info_countries
    )
    country_index = parse_country_laureate_index(by_country_html, info_countries)
    df_laureates, df_by_category = parse_laureates_and_categories(
        laureates_html, country_index, min_year=2000
    )

    # Validate 100% country name match against countries.xlsx Info sheet
    bad_by_country = set(df_by_country["Country"].dropna()) - info_countries
    bad_laureates = set(df_laureates["Country"].dropna()) - info_countries
    if bad_by_country or bad_laureates:
        raise ValueError(
            f"Unmatched countries found: ByCountry={bad_by_country}, Laureates={bad_laureates}"
        )

    df_sources = pd.DataFrame(
        [
            {"Sheet": "ByCountry", "URL": by_country_url, "Retrieved": by_country_ts},
            {"Sheet": "Laureates", "URL": laureates_url, "Retrieved": laureates_ts},
            {"Sheet": "Laureates", "URL": by_country_url, "Retrieved": by_country_ts},
            {"Sheet": "ByCategory", "URL": laureates_url, "Retrieved": laureates_ts},
        ],
        columns=["Sheet", "URL", "Retrieved"],
    )

    wb = Workbook()
    write_sheet_table(wb, "ByCountry", "tblByCountry", df_by_country, is_first=True)
    write_sheet_table(wb, "Laureates", "tblLaureates", df_laureates)
    write_sheet_table(wb, "ByCategory", "tblByCategory", df_by_category)
    write_sheet_table(wb, "Sources", "tblSources", df_sources)

    wb.save(OUTPUT_PATH)

    print(f"Reference countries file: {countries_path}")
    print(f"Saved {OUTPUT_PATH}")
    if skipped_countries:
        print(f"Omitted non-Info entities from ByCountry: {', '.join(skipped_countries)}")
    print(f"ByCountry: {len(df_by_country)} rows")
    print(f"Laureates: {len(df_laureates)} rows")
    print(f"ByCategory: {len(df_by_category)} rows")
    print(f"Sources: {len(df_sources)} rows")


if __name__ == "__main__":
    main()
