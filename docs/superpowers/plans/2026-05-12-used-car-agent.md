# Used Car Search Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI script that scrapes CarGurus, Cars.com, CarMax, and AutoTrader for used pickup trucks and SUVs matching specific criteria and generates an interactive HTML results page that auto-opens in the browser.

**Architecture:** Playwright headless Chromium browser scrapes four sites sequentially; each site scraper returns a list of `Listing` dataclasses; `html_generator.py` renders them into a self-contained HTML file with sort/filter interactivity; the file is written and auto-opened via `webbrowser.open()`.

**Tech Stack:** Python 3.10+, Playwright (sync API), pytest, pytest-mock, dataclasses

---

## File Map

| File | Responsibility |
|------|---------------|
| `listing.py` | `Listing` dataclass — single source of truth for the data model |
| `html_generator.py` | `generate_html(listings) -> str` and `save_and_open(listings, path)` |
| `scrapers/__init__.py` | Empty package marker |
| `scrapers/cargurus.py` | CarGurus search URL + `scrape(browser)` + `_parse_card()` |
| `scrapers/cars_com.py` | Cars.com search URL + `scrape(browser)` + `_parse_card()` |
| `scrapers/carmax.py` | CarMax search URL + `scrape(browser)` + `_parse_card()` |
| `scrapers/autotrader.py` | AutoTrader search URL + `scrape(browser)` + `_parse_card()` |
| `car_search.py` | Entry point — launches browser, calls all scrapers, calls `save_and_open` |
| `requirements.txt` | Python dependencies |
| `tests/test_listing.py` | Tests for `Listing` construction |
| `tests/test_html_generator.py` | Tests for `generate_html` and `save_and_open` |
| `tests/test_scrapers.py` | Tests for scraper URL construction |

---

## Task 1: Project setup

**Files:**
- Create: `requirements.txt`
- Create: `tests/__init__.py`
- Create: `scrapers/__init__.py`

- [ ] **Step 1: Write requirements.txt**

```
playwright==1.44.0
pytest==8.2.0
pytest-mock==3.14.0
```

- [ ] **Step 2: Install dependencies and Playwright browser**

```bash
cd /Users/rhysl/car_search
pip install -r requirements.txt
playwright install chromium
```

Expected: `Chromium X.X downloaded to ...`

- [ ] **Step 3: Create empty package files**

Create `tests/__init__.py` (empty file) and `scrapers/__init__.py` (empty file).

- [ ] **Step 4: Commit**

```bash
git add requirements.txt tests/__init__.py scrapers/__init__.py
git commit -m "chore: project setup and dependencies"
```

---

## Task 2: Listing dataclass

**Files:**
- Create: `listing.py`
- Create: `tests/test_listing.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/test_listing.py
from listing import Listing

def test_listing_construction():
    l = Listing(
        source="CarGurus",
        year=2023,
        make="Toyota",
        model="Tacoma",
        trim="TRD Off-Road",
        miles=28450,
        price=34995,
        image_url="https://example.com/tacoma.jpg",
        listing_url="https://cargurus.com/listing/123",
    )
    assert l.source == "CarGurus"
    assert l.year == 2023
    assert l.price == 34995
    assert l.miles == 28450
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_listing.py -v
```

Expected: `ImportError: No module named 'listing'`

- [ ] **Step 3: Implement listing.py**

```python
from dataclasses import dataclass

@dataclass
class Listing:
    source: str
    year: int
    make: str
    model: str
    trim: str
    miles: int
    price: int
    image_url: str
    listing_url: str
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_listing.py -v
```

Expected: `PASSED`

- [ ] **Step 5: Commit**

```bash
git add listing.py tests/test_listing.py
git commit -m "feat: add Listing dataclass"
```

---

## Task 3: HTML generator

**Files:**
- Create: `html_generator.py`
- Create: `tests/test_html_generator.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_html_generator.py
from listing import Listing
from html_generator import generate_html

SAMPLE_LISTINGS = [
    Listing(
        source="CarGurus",
        year=2023,
        make="Toyota",
        model="Tacoma",
        trim="TRD Off-Road",
        miles=28450,
        price=34995,
        image_url="https://example.com/tacoma.jpg",
        listing_url="https://cargurus.com/listing/1",
    ),
    Listing(
        source="AutoTrader",
        year=2022,
        make="Ford",
        model="F-150",
        trim="XLT",
        miles=41000,
        price=31500,
        image_url="https://example.com/f150.jpg",
        listing_url="https://autotrader.com/listing/2",
    ),
]

def test_generate_html_returns_string():
    assert isinstance(generate_html(SAMPLE_LISTINGS), str)

def test_generate_html_contains_listing_data():
    html = generate_html(SAMPLE_LISTINGS)
    assert "2023 Toyota Tacoma" in html
    assert "TRD Off-Road" in html
    assert "28,450" in html
    assert "$34,995" in html
    assert "https://example.com/tacoma.jpg" in html
    assert "https://cargurus.com/listing/1" in html

def test_generate_html_contains_all_sources():
    html = generate_html(SAMPLE_LISTINGS)
    assert "CarGurus" in html
    assert "AutoTrader" in html

def test_generate_html_contains_sort_controls():
    html = generate_html(SAMPLE_LISTINGS)
    assert "sort" in html.lower()
    assert "price" in html.lower()

def test_generate_html_shows_result_count():
    html = generate_html(SAMPLE_LISTINGS)
    assert "2 listings found" in html

def test_generate_html_empty_listings():
    html = generate_html([])
    assert "0 listings found" in html
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_html_generator.py -v
```

Expected: `ImportError: No module named 'html_generator'`

- [ ] **Step 3: Implement html_generator.py**

```python
import os
import webbrowser
from listing import Listing


def generate_html(listings: list[Listing]) -> str:
    sources = sorted(set(l.source for l in listings))
    cards_html = "\n".join(_card(l) for l in listings)
    filter_buttons = "\n".join(
        f'<button class="filter-btn active" data-source="{s}" onclick="toggleSource(this)">{s}</button>'
        for s in sources
    )
    count = len(listings)
    count_text = f'{count} listing{"s" if count != 1 else ""} found'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Used Car Search Results</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #f5f5f5; color: #222; }}
  header {{ background: #1a1a2e; color: white; padding: 1.5rem 2rem; }}
  header h1 {{ font-size: 1.4rem; font-weight: 600; }}
  header p {{ font-size: 0.9rem; opacity: 0.7; margin-top: 0.25rem; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 0.75rem; align-items: center; padding: 1rem 2rem; background: white; border-bottom: 1px solid #e0e0e0; }}
  .controls label {{ font-size: 0.85rem; font-weight: 600; color: #555; }}
  select {{ padding: 0.4rem 0.75rem; border: 1px solid #ccc; border-radius: 6px; font-size: 0.85rem; cursor: pointer; background: white; }}
  .filter-btn {{ padding: 0.4rem 0.75rem; border: 1px solid #1a1a2e; border-radius: 6px; font-size: 0.85rem; cursor: pointer; background: #1a1a2e; color: white; }}
  .filter-btn.inactive {{ background: white; color: #555; border-color: #ccc; }}
  .grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.25rem; padding: 1.5rem 2rem; }}
  @media (max-width: 900px) {{ .grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  @media (max-width: 560px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  .card {{ background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,0.1); display: flex; flex-direction: column; }}
  .card img {{ width: 100%; height: 200px; object-fit: cover; background: #eee; }}
  .card-body {{ padding: 1rem; flex: 1; display: flex; flex-direction: column; gap: 0.4rem; }}
  .card-title {{ font-weight: 700; font-size: 1rem; }}
  .card-trim {{ font-size: 0.85rem; color: #555; }}
  .card-stats {{ font-size: 0.85rem; color: #444; margin-top: 0.25rem; }}
  .card-price {{ font-size: 1.15rem; font-weight: 700; color: #1a1a2e; margin-top: auto; padding-top: 0.5rem; }}
  .card-footer {{ display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 1rem; border-top: 1px solid #f0f0f0; }}
  .source-badge {{ font-size: 0.75rem; background: #f0f0f0; padding: 0.2rem 0.5rem; border-radius: 4px; color: #555; }}
  .view-link {{ font-size: 0.82rem; font-weight: 600; color: #1a1a2e; text-decoration: none; }}
  .view-link:hover {{ text-decoration: underline; }}
  .hidden {{ display: none !important; }}
</style>
</head>
<body>
<header>
  <h1>Used Car Search Results</h1>
  <p id="count">{count_text}</p>
</header>
<div class="controls">
  <label>Sort:</label>
  <select onchange="sortCards(this.value)">
    <option value="price-asc">Price: Low to High</option>
    <option value="year-desc">Year: Newest First</option>
    <option value="miles-asc">Mileage: Low to High</option>
  </select>
  <label>Filter:</label>
  {filter_buttons}
</div>
<div class="grid" id="grid">
{cards_html}
</div>
<script>
  function sortCards(mode) {{
    const grid = document.getElementById('grid');
    const cards = Array.from(grid.querySelectorAll('.card:not(.hidden)'));
    cards.sort((a, b) => {{
      if (mode === 'price-asc') return +a.dataset.price - +b.dataset.price;
      if (mode === 'year-desc') return +b.dataset.year - +a.dataset.year;
      if (mode === 'miles-asc') return +a.dataset.miles - +b.dataset.miles;
      return 0;
    }});
    cards.forEach(c => grid.appendChild(c));
  }}
  function toggleSource(btn) {{
    btn.classList.toggle('inactive');
    const source = btn.dataset.source;
    document.querySelectorAll('.card').forEach(c => {{
      if (c.dataset.source === source) c.classList.toggle('hidden');
    }});
    updateCount();
  }}
  function updateCount() {{
    const visible = document.querySelectorAll('.card:not(.hidden)').length;
    document.getElementById('count').textContent =
      visible + ' listing' + (visible !== 1 ? 's' : '') + ' found';
  }}
</script>
</body>
</html>"""


def save_and_open(listings: list[Listing], path: str = "results.html") -> None:
    html = generate_html(listings)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    webbrowser.open(f"file://{os.path.abspath(path)}")


def _card(l: Listing) -> str:
    return (
        f'<div class="card" data-source="{l.source}" data-price="{l.price}"'
        f' data-year="{l.year}" data-miles="{l.miles}">\n'
        f'  <img src="{l.image_url}" alt="{l.year} {l.make} {l.model}"'
        f' onerror="this.style.background=\'#ddd\'">\n'
        f'  <div class="card-body">\n'
        f'    <div class="card-title">{l.year} {l.make} {l.model}</div>\n'
        f'    <div class="card-trim">{l.trim}</div>\n'
        f'    <div class="card-stats">{l.miles:,} mi</div>\n'
        f'    <div class="card-price">${l.price:,}</div>\n'
        f'  </div>\n'
        f'  <div class="card-footer">\n'
        f'    <span class="source-badge">{l.source}</span>\n'
        f'    <a class="view-link" href="{l.listing_url}" target="_blank">View Listing →</a>\n'
        f'  </div>\n'
        f'</div>'
    )
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_html_generator.py -v
```

Expected: all `PASSED`

- [ ] **Step 5: Commit**

```bash
git add html_generator.py tests/test_html_generator.py
git commit -m "feat: implement HTML generator with sort, filter, and auto-open"
```

---

## Task 4: CarGurus scraper

**Files:**
- Create: `scrapers/cargurus.py`
- Create: `tests/test_scrapers.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_scrapers.py
def test_cargurus_url():
    from scrapers.cargurus import SEARCH_URL
    assert "23456" in SEARCH_URL
    assert "36000" in SEARCH_URL
    assert "50000" in SEARCH_URL
    assert "2022" in SEARCH_URL
    assert "PICKUP" in SEARCH_URL or "TRUCK" in SEARCH_URL or "truck" in SEARCH_URL
    assert "SUV" in SEARCH_URL or "suv" in SEARCH_URL
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_scrapers.py::test_cargurus_url -v
```

Expected: `ImportError`

- [ ] **Step 3: Implement scrapers/cargurus.py**

The selector constants at the top are best guesses — Step 9 covers verifying them against the live site.

```python
from playwright.sync_api import Browser
from listing import Listing

SEARCH_URL = (
    "https://www.cargurus.com/Cars/new/nl_sel_d_listings.action"
    "?zip=23456&distance=100&bodyTypeGroup=PICKUP%2CSUV"
    "&minYear=2022&maxPrice=36000&maxMileage=50000"
    "&sortType=PRICE&sortDir=ASC"
)

_CARD = "[data-testid='listing-card'], .cg-dealsList-item, [class*='CarBlade']"
_TITLE = "[data-testid='listing-title'], .listing-title, h4"
_PRICE = "[data-testid='listing-price'], .price, [class*='price']"
_MILES = "[data-testid='listing-mileage'], .mileage, [class*='mileage']"
_IMAGE = "img"
_LINK = "a[href]"


def scrape(browser: Browser) -> list[Listing]:
    page = browser.new_page()
    try:
        page.goto(SEARCH_URL, wait_until="networkidle", timeout=30000)
        cards = page.query_selector_all(_CARD)
        if not cards:
            print("[WARNING] CarGurus: 0 cards found — selectors may need updating")
            return []
        listings = []
        for card in cards:
            try:
                l = _parse_card(card)
                if l:
                    listings.append(l)
            except Exception:
                continue
        return listings
    except Exception as e:
        print(f"[WARNING] CarGurus scraper failed: {e}")
        return []
    finally:
        page.close()


def _parse_card(card) -> Listing | None:
    title_el = card.query_selector(_TITLE)
    price_el = card.query_selector(_PRICE)
    miles_el = card.query_selector(_MILES)
    img_el = card.query_selector(_IMAGE)
    link_el = card.query_selector(_LINK)

    if not all([title_el, price_el]):
        return None

    raw_title = title_el.inner_text().strip()
    parts = raw_title.split(" ", 3)
    year = int(parts[0]) if parts and parts[0].isdigit() else 0
    make = parts[1] if len(parts) > 1 else ""
    model = parts[2] if len(parts) > 2 else ""
    trim = parts[3] if len(parts) > 3 else ""

    raw_price = price_el.inner_text().strip()
    price = int("".join(c for c in raw_price if c.isdigit()))

    miles = 0
    if miles_el:
        raw = miles_el.inner_text().strip()
        digits = "".join(c for c in raw if c.isdigit())
        miles = int(digits) if digits else 0

    image_url = img_el.get_attribute("src") or "" if img_el else ""
    href = link_el.get_attribute("href") or "" if link_el else ""
    listing_url = href if href.startswith("http") else f"https://www.cargurus.com{href}"

    return Listing(
        source="CarGurus",
        year=year, make=make, model=model, trim=trim,
        miles=miles, price=price,
        image_url=image_url, listing_url=listing_url,
    )
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_scrapers.py::test_cargurus_url -v
```

Expected: `PASSED`

- [ ] **Step 5: Commit**

```bash
git add scrapers/cargurus.py tests/test_scrapers.py
git commit -m "feat: add CarGurus scraper"
```

---

## Task 5: Cars.com scraper

**Files:**
- Create: `scrapers/cars_com.py`
- Modify: `tests/test_scrapers.py`

- [ ] **Step 1: Add failing test**

Append to `tests/test_scrapers.py`:

```python
def test_cars_com_url():
    from scrapers.cars_com import SEARCH_URL
    assert "23456" in SEARCH_URL
    assert "36000" in SEARCH_URL
    assert "50000" in SEARCH_URL
    assert "2022" in SEARCH_URL
    assert "suv" in SEARCH_URL or "SUV" in SEARCH_URL
    assert "truck" in SEARCH_URL or "TRUCK" in SEARCH_URL
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_scrapers.py::test_cars_com_url -v
```

Expected: `ImportError`

- [ ] **Step 3: Implement scrapers/cars_com.py**

```python
from playwright.sync_api import Browser
from listing import Listing

SEARCH_URL = (
    "https://www.cars.com/shopping/results/"
    "?stock_type=used"
    "&list_price_max=36000"
    "&maximum_distance=100"
    "&zip=23456"
    "&year_min=2022"
    "&maximum_mileage=50000"
    "&body_style_slugs[]=suv"
    "&body_style_slugs[]=truck"
    "&sort=price_asc"
)

_CARD = "div.vehicle-card, article.vehicle-card"
_TITLE = ".vehicle-card-main-title, h2.title"
_PRICE = ".primary-price, .price-value"
_MILES = ".mileage"
_IMAGE = "img.vehicle-image, img"
_LINK = "a[href*='/vehicledetail/'], a.vehicle-card-visited-tracking-link"


def scrape(browser: Browser) -> list[Listing]:
    page = browser.new_page()
    try:
        page.goto(SEARCH_URL, wait_until="networkidle", timeout=30000)
        cards = page.query_selector_all(_CARD)
        if not cards:
            print("[WARNING] Cars.com: 0 cards found — selectors may need updating")
            return []
        listings = []
        for card in cards:
            try:
                l = _parse_card(card)
                if l:
                    listings.append(l)
            except Exception:
                continue
        return listings
    except Exception as e:
        print(f"[WARNING] Cars.com scraper failed: {e}")
        return []
    finally:
        page.close()


def _parse_card(card) -> Listing | None:
    title_el = card.query_selector(_TITLE)
    price_el = card.query_selector(_PRICE)
    miles_el = card.query_selector(_MILES)
    img_el = card.query_selector(_IMAGE)
    link_el = card.query_selector(_LINK)

    if not all([title_el, price_el]):
        return None

    raw_title = title_el.inner_text().strip()
    parts = raw_title.split(" ", 3)
    year = int(parts[0]) if parts and parts[0].isdigit() else 0
    make = parts[1] if len(parts) > 1 else ""
    model = parts[2] if len(parts) > 2 else ""
    trim = parts[3] if len(parts) > 3 else ""

    raw_price = price_el.inner_text().strip()
    price = int("".join(c for c in raw_price if c.isdigit()))

    miles = 0
    if miles_el:
        raw = miles_el.inner_text().strip()
        digits = "".join(c for c in raw if c.isdigit())
        miles = int(digits) if digits else 0

    image_url = img_el.get_attribute("src") or "" if img_el else ""
    href = link_el.get_attribute("href") or "" if link_el else ""
    listing_url = href if href.startswith("http") else f"https://www.cars.com{href}"

    return Listing(
        source="Cars.com",
        year=year, make=make, model=model, trim=trim,
        miles=miles, price=price,
        image_url=image_url, listing_url=listing_url,
    )
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_scrapers.py::test_cars_com_url -v
```

Expected: `PASSED`

- [ ] **Step 5: Commit**

```bash
git add scrapers/cars_com.py tests/test_scrapers.py
git commit -m "feat: add Cars.com scraper"
```

---

## Task 6: CarMax scraper

**Files:**
- Create: `scrapers/carmax.py`
- Modify: `tests/test_scrapers.py`

- [ ] **Step 1: Add failing test**

Append to `tests/test_scrapers.py`:

```python
def test_carmax_url():
    from scrapers.carmax import SEARCH_URL
    assert "23456" in SEARCH_URL
    assert "36000" in SEARCH_URL
    assert "50000" in SEARCH_URL
    assert "2022" in SEARCH_URL
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_scrapers.py::test_carmax_url -v
```

Expected: `ImportError`

- [ ] **Step 3: Implement scrapers/carmax.py**

```python
from playwright.sync_api import Browser
from listing import Listing

SEARCH_URL = (
    "https://www.carmax.com/cars"
    "?zip=23456"
    "&radius=100"
    "&year-min=2022"
    "&price-max=36000"
    "&miles-max=50000"
    "&body=suv%2Ctruck"
    "&sort=price-asc"
)

_CARD = ".car-tile, [data-qa='car-tile'], article.car-tile"
_TITLE = ".car-tile--title, [data-qa='car-tile-title'], h2"
_PRICE = ".car-tile--price, [data-qa='car-tile-price'], [class*='price']"
_MILES = ".car-tile--mileage, [data-qa='car-tile-mileage'], [class*='mileage']"
_IMAGE = "img"
_LINK = "a[href*='/car/']"


def scrape(browser: Browser) -> list[Listing]:
    page = browser.new_page()
    try:
        page.goto(SEARCH_URL, wait_until="networkidle", timeout=30000)
        page.wait_for_selector(_CARD, timeout=10000)
        cards = page.query_selector_all(_CARD)
        if not cards:
            print("[WARNING] CarMax: 0 cards found — selectors may need updating")
            return []
        listings = []
        for card in cards:
            try:
                l = _parse_card(card)
                if l:
                    listings.append(l)
            except Exception:
                continue
        return listings
    except Exception as e:
        print(f"[WARNING] CarMax scraper failed: {e}")
        return []
    finally:
        page.close()


def _parse_card(card) -> Listing | None:
    title_el = card.query_selector(_TITLE)
    price_el = card.query_selector(_PRICE)
    miles_el = card.query_selector(_MILES)
    img_el = card.query_selector(_IMAGE)
    link_el = card.query_selector(_LINK)

    if not all([title_el, price_el]):
        return None

    raw_title = title_el.inner_text().strip()
    parts = raw_title.split(" ", 3)
    year = int(parts[0]) if parts and parts[0].isdigit() else 0
    make = parts[1] if len(parts) > 1 else ""
    model = parts[2] if len(parts) > 2 else ""
    trim = parts[3] if len(parts) > 3 else ""

    raw_price = price_el.inner_text().strip()
    price = int("".join(c for c in raw_price if c.isdigit()))

    miles = 0
    if miles_el:
        raw = miles_el.inner_text().strip()
        digits = "".join(c for c in raw if c.isdigit())
        miles = int(digits) if digits else 0

    image_url = img_el.get_attribute("src") or "" if img_el else ""
    href = link_el.get_attribute("href") or "" if link_el else ""
    listing_url = href if href.startswith("http") else f"https://www.carmax.com{href}"

    return Listing(
        source="CarMax",
        year=year, make=make, model=model, trim=trim,
        miles=miles, price=price,
        image_url=image_url, listing_url=listing_url,
    )
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_scrapers.py::test_carmax_url -v
```

Expected: `PASSED`

- [ ] **Step 5: Commit**

```bash
git add scrapers/carmax.py tests/test_scrapers.py
git commit -m "feat: add CarMax scraper"
```

---

## Task 7: AutoTrader scraper

**Files:**
- Create: `scrapers/autotrader.py`
- Modify: `tests/test_scrapers.py`

- [ ] **Step 1: Add failing test**

Append to `tests/test_scrapers.py`:

```python
def test_autotrader_url():
    from scrapers.autotrader import SEARCH_URL
    assert "23456" in SEARCH_URL
    assert "36000" in SEARCH_URL
    assert "50000" in SEARCH_URL
    assert "2022" in SEARCH_URL
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_scrapers.py::test_autotrader_url -v
```

Expected: `ImportError`

- [ ] **Step 3: Implement scrapers/autotrader.py**

```python
from playwright.sync_api import Browser
from listing import Listing

SEARCH_URL = (
    "https://www.autotrader.com/cars-for-sale/used-cars"
    "?zip=23456"
    "&searchRadius=100"
    "&startYear=2022"
    "&maxPrice=36000"
    "&maxMileage=50000"
    "&vehicleStyleCode=TRUCK%2CSUV"
    "&sortBy=priceASC"
)

_CARD = "[data-cmp='tileItem'], .inventory-listing, [class*='ListingTile']"
_TITLE = "[data-cmp='tileHeading'], h2.title, [class*='ListingTitle']"
_PRICE = "[data-cmp='tilePrice'], .first-price, [class*='ListingPrice']"
_MILES = "[data-cmp='tileMileage'], .mileage, [class*='mileage']"
_IMAGE = "img"
_LINK = "a[href*='/cars-for-sale/']"


def scrape(browser: Browser) -> list[Listing]:
    page = browser.new_page()
    try:
        page.goto(SEARCH_URL, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(2000)  # let lazy-loaded images settle
        cards = page.query_selector_all(_CARD)
        if not cards:
            print("[WARNING] AutoTrader: 0 cards found — selectors may need updating")
            return []
        listings = []
        for card in cards:
            try:
                l = _parse_card(card)
                if l:
                    listings.append(l)
            except Exception:
                continue
        return listings
    except Exception as e:
        print(f"[WARNING] AutoTrader scraper failed: {e}")
        return []
    finally:
        page.close()


def _parse_card(card) -> Listing | None:
    title_el = card.query_selector(_TITLE)
    price_el = card.query_selector(_PRICE)
    miles_el = card.query_selector(_MILES)
    img_el = card.query_selector(_IMAGE)
    link_el = card.query_selector(_LINK)

    if not all([title_el, price_el]):
        return None

    raw_title = title_el.inner_text().strip()
    parts = raw_title.split(" ", 3)
    year = int(parts[0]) if parts and parts[0].isdigit() else 0
    make = parts[1] if len(parts) > 1 else ""
    model = parts[2] if len(parts) > 2 else ""
    trim = parts[3] if len(parts) > 3 else ""

    raw_price = price_el.inner_text().strip()
    price = int("".join(c for c in raw_price if c.isdigit()))

    miles = 0
    if miles_el:
        raw = miles_el.inner_text().strip()
        digits = "".join(c for c in raw if c.isdigit())
        miles = int(digits) if digits else 0

    # AutoTrader lazy-loads images; check data-src as fallback
    image_url = ""
    if img_el:
        image_url = (
            img_el.get_attribute("src")
            or img_el.get_attribute("data-src")
            or ""
        )

    href = link_el.get_attribute("href") or "" if link_el else ""
    listing_url = href if href.startswith("http") else f"https://www.autotrader.com{href}"

    return Listing(
        source="AutoTrader",
        year=year, make=make, model=model, trim=trim,
        miles=miles, price=price,
        image_url=image_url, listing_url=listing_url,
    )
```

- [ ] **Step 4: Run test to verify it passes**

```bash
pytest tests/test_scrapers.py::test_autotrader_url -v
```

Expected: `PASSED`

- [ ] **Step 5: Commit**

```bash
git add scrapers/autotrader.py tests/test_scrapers.py
git commit -m "feat: add AutoTrader scraper"
```

---

## Task 8: Main entry point

**Files:**
- Create: `car_search.py`

- [ ] **Step 1: Add failing test for save_and_open**

Append to `tests/test_html_generator.py`:

```python
def test_save_and_open(tmp_path, mocker):
    mock_open = mocker.patch("webbrowser.open")
    from html_generator import save_and_open
    out = tmp_path / "results.html"
    save_and_open(SAMPLE_LISTINGS, path=str(out))
    assert out.exists()
    content = out.read_text()
    assert "2023 Toyota Tacoma" in content
    mock_open.assert_called_once()
```

- [ ] **Step 2: Run test to verify it fails**

```bash
pytest tests/test_html_generator.py::test_save_and_open -v
```

Expected: `ImportError: cannot import name 'save_and_open'`

- [ ] **Step 3: Verify save_and_open already exists in html_generator.py**

`save_and_open` was added in Task 3. Run the test — it should now pass.

```bash
pytest tests/test_html_generator.py::test_save_and_open -v
```

Expected: `PASSED`. If it fails, `save_and_open` is missing — add it to `html_generator.py`:

```python
def save_and_open(listings: list[Listing], path: str = "results.html") -> None:
    html = generate_html(listings)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    webbrowser.open(f"file://{os.path.abspath(path)}")
```

- [ ] **Step 4: Implement car_search.py**

```python
from playwright.sync_api import sync_playwright
from scrapers import cargurus, cars_com, carmax, autotrader
from html_generator import save_and_open


def main():
    all_listings = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for scraper, name in [
            (cargurus, "CarGurus"),
            (cars_com, "Cars.com"),
            (carmax, "CarMax"),
            (autotrader, "AutoTrader"),
        ]:
            print(f"Scraping {name}...")
            results = scraper.scrape(browser)
            print(f"  {len(results)} listings found")
            all_listings.extend(results)
        browser.close()

    print(f"\nTotal: {len(all_listings)} listings")
    save_and_open(all_listings)
    print("Saved results.html and opened in browser.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: Run all tests to confirm everything passes**

```bash
pytest -v
```

Expected: all `PASSED`

- [ ] **Step 6: Commit**

```bash
git add car_search.py tests/test_html_generator.py
git commit -m "feat: add main entry point"
```

---

## Task 9: Live smoke test and selector verification

**Files:** No new files — this is a live test and debug loop.

- [ ] **Step 1: Run the script**

```bash
cd /Users/rhysl/car_search
python car_search.py
```

Expected: progress lines printed for each site, `results.html` auto-opens in browser with listing cards.

- [ ] **Step 2: Fix any scraper returning 0 results**

If a site prints `0 cards found — selectors may need updating`:

1. Open that site's search URL in a regular browser (copy it from the scraper's `SEARCH_URL` constant)
2. Right-click a listing card → **Inspect**
3. Find the CSS class or data attribute that wraps each listing card
4. Update the `_CARD` constant in that scraper file to match
5. Repeat for `_TITLE`, `_PRICE`, `_MILES` if those fields are empty in the output

Re-run `python car_search.py` after each fix.

- [ ] **Step 3: Push to GitHub**

```bash
git push origin main
```
