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
