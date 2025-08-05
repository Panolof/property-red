# Property Red - Future Ideas & Enhancements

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