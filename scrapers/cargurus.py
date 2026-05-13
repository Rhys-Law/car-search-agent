from playwright.sync_api import Browser
from listing import Listing

SEARCH_URL = (
    "https://www.cargurus.com/search"
    "?zip=23456"
    "&distance=100"
    "&minYear=2022"
    "&maxPrice=36000"
    "&maxMileage=50000"
    "&bodyTypeGroup=PICKUP%2CSUV"
    "&sortType=PRICE"
    "&sortDir=ASC"
)

# The outer tile wrapper — each is a full listing card
_CARD = "[data-testid='srp-listing-tile']"

# Sub-selectors scoped inside each card
_TITLE = "[data-cg-ft='srp-listing-blade-title']"
_PRICE = "[data-testid='srp-tile-price']"
_MILES = "[data-testid='srp-tile-mileage']"
_IMAGE = "img[data-cg-ft='srp-listing-blade-image']"
_LINK = "[data-testid='car-blade-link']"

_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


def scrape(browser: Browser) -> list[Listing]:
    ctx = browser.new_context(
        user_agent=_UA,
        viewport={"width": 1280, "height": 900},
    )
    page = ctx.new_page()
    try:
        page.goto(SEARCH_URL, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(3000)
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
            except Exception as e:
                print(f"[WARNING] CarGurus: failed to parse card: {e}")
                continue
        return listings
    except Exception as e:
        print(f"[WARNING] CarGurus scraper failed: {e}")
        return []
    finally:
        page.close()
        ctx.close()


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
    digits = "".join(c for c in raw_price if c.isdigit())
    price = int(digits) if digits else 0

    miles = 0
    if miles_el:
        raw = miles_el.inner_text().strip()
        digits_m = "".join(c for c in raw if c.isdigit())
        miles = int(digits_m) if digits_m else 0

    image_url = img_el.get_attribute("src") or "" if img_el else ""
    href = link_el.get_attribute("href") or "" if link_el else ""
    listing_url = href if href.startswith("http") else (f"https://www.cargurus.com{href}" if href else "")

    return Listing(
        source="CarGurus",
        year=year, make=make, model=model, trim=trim,
        miles=miles, price=price,
        image_url=image_url, listing_url=listing_url,
    )
