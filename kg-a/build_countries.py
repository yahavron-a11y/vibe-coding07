"""Build countries.xlsx from Wikipedia tables.

Run with:
    uv run --with pandas --with lxml --with openpyxl --with requests python build_countries.py
"""

from __future__ import annotations

import io
import re
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
from lxml import html as lxml_html
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

HEADERS = {
    "User-Agent": (
        "CountriesExcelBuilder/1.0 "
        "(https://en.wikipedia.org/; educational dataset script)"
    )
}

URL_POP = "https://en.wikipedia.org/wiki/List_of_countries_and_dependencies_by_population"
URL_AREA = "https://en.wikipedia.org/wiki/List_of_countries_and_dependencies_by_area"
URL_CONTINENT = (
    "https://en.wikipedia.org/wiki/"
    "List_of_sovereign_states_and_dependent_territories_by_continent"
)
URL_CAPITALS = "https://en.wikipedia.org/wiki/List_of_national_capitals"

OUTPUT_PATH = Path(__file__).resolve().parent / "countries.xlsx"

# Trailing administering-state or status suffixes used on Wikipedia lists
ADMIN_PAREN_RE = re.compile(
    r"\s*\((?:UK|US|France|China|Denmark|Netherlands|Australia|"
    r"New Zealand|Norway|Finland|Chile|Argentina|Unclaimed|disputed)\)\s*$"
)

# Canonical English name mapping so every sheet uses the exact same country name
CANONICAL_NAMES: dict[str, str] = {
    "The Gambia": "Gambia",
    "Gambia, The": "Gambia",
    "Bahamas, The": "Bahamas",
    "Ivory Coast (Côte d'Ivoire)": "Ivory Coast",
    "Côte d'Ivoire": "Ivory Coast",
    "Congo": "Republic of the Congo",
    "Congo, Republic of the": "Republic of the Congo",
    "Congo, Democratic Republic of the": "Democratic Republic of the Congo",
    "East Timor": "Timor-Leste",
    "United States Virgin Islands": "U.S. Virgin Islands",
    "Åland": "Åland Islands",
    "French Southern Territories": "French Southern and Antarctic Lands",
    "Micronesia, Federated States of": "Micronesia",
    "Federated States of Micronesia": "Micronesia",
    "China, People's Republic of": "China",
    "China, Republic of": "Taiwan",
    "Korea, North": "North Korea",
    "Korea, South": "South Korea",
    "Vatican City State": "Vatican City",
    "State of Palestine": "Palestine",
    "Sahrawi Arab Democratic Republic": "Western Sahara",
    "Myanmar (Burma)": "Myanmar",
    "Czechia": "Czech Republic",
    "Cabo Verde": "Cape Verde",
    "São Tomé and Príncipe": "São Tomé and Príncipe",
    "Saint Helena": "Saint Helena, Ascension and Tristan da Cunha",
    "Ascension Island": "Saint Helena, Ascension and Tristan da Cunha",
    "Tristan da Cunha": "Saint Helena, Ascension and Tristan da Cunha",
}

# Non-country aggregates or duplicate sub-national scope rows to exclude from Area
AREA_EXCLUDE = {
    "Earth",
    "Kingdom of Denmark",
    "France (metropolitan)",
    "Norway (mainland)",
    "England",
    "Scotland",
    "Wales",
    "Northern Ireland",
}

# Non-country entries to exclude from Capitals
CAPITALS_EXCLUDE = {
    "European Union (de facto)",
    "European Union",
}


def clean_text(val: object) -> str | None:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return None
    s = str(val)
    # Remove Wikipedia footnote markers like [a], [15], [n 5]
    s = re.sub(r"\[[^\]]*\]", "", s)
    s = s.replace("\xa0", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return s or None


def canonical_country(raw: object) -> str | None:
    s = clean_text(raw)
    if not s:
        return None
    s = ADMIN_PAREN_RE.sub("", s).strip()
    return CANONICAL_NAMES.get(s, s)


def fetch_html(url: str) -> tuple[str, str, str]:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    retrieved = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return resp.url, resp.text, retrieved


def parse_population(html_text: str) -> pd.DataFrame:
    df = pd.read_html(io.StringIO(html_text))[0]
    rows: list[dict[str, object]] = []
    seen: set[str] = set()

    for _, row in df.iterrows():
        raw_loc = clean_text(row["Location"])
        if not raw_loc or raw_loc == "World":
            continue
        country = canonical_country(raw_loc)
        if not country or country in seen:
            continue

        pop_val = row["Population"]
        if pd.isna(pop_val):
            population: int | None = None
        else:
            pop_clean = re.sub(r"[^\d.]", "", str(pop_val))
            population = int(round(float(pop_clean))) if pop_clean else None

        date_val = clean_text(row["Date"])
        rows.append({"Country": country, "Population": population, "Date": date_val})
        seen.add(country)

    return pd.DataFrame(rows, columns=["Country", "Population", "Date"])


def parse_area(html_text: str) -> pd.DataFrame:
    df = pd.read_html(io.StringIO(html_text))[1]
    rows: list[dict[str, object]] = []
    seen: set[str] = set()

    for _, row in df.iterrows():
        raw_loc = clean_text(row["Country / dependency"])
        if not raw_loc or raw_loc in AREA_EXCLUDE:
            continue
        country = canonical_country(raw_loc)
        if not country or country in AREA_EXCLUDE or country in seen:
            continue

        tot_str = clean_text(row["Total in km2 (mi2)"])
        area_km2: int | float | None = None
        if tot_str:
            m = re.match(r"^([\d,]+(?:\.\d+)?)", tot_str)
            if m:
                num_str = m.group(1).replace(",", "")
                area_km2 = float(num_str) if "." in num_str else int(num_str)

        rows.append({"Country": country, "Area_km2": area_km2})
        seen.add(country)

    return pd.DataFrame(rows, columns=["Country", "Area_km2"])


def parse_continents(html_text: str) -> dict[str, list[str]]:
    """Parse List_of_sovereign_states_and_dependent_territories_by_continent."""
    doc = lxml_html.fromstring(html_text)
    valid_continents = {
        "Africa",
        "Asia",
        "Europe",
        "North America",
        "Oceania",
        "South America",
        "Antarctica",
    }

    country_continents: dict[str, list[str]] = {}
    current_continent: str | None = None

    xpath = (
        '//div[@id="mw-content-text"]'
        '//*[self::h2 or self::table[contains(@class, "wikitable")]]'
    )
    for el in doc.xpath(xpath):
        if el.tag == "h2":
            heading = clean_text(el.text_content()) or ""
            current_continent = heading if heading in valid_continents else None
        elif el.tag == "table" and current_continent:
            for tr in el.xpath(".//tr"):
                tds = tr.xpath("./td")
                if not tds:
                    continue
                if current_continent == "Antarctica" and len(tds) >= 2:
                    raw_name = clean_text(tds[1].text_content())
                else:
                    raw_name = clean_text(tds[0].text_content())
                if not raw_name or "↓" in raw_name or "→" in raw_name:
                    continue
                # Common name appears before the en-dash/em-dash separating the formal name
                common = re.split(r"\s+[–—-]\s+", raw_name)[0].strip()
                country = canonical_country(common)
                if not country:
                    continue
                conts = country_continents.setdefault(country, [])
                if current_continent not in conts:
                    conts.append(current_continent)

    return country_continents


def parse_info(
    capitals_html: str,
    continent_map: dict[str, list[str]],
    pop_countries: list[str],
    area_countries: list[str],
) -> pd.DataFrame:
    """Build Info (Country, Continent, Capital) combining capitals & continent lists."""
    df_cap = pd.read_html(io.StringIO(capitals_html))[1]

    cap_by_country: dict[str, list[str]] = {}
    cont_from_cap: dict[str, str] = {}

    for _, row in df_cap.iterrows():
        raw_country = clean_text(row["Country/Territory"])
        if not raw_country or raw_country in CAPITALS_EXCLUDE:
            continue

        country = canonical_country(raw_country)
        if not country or country in CAPITALS_EXCLUDE:
            continue

        city = clean_text(row["City/Town"])
        # Preserve island label when merging Saint Helena / Ascension / Tristan da Cunha
        if raw_country in ("Saint Helena", "Ascension Island", "Tristan da Cunha") and city:
            city = f"{city} ({raw_country})"

        if city:
            cities = cap_by_country.setdefault(country, [])
            if city not in cities:
                cities.append(city)

        cont = clean_text(row["Continent"])
        if cont and country not in cont_from_cap:
            cont_from_cap[country] = cont

    # Include all countries from capitals list plus any in Population/Area that appear in continent_map
    all_countries: set[str] = set(cap_by_country.keys())
    for c in pop_countries + area_countries:
        if c in continent_map or c in cap_by_country:
            all_countries.add(c)

    rows: list[dict[str, object]] = []
    for country in sorted(all_countries):
        continent = cont_from_cap.get(country)
        if not continent:
            conts = continent_map.get(country)
            if conts:
                continent = "/".join(conts)
        capitals = cap_by_country.get(country)
        capital = "; ".join(capitals) if capitals else None
        rows.append(
            {
                "Country": country,
                "Continent": continent,
                "Capital": capital,
            }
        )

    return pd.DataFrame(rows, columns=["Country", "Continent", "Capital"])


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
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="left", vertical="center")

    for row_vals in df.itertuples(index=False, name=None):
        cleaned_row = [None if pd.isna(v) else v for v in row_vals]
        ws.append(cleaned_row)

    # Number formatting
    for row_idx in range(2, len(df) + 2):
        for col_idx, col_name in enumerate(headers, start=1):
            cell = ws.cell(row=row_idx, column=col_idx)
            val = cell.value
            if val is None:
                continue
            if col_name == "Population" and isinstance(val, (int, float)):
                cell.number_format = "#,##0"
            elif col_name == "Area_km2" and isinstance(val, int):
                cell.number_format = "#,##0"
            elif col_name == "Area_km2" and isinstance(val, float):
                cell.number_format = "#,##0.00" if round(val, 1) != val else "#,##0.0"

    # Add named Excel Table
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

    # Freeze header row and auto-fit column widths
    ws.freeze_panes = "A2"
    for col_idx, col_name in enumerate(headers, start=1):
        max_len = len(str(col_name))
        for row_idx in range(2, len(df) + 2):
            v = ws.cell(row=row_idx, column=col_idx).value
            if v is not None:
                max_len = max(max_len, len(str(v)))
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 65)


def main() -> None:
    pop_url, pop_html, pop_ts = fetch_html(URL_POP)
    area_url, area_html, area_ts = fetch_html(URL_AREA)
    cont_url, cont_html, cont_ts = fetch_html(URL_CONTINENT)
    cap_url, cap_html, cap_ts = fetch_html(URL_CAPITALS)

    df_pop = parse_population(pop_html)
    df_area = parse_area(area_html)
    continent_map = parse_continents(cont_html)
    df_info = parse_info(
        cap_html,
        continent_map,
        df_pop["Country"].tolist(),
        df_area["Country"].tolist(),
    )

    df_sources = pd.DataFrame(
        [
            {"Sheet": "Population", "URL": pop_url, "Retrieved": pop_ts},
            {"Sheet": "Area", "URL": area_url, "Retrieved": area_ts},
            {"Sheet": "Info", "URL": cont_url, "Retrieved": cont_ts},
            {"Sheet": "Info", "URL": cap_url, "Retrieved": cap_ts},
        ],
        columns=["Sheet", "URL", "Retrieved"],
    )

    wb = Workbook()
    write_sheet_table(wb, "Population", "tblPopulation", df_pop, is_first=True)
    write_sheet_table(wb, "Area", "tblArea", df_area)
    write_sheet_table(wb, "Info", "tblInfo", df_info)
    write_sheet_table(wb, "Sources", "tblSources", df_sources)

    wb.save(OUTPUT_PATH)

    print(f"Saved {OUTPUT_PATH}")
    print(f"Population: {len(df_pop)} rows")
    print(f"Area: {len(df_area)} rows")
    print(f"Info: {len(df_info)} rows")
    print(f"Sources: {len(df_sources)} rows")


if __name__ == "__main__":
    main()
