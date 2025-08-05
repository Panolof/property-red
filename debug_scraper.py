import asyncio
from scrapers.property24_scraper import Property24Scraper

async def debug_html():
    """Save raw HTML to analyze structure"""
    scraper = Property24Scraper()
    await scraper.init_browser()
    
    try:
        page = await scraper.context.new_page()
        url = "https://www.property24.com/to-rent/waterkloof-ridge/pretoria/gauteng/3978/116226313"
        
        await page.goto(url, wait_until='networkidle')
        await page.wait_for_timeout(3000)
        
        # Save HTML
        content = await page.content()
        with open('data/debug_page.html', 'w', encoding='utf-8') as f:
            f.write(content)
        print("HTML saved to data/debug_page.html")
        
        # Try to find key elements
        print("\nSearching for key elements...")
        
        # Price
        price_selectors = [
            'span.Title_title__',
            'span[class*="price"]',
            'span[class*="Price"]',
            'h3[class*="price"]',
            '*:has-text("R 14")'
        ]
        
        for selector in price_selectors:
            try:
                elem = await page.query_selector(selector)
                if elem:
                    text = await elem.text_content()
                    print(f"Price found with '{selector}': {text}")
                    break
            except:
                pass
                
        # Bedrooms
        bedroom_selectors = [
            'span:has-text("3 Bedroom")',
            'div[class*="bedroom"]',
            'span[class*="Features"]:has-text("Bedroom")',
            '*:has-text("Bedrooms") + *'
        ]
        
        for selector in bedroom_selectors:
            try:
                elem = await page.query_selector(selector)
                if elem:
                    text = await elem.text_content()
                    print(f"Bedrooms found with '{selector}': {text}")
                    break
            except:
                pass
                
        await page.close()
        
    finally:
        await scraper.close_browser()

if __name__ == "__main__":
    asyncio.run(debug_html())