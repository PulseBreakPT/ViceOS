"""Reviewed list and BuckMe Gold prices for the eight app garages."""

PRICE_SOURCE = {
    "name": "GTAFinder · Regular and BuckMe Gold garage prices",
    "url": "https://www.gtafinder.com/gta-6/guides/garages",
}

PRICES = {
    "garage-002": ("Mitchel Auto Center", 5000, 4000),
    "garage-003": ("7th Avenue Garage", 15000, 12000),
    "garage-004": ("Vela Rota Drive Garage", 30000, 24000),
    "garage-005": ("Persistence Road Garage", 9500, 7600),
    "garage-006": ("Wyatt Motors", 27000, 21600),
    "garage-007": ("Bonita Court Garage", 42500, 34000),
    "garage-008": ("Atlantic Court Garage", 50000, 40000),
    "garage-009": ("Store n’ Bolt", 21000, 16800),
}


def reviewed_price(new_id, kind, name, description):
    row = PRICES.get(new_id)
    if not row or kind != "safehouse" or row[0] != name:
        return None
    _, regular, gold = row
    if description != f"Price: ${gold:,}; Parking spots: 1":
        return None
    return f"${regular:,} list price · ${gold:,} with BuckMe Gold · 1 parking spot"
