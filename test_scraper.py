#!/usr/bin/env python3
"""
Test script for Property24 scraper
"""

import asyncio
import json
from scrapers.property24_scraper import Property24Scraper
from scrapers.data_storage import PropertyDataStorage


async def test_single_property():
    """Test scraping a single property"""
    print("Testing Property24 Scraper...\n")
    
    # Initialize scraper
    scraper = Property24Scraper()
    storage = PropertyDataStorage()
    
    # Test URL
    test_url = "https://www.property24.com/to-rent/waterkloof-ridge/pretoria/gauteng/3978/116226313"
    
    print(f"Scraping: {test_url}")
    print("-" * 80)
    
    await scraper.init_browser()
    
    try:
        # Scrape property
        property_data = await scraper.scrape_property(test_url)
        
        if 'error' in property_data:
            print(f"Error: {property_data['error']}")
            return
            
        # Print extracted data
        print("\nExtracted Data:")
        print(f"Property ID: {property_data.get('property_id')}")
        print(f"Listing Type: {property_data.get('listing_type')}")
        print(f"Price: R{property_data.get('price', 'N/A'):,}")
        print(f"Property Type: {property_data.get('property_type')}")
        print(f"Bedrooms: {property_data.get('bedrooms')}")
        print(f"Bathrooms: {property_data.get('bathrooms')}")
        print(f"Floor Size: {property_data.get('floor_size_sqm')} m²")
        print(f"Suburb: {property_data.get('suburb')}")
        print(f"City: {property_data.get('city')}")
        
        print("\nCosts:")
        print(f"Rates & Taxes: R{property_data.get('rates_taxes', 0):,}")
        print(f"Levy: R{property_data.get('levy', 0):,}")
        print(f"Total Monthly Costs: R{property_data.get('total_monthly_costs', 0):,}")
        
        print("\nComplex Info:")
        complex_info = property_data.get('complex_info', {})
        print(f"Complex Name: {complex_info.get('complex_name', 'Not identified')}")
        print(f"In Complex: {complex_info.get('is_in_complex', False)}")
        print(f"Complex Features: {', '.join(complex_info.get('complex_features', []))}")
        
        print("\nAdditional Info:")
        print(f"Has Security: {property_data.get('has_security', False)}")
        print(f"Pet Friendly: {property_data.get('pet_friendly', False)}")
        print(f"Furnished: {property_data.get('furnished', False)}")
        print(f"Agent: {property_data.get('agent_name')} - {property_data.get('agency_name')}")
        
        # Save to storage
        print("\n" + "-" * 80)
        print("Saving to database...")
        success = storage.save_property(property_data)
        
        if success:
            print("✓ Property saved successfully!")
            
            # Test retrieval
            retrieved = storage.get_property_by_id(property_data.get('property_id'))
            if retrieved:
                print("✓ Property retrieved from database successfully!")
            
        else:
            print("✗ Failed to save property")
            
        # Save full JSON for inspection
        with open('data/test_property.json', 'w') as f:
            json.dump(property_data, f, indent=2)
        print("\nFull property data saved to: data/test_property.json")
        
    finally:
        await scraper.close_browser()


async def test_search_results():
    """Test scraping search results"""
    print("\n\nTesting Search Results Scraping...\n")
    
    scraper = Property24Scraper()
    
    # Example search URL for Pretoria rentals
    search_url = "https://www.property24.com/to-rent/pretoria/gauteng/100"
    
    await scraper.init_browser()
    
    try:
        print(f"Fetching properties from: {search_url}")
        property_urls = await scraper.scrape_search_results(search_url, max_pages=1)
        
        print(f"\nFound {len(property_urls)} properties")
        print("\nFirst 5 URLs:")
        for i, url in enumerate(property_urls[:5], 1):
            print(f"{i}. {url}")
            
    finally:
        await scraper.close_browser()


if __name__ == "__main__":
    print("Property24 Scraper Test")
    print("=" * 80)
    
    # Run tests
    asyncio.run(test_single_property())
    # asyncio.run(test_search_results())  # Uncomment to test search results