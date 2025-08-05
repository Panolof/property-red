# Property Red - Future Ideas & Enhancements

## Automation Strategy - Simplest Deployment Options

### Recommended: GitHub Actions (Zero Infrastructure)
- **Free Tier**: 2,000 minutes/month (66 minutes/day)
- **No server needed**: Runs on GitHub's infrastructure 24/7
- **Setup**: Push code to GitHub, add `.github/workflows/scrape.yml`
- **Schedule**: Runs automatically via cron syntax
- **Storage**: Results saved as artifacts or pushed back to repo

**Example workflow:**
```yaml
name: Daily Property Scrape
on:
  schedule:
    - cron: '0 6 * * *'  # Daily at 6 AM UTC
  workflow_dispatch: # Manual trigger option

jobs:
  scrape:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      - run: |
          pip install -r requirements.txt
          playwright install chromium
      - run: python scrape_property24.py --search "property24.com/to-rent/waterkloof" --pages 5
      - uses: actions/upload-artifact@v3
        with:
          name: scraped-data
          path: data/
```

### Alternative Options

#### Option 2: Local macOS Cron (Testing Only)
- **Free**: Uses your Mac
- **Setup**: `crontab -e` in Terminal
- **Limitation**: Mac must be awake/running
- **Example**: `0 6 * * * /usr/bin/python3 /path/to/scrape_property24.py`

#### Option 3: macOS LaunchAgent (Better than Cron)
- Built-in macOS scheduler
- Runs even when Terminal closed
- Supports retry on failure
- Create plist file in `~/Library/LaunchAgents/`

### Quick Comparison

| Solution | Cost | Always Running | Setup Difficulty | Best For |
|----------|------|----------------|------------------|----------|
| **GitHub Actions** | Free (2k min/mo) | ✅ Yes | Easy | **Production** |
| macOS cron | Free | ❌ Mac must be on | Very Easy | Testing |
| LaunchAgent | Free | ❌ Mac must be on | Easy | Local automation |

### Why GitHub Actions Wins
1. **Zero infrastructure** - No server to maintain
2. **Always running** - Works even when your Mac is off
3. **Version controlled** - Automation config lives with code
4. **Free tier sufficient** - 2,000 min/month = ~66 min daily scraping
5. **Built-in secrets** - Store API keys securely
6. **Notifications** - Email alerts on failures

### Implementation Steps
1. Push code to GitHub repo
2. Add workflow file in `.github/workflows/`
3. Configure schedule and search parameters
4. Store results as artifacts or commit back to repo
5. Optional: Set up notifications for failures

## Geographic Boundary Detection & Mapping

### Core Insight
Suburb names in listings = Demarcated areas on Property24 maps. We can reverse-engineer geographic boundaries from suburb data.

### Key Opportunities

1. **Suburb-to-Map Conversion**
   - Each suburb has a defined polygon boundary on Property24
   - Extract and store these boundaries once
   - Create generalized location maps from text descriptions alone

2. **Area-based Valuation**
   - Properties with larger plots in same suburb = undervalued
   - Calculate price per sqm of land (not just floor space)

3. **Complex Boundary Identification**
   - Properties in same suburb + similar features = likely same complex
   - Geographic validation for text-based complex detection

### Implementation

```python
# Extract suburb boundaries once, use forever
suburb_boundaries = {
    'waterkloof-ridge': [(lat1,lng1), (lat2,lng2), ...],
    'centurion': [(lat1,lng1), (lat2,lng2), ...]
}

# Now any property with suburb='waterkloof-ridge' 
# automatically has approximate location
```

## Priority Enhancements

1. **Historical Price Tracking** - Properties on market too long = desperate sellers
2. **Image Clustering** - Match properties by visual similarity 
3. **Municipal Valuation Arbitrage** - Find properties below municipal values
4. **Complex Premium Calculator** - How much is 24hr security worth in rent?
5. **Listing Desperation Signals** - "urgent sale", "price reduced" = opportunity

## High-Impact Quick Wins

- **Suburb Boundary Mapping** - One-time extraction, permanent value
- **Complex Rental Benchmarks** - Compare all units in same complex
- **Agent Performance Tracking** - Which agents undervalue consistently?
- **Automated Alerts** - New listings below complex average

## Key Metrics to Track

- Days on market
- Price drops over time  
- Rental yield by complex amenities
- Price per sqm variations within suburbs
- Complex occupancy rates