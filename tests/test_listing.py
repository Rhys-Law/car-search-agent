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
    assert l.make == "Toyota"
    assert l.model == "Tacoma"
    assert l.trim == "TRD Off-Road"
    assert l.miles == 28450
    assert l.price == 34995
    assert l.image_url == "https://example.com/tacoma.jpg"
    assert l.listing_url == "https://cargurus.com/listing/123"
