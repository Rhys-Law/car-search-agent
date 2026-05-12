# Used Car Search Agent — Design Spec
**Date:** 2026-05-12

## Overview

A Python CLI script that scrapes four certified/dealer used car listing sites using Playwright, collects matching listings into a structured list, generates a self-contained interactive HTML results page, and auto-opens it in the user's default browser.

---

## Search Criteria (hardcoded)

| Field       | Value                          |
|-------------|-------------------------------|
| Body type   | Pickup Truck, SUV              |
| Year min    | 2022 (newer than 2021)         |
| Max price   | $36,000                        |
| Max miles   | 50,000                         |
| Zip code    | 23456 (Virginia Beach, VA)     |
| Radius      | 100 miles                      |

---

## Project Structure

```
car_search/
├── car_search.py          # entry point
├── scrapers/
│   ├── __init__.py
│   ├── cargurus.py
│   ├── cars_com.py
│   ├── carmax.py
│   └── autotrader.py
├── html_generator.py
└── requirements.txt
```

---

## Data Model

```python
@dataclass
class Listing:
    source: str       # "CarGurus", "Cars.com", "CarMax", "AutoTrader"
    year: int
    make: str
    model: str
    trim: str
    miles: int
    price: int
    image_url: str
    listing_url: str
```

---

## Pipeline

1. Launch a single headless Playwright Chromium browser instance
2. Run each site scraper sequentially:
   - Construct search URL with filters baked into query params
   - Navigate with Playwright, wait for listing cards to render
   - Extract fields via `page.query_selector_all()` using CSS selectors
   - Return `list[Listing]`; return empty list (and print warning) on failure
3. Merge all results into one list
4. Pass to `html_generator.py` → writes `results.html` in project root
5. Auto-open via `webbrowser.open("results.html")`

---

## Scraping Strategy

Each scraper follows the same interface: `scrape(browser) -> list[Listing]`.

### CarGurus
- Search URL: `https://www.cargurus.com/Cars/new/nl_sel_d_listings.action` with params for zip, distance, body type, min year, max price, max mileage
- Listing cards contain image, price, year/make/model/trim, mileage

### Cars.com
- Search URL: `https://www.cars.com/shopping/results/` with params for zip, distance, body style (suv, truck), year min, price max, mileage max
- Cards are consistently structured with all required fields

### CarMax
- Search URL: `https://www.carmax.com/cars` with params for zip, radius, year min, price max, miles max, body type
- DOM is stable; cards include thumbnail images

### AutoTrader
- Search URL: `https://www.autotrader.com/cars-for-sale/used-cars` with params for zip, radius, start year, max price, max mileage, vehicle style
- May require short wait for image lazy-load before extracting `src`

### Error handling
- If a scraper returns 0 results (bot block, CAPTCHA, site change), print a warning to terminal and continue
- No retry logic — user re-runs manually if needed
- One broken scraper does not abort the whole run

---

## HTML Output

**File:** `results.html` in project root (overwritten on each run)

**Layout:** Responsive CSS grid, 3 columns → 2 → 1 based on viewport width. Self-contained single file, no external dependencies.

**Card contents:**
- Car image (top)
- Year, Make, Model
- Trim line
- Mileage and Price
- Source badge (e.g., "CarGurus")
- "View Listing →" link (opens original URL in new tab)

**Interactivity (vanilla JS):**
- Sort bar: Price (low→high), Year (newest first), Mileage (low→high)
- Source filter buttons: toggle each source on/off
- Result count display ("47 listings found")

**Auto-open:** `webbrowser.open("results.html")` after file is written

---

## Dependencies

- `playwright` (Python package + Chromium browser)
- Python 3.10+
- No external CSS/JS frameworks

---

## Out of Scope

- Scheduling / background runs
- Deduplication across runs
- Notifications (email, SMS)
- Saving results to a database
- User-configurable search criteria (criteria are hardcoded)
