#!/usr/bin/env python3
"""
Download images from scraped listings and identify pool images using Claude.
Then output to CSV ready for Google Sheets.
"""

import json
import csv
import base64
import requests
import anthropic
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

BASE_DIR = Path("/Users/miche/Documents/Claude/Leadii/GVM/Pool Resurfacing/brisbane_scrape")
LISTINGS_FILE = BASE_DIR / "listings_clean.json"
IMAGES_DIR = BASE_DIR / "images"
OUTPUT_CSV = BASE_DIR / "pool_leads_final.csv"

IMAGES_DIR.mkdir(exist_ok=True)

def download_image(url, filepath):
    """Download image from URL."""
    try:
        resp = requests.get(url, timeout=15, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)'
        })
        if resp.status_code == 200:
            with open(filepath, 'wb') as f:
                f.write(resp.content)
            return True
    except Exception as e:
        print(f"  Error downloading: {e}")
    return False

def identify_pool_images(image_paths, client):
    """Use Claude to identify which images show a pool."""
    if not image_paths:
        return []

    content = []
    valid_paths = []

    for path in image_paths[:8]:
        try:
            with open(path, "rb") as f:
                data = base64.standard_b64encode(f.read()).decode("utf-8")
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/webp",
                    "data": data
                }
            })
            valid_paths.append(path)
        except Exception as e:
            print(f"  Error reading {path}: {e}")

    if not content:
        return []

    content.append({
        "type": "text",
        "text": "These are property listing photos. Which images show a swimming pool? Reply ONLY with comma-separated image numbers (1-indexed), or 'NONE'. Example: '2, 4' or 'NONE'"
    })

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=50,
            messages=[{"role": "user", "content": content}]
        )
        result = response.content[0].text.strip().upper()

        if result == "NONE":
            return []

        pool_indices = []
        for part in result.replace(" ", "").split(","):
            try:
                idx = int(part) - 1
                if 0 <= idx < len(valid_paths):
                    pool_indices.append(idx)
            except:
                pass

        return [valid_paths[i] for i in pool_indices[:2]]
    except Exception as e:
        print(f"  Claude error: {e}")
        return []

def main():
    print("Loading listings...")
    with open(LISTINGS_FILE) as f:
        listings = json.load(f)

    print(f"Processing {len(listings)} listings...")
    client = anthropic.Anthropic()

    results = []

    for i, listing in enumerate(listings):
        lid = listing['listingId']
        addr = listing['address']
        print(f"[{i+1}/{len(listings)}] {addr}, {listing['suburb']}")

        listing_dir = IMAGES_DIR / lid
        listing_dir.mkdir(exist_ok=True)

        # Download images
        downloaded = []
        for j, url in enumerate(listing.get('images', [])[:5]):
            filepath = listing_dir / f"img_{j+1}.webp"
            if filepath.exists() or download_image(url, filepath):
                if filepath.exists():
                    downloaded.append(filepath)

        # Identify pool images
        pool_images = []
        if downloaded:
            pool_images = identify_pool_images(downloaded, client)
            print(f"  {len(downloaded)} images, {len(pool_images)} pools")
        else:
            print(f"  No images")

        # Get image URLs for pool images
        pool_urls = []
        for p in pool_images[:2]:
            idx = int(p.stem.split('_')[1]) - 1
            if idx < len(listing.get('images', [])):
                pool_urls.append(listing['images'][idx])

        results.append({
            'listing_id': lid,
            'address': f"{addr}, {listing['suburb']}",
            'suburb': listing['suburb'],
            'postcode': listing['postcode'],
            'price': listing['price'],
            'sold_date': listing.get('soldDate', ''),
            'pool_image_1': pool_urls[0] if pool_urls else '',
            'pool_image_2': pool_urls[1] if len(pool_urls) > 1 else '',
            'has_pool': 'Yes' if pool_urls else 'No'
        })

    # Write CSV
    print(f"\nWriting {len(results)} results to CSV...")
    with open(OUTPUT_CSV, 'w', newline='') as f:
        fieldnames = ['listing_id', 'address', 'suburb', 'postcode', 'price', 'sold_date', 'pool_image_1', 'pool_image_2', 'has_pool']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    pool_count = sum(1 for r in results if r['has_pool'] == 'Yes')
    print(f"\nDone! {pool_count} properties with pools identified.")
    print(f"Output: {OUTPUT_CSV}")

if __name__ == "__main__":
    main()
