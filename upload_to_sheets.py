#!/usr/bin/env python3
"""Upload pool leads to Google Sheets with IMAGE formulas."""

import json
import subprocess
from pathlib import Path

BASE_DIR = Path("/Users/miche/Documents/Claude/Leadii/GVM/Pool Resurfacing/brisbane_scrape")
LISTINGS_FILE = BASE_DIR / "listings_clean.json"
FOLDER_ID = "1NL7oLLcf8aDtbNGeMro5ub0Rf0BDW5ie"

def create_sheet_data():
    """Prepare data for Google Sheets."""
    with open(LISTINGS_FILE) as f:
        listings = json.load(f)

    # Header row
    header = ["Listing ID", "Address", "Suburb", "Postcode", "Price", "Sold Date", "Image 1 URL", "Image 2 URL", "Photo 1", "Photo 2"]

    rows = [header]
    for i, listing in enumerate(listings):
        row_num = i + 2  # Row number in sheet (1-indexed, +1 for header)
        img1 = listing.get('images', [''])[0] or ''
        img2 = listing.get('images', ['', ''])[1] if len(listing.get('images', [])) > 1 else ''

        # IMAGE formula that references the URL columns
        img1_formula = f'=IF(G{row_num}="","",IMAGE(G{row_num}))' if img1 else ''
        img2_formula = f'=IF(H{row_num}="","",IMAGE(H{row_num}))' if img2 else ''

        row = [
            listing.get('listingId', ''),
            f"{listing.get('address', '')}, {listing.get('suburb', '')}",
            listing.get('suburb', ''),
            listing.get('postcode', ''),
            listing.get('price', ''),
            listing.get('soldDate', ''),
            img1,
            img2,
            img1_formula,
            img2_formula
        ]
        rows.append(row)

    return rows

if __name__ == "__main__":
    data = create_sheet_data()
    print(f"Prepared {len(data)-1} listings for upload")

    # Save as JSON for MCP tool
    output = {"data": data, "folder_id": FOLDER_ID}
    with open(BASE_DIR / "sheets_data.json", "w") as f:
        json.dump(output, f)

    print(f"Data saved to {BASE_DIR / 'sheets_data.json'}")
    print(f"Use Google Workspace MCP to create sheet in folder {FOLDER_ID}")
