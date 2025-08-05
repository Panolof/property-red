# Property Red - Quick Start Guide

## Installation

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
playwright install chromium
```

## Usage

### 1. Test Single Property
```bash
python test_scraper.py
```

### 2. Scrape Single Property
```bash
python scrape_property24.py --url "https://www.property24.com/to-rent/waterkloof-ridge/pretoria/gauteng/3978/116226313"
```

### 3. Scrape Search Results
```bash
# Scrape first 5 pages of Pretoria rentals
python scrape_property24.py --search "https://www.property24.com/to-rent/pretoria/gauteng/100" --pages 5
```

### 4. Analyze ROI
```bash
python analysis/roi_calculator.py
```

## Key Features

1. **JavaScript Rendering**: Uses Playwright to handle dynamic content
2. **Complex Identification**: Automatically identifies property complexes from descriptions
3. **True ROI Calculation**: Factors in rates, levies, and effective purchase price
4. **Data Storage**: Saves to SQLite database, CSV, and JSON
5. **Rate Limiting**: Respects server limits with configurable delays
6. **Error Handling**: Retries failed requests with exponential backoff

## Data Collected

- Property details (bedrooms, bathrooms, size)
- Pricing (purchase/rental)
- Monthly costs (rates, levies)
- Location data
- Complex identification
- Agent information
- Amenities and features
- Property images

## Output

Data is saved in multiple formats:
- `data/db/property24.db` - SQLite database
- `data/csv/` - Monthly CSV files
- `data/json/` - Individual property JSON files
- Excel reports for analysis

## Tips

1. **Rate Limiting**: Default is 2 seconds between requests. Adjust with `--rate-limit`
2. **Complex Analysis**: Properties in the same complex are automatically grouped
3. **Investment Opportunities**: The ROI calculator finds properties with high yields
4. **Effective Price**: Accounts for ongoing costs in investment calculations