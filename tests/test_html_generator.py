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

def test_generate_html_escapes_xss():
    xss_listing = Listing(
        source="CarGurus",
        year=2023,
        make="Toyota",
        model="Tacoma",
        trim='<script>alert(1)</script>',
        miles=28450,
        price=34995,
        image_url="https://example.com/tacoma.jpg",
        listing_url="https://cargurus.com/listing/1",
    )
    html = generate_html([xss_listing])
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html

def test_generate_html_rejects_javascript_urls():
    bad_listing = Listing(
        source="CarGurus",
        year=2023,
        make="Toyota",
        model="Tacoma",
        trim="XLE",
        miles=28450,
        price=34995,
        image_url="https://example.com/tacoma.jpg",
        listing_url="javascript:alert(1)",
    )
    html = generate_html([bad_listing])
    assert 'href="javascript:' not in html
    assert 'href="#"' in html

def test_save_and_open(tmp_path, mocker):
    mock_open = mocker.patch("webbrowser.open")
    from html_generator import save_and_open
    out = tmp_path / "results.html"
    save_and_open(SAMPLE_LISTINGS, path=str(out))
    assert out.exists()
    content = out.read_text()
    assert "2023 Toyota Tacoma" in content
    mock_open.assert_called_once()
