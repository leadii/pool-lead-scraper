# Pool Lead Scraper

Scrapes sold properties with pools from realestate.com.au, uses Claude vision to identify pool images, and outputs leads ready for Google Sheets.

## What it does

1. Takes scraped listing data from Apify (`memo23/realestate-au-listings` actor)
2. Downloads property images
3. Uses Claude API to identify which images show pools
4. Outputs CSV with pool leads and image URLs

## Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set your Anthropic API key
export ANTHROPIC_API_KEY=sk-ant-...
```

## Usage

### Step 1: Get listings from Apify

Run the `memo23/realestate-au-listings` actor with a search URL like:
```
https://www.realestate.com.au/sold/in-brisbane+-+greater+region,+qld/list-1?propertyType=house&misc=pool&minPrice=1000000
```

Save the output as `listings_clean.json` in this folder.

### Step 2: Process and identify pools

```bash
python process_pools.py
```

This will:
- Download images to `images/` folder
- Use Claude to identify pool images
- Output `pool_leads_final.csv`

### Step 3 (optional): Upload to Google Sheets

```bash
python upload_to_sheets.py
```

## Output format

CSV columns:
- `listing_id` - realestate.com.au listing ID
- `address` - full address
- `suburb`, `postcode`
- `price` - sale price
- `sold_date`
- `pool_image_1`, `pool_image_2` - URLs to pool images
- `has_pool` - Yes/No

## Customising the search

Edit the Apify search URL to change:
- Location: `in-brisbane+-+greater+region,+qld`
- Property type: `propertyType=house` (use house to exclude apartments)
- Price: `minPrice=1000000`
- Features: `misc=pool`

## Tips

- Use `propertyType=house` to filter out apartments (which often have building pools not shown in photos)
- Higher price brackets ($1.5M+) tend to have more houses with visible backyard pools
- The Claude API needs to be set up with vision access
