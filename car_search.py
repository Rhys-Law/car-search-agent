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
