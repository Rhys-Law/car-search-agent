def test_cargurus_url():
    from scrapers.cargurus import SEARCH_URL
    assert "23456" in SEARCH_URL
    assert "36000" in SEARCH_URL
    assert "50000" in SEARCH_URL
    assert "2022" in SEARCH_URL
    assert "PICKUP" in SEARCH_URL or "TRUCK" in SEARCH_URL or "truck" in SEARCH_URL
    assert "SUV" in SEARCH_URL or "suv" in SEARCH_URL


def test_cars_com_url():
    from scrapers.cars_com import SEARCH_URL
    assert "23456" in SEARCH_URL
    assert "36000" in SEARCH_URL
    assert "50000" in SEARCH_URL
    assert "2022" in SEARCH_URL
    assert "suv" in SEARCH_URL or "SUV" in SEARCH_URL
    assert "truck" in SEARCH_URL or "TRUCK" in SEARCH_URL


def test_carmax_url():
    from scrapers.carmax import SEARCH_URL
    assert "23456" in SEARCH_URL
    assert "36000" in SEARCH_URL
    assert "50000" in SEARCH_URL
    assert "2022" in SEARCH_URL
    assert "suv" in SEARCH_URL or "SUV" in SEARCH_URL or "truck" in SEARCH_URL or "TRUCK" in SEARCH_URL


def test_autotrader_url():
    from scrapers.autotrader import SEARCH_URL
    assert "23456" in SEARCH_URL
    assert "36000" in SEARCH_URL
    assert "50000" in SEARCH_URL
    assert "2022" in SEARCH_URL
    assert "SUV" in SEARCH_URL or "suv" in SEARCH_URL
    assert "TRUCK" in SEARCH_URL or "truck" in SEARCH_URL
