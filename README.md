# Property Red - South African Property Market Analytics

## Overview

Property Red is a data-driven property investment analysis tool for the South African market. It addresses a significant gap in the local property market where major players like Growth Point and Atterbury aren't leveraging data analytics for residential property investments.

## The Opportunity

The South African property market operates largely on manual processes and word-of-mouth trends. While international markets have tools like AirDNA for short-term rentals, South Africa lacks sophisticated data analysis for residential property investments. This creates an opportunity for:

- **Data-driven portfolio optimization**: Identify undervalued properties and promising areas
- **Complex-level benchmarking**: Compare properties within the same development to find outliers
- **True ROI calculations**: Factor in rates, levies, and actual rental yields - not just purchase price
- **Information arbitrage**: Aggregate fragmented data that agents deliberately obscure

## Key Innovation

Our approach solves several problems unique to the SA market:

1. **Complex Identification**: Many agents hide which complex a property belongs to. We use image recognition and description analysis to cluster properties from the same development.

2. **Complete Cost Analysis**: Most buyers only consider purchase price and bond payments. We factor in:
   - Monthly rates and taxes
   - Levies (body corporate fees)
   - Effective purchase price (e.g., R1.35m property with high levies = R1.7m effective cost)
   
3. **Rental Yield Accuracy**: Match rental listings to sales listings in the same complex to determine realistic rental income.

## Data Sources

Primary source: Property24 (property24.com)
- Provides suburb-level geolocation
- Lists both sales and rental properties
- Sometimes includes rates/levies data

Secondary sources (planned):
- Private Property
- Gumtree rentals
- Estate agent websites

## Technical Approach

The project uses web scraping with JavaScript rendering capabilities to extract:
- Purchase prices
- Rental prices  
- Square meters
- Bedrooms/bathrooms
- Rates and levies
- Property descriptions
- Images (for complex identification)
- Suburb/area data

## Installation

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

## Project Structure

```
property-red/
├── scrapers/           # Web scraping modules
├── data/              # Scraped data storage
├── analysis/          # Data analysis and ROI calculations
├── models/            # ML models for complex identification
└── utils/             # Helper functions
```

## Why This Matters

A 2% difference in actual yield compounds massively over time. While big investment firms focus on R100m+ commercial deals, there's a "missing middle" opportunity in residential portfolios. Our granular approach turns property investing into quantitative trading - finding mispriced assets based on incomplete market information.

The fact that agents actively obscure information (complex names, exact addresses) actually helps us - most buyers literally cannot do this analysis even if they wanted to.