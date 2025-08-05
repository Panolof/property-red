import asyncio
import json
import re
from typing import Dict, List, Optional
from urllib.parse import urljoin
from datetime import datetime

from playwright.async_api import async_playwright, Page
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential


class Property24ScraperV2:
    def __init__(self):
        self.base_url = "https://www.property24.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
    async def init_browser(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=True,
            args=['--disable-blink-features=AutomationControlled']
        )
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent=self.headers['User-Agent']
        )
        
    async def close_browser(self):
        await self.context.close()
        await self.browser.close()
        await self.playwright.stop()
        
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def scrape_property(self, url: str) -> Dict:
        page = await self.context.new_page()
        
        try:
            await page.goto(url, wait_until='networkidle')
            await page.wait_for_timeout(2000)
            
            content = await page.content()
            soup = BeautifulSoup(content, 'lxml')
            
            # Extract structured data
            property_data = self._extract_structured_data(soup, url)
            
            # Extract additional details from HTML
            property_data.update(self._extract_html_details(soup))
            
            # Extract images
            property_data['images'] = await self._extract_images(page)
            
            return property_data
            
        except Exception as e:
            print(f"Error scraping {url}: {str(e)}")
            return {'url': url, 'error': str(e)}
            
        finally:
            await page.close()
            
    def _extract_structured_data(self, soup: BeautifulSoup, url: str) -> Dict:
        """Extract JSON-LD structured data"""
        data = {
            'url': url,
            'scraped_at': datetime.now().isoformat(),
            'property_id': self._extract_property_id(url)
        }
        
        # Find JSON-LD script
        json_ld_script = soup.find('script', type='application/ld+json')
        if not json_ld_script:
            return data
            
        try:
            json_data = json.loads(json_ld_script.string)
            
            # Navigate through the graph structure
            if '@graph' in json_data:
                for item in json_data['@graph']:
                    if item.get('@type') == 'RealEstateListing':
                        # Extract listing data
                        data['listing_type'] = 'rental' if '/to-rent/' in url else 'sale'
                        
                        # Property details from 'about' section
                        about = item.get('about', {})
                        data['property_type'] = about.get('@type', '').lower()
                        data['bedrooms'] = about.get('numberOfBedrooms')
                        data['bathrooms'] = about.get('numberOfBathroomsTotal')
                        
                        # Floor size
                        floor_size = about.get('floorSize', {})
                        data['floor_size_sqm'] = floor_size.get('value')
                        
                        # Pets allowed
                        data['pets_allowed'] = about.get('petsAllowed', False)
                        
                        # Address
                        address = about.get('address', {})
                        data['suburb'] = address.get('addressLocality')
                        data['province'] = address.get('addressRegion')
                        data['city'] = self._extract_city_from_breadcrumb(item)
                        
                        # Price from offers
                        offers = item.get('offers', {})
                        price_spec = offers.get('priceSpecification', {})
                        data['price'] = int(price_spec.get('price', 0))
                        data['price_display'] = f"R {data['price']:,}"
                        
                        # Agent info
                        offered_by = offers.get('offeredBy', {})
                        data['agent_name'] = offered_by.get('name')
                        
                        agency = offered_by.get('worksFor', {})
                        data['agency_name'] = agency.get('name')
                        
                        # Description
                        data['description'] = item.get('description', '')
                        
                        break
                        
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON-LD: {e}")
            
        return data
        
    def _extract_html_details(self, soup: BeautifulSoup) -> Dict:
        """Extract additional details not in structured data"""
        details = {}
        
        # Find property overview section
        overview_section = soup.find(text=re.compile('Property Overview'))
        if overview_section:
            overview_table = overview_section.find_parent('div').find_next_sibling('div')
            if overview_table:
                rows = overview_table.find_all(['div', 'tr'])
                for row in rows:
                    cells = row.find_all(['span', 'td', 'div'])
                    if len(cells) >= 2:
                        key = cells[0].text.strip().lower()
                        value = cells[1].text.strip()
                        
                        if 'occupation date' in key or 'available' in key:
                            details['available_date'] = value
                        elif 'lease period' in key:
                            details['lease_period_months'] = self._extract_number(value)
                        elif 'erf size' in key:
                            details['erf_size_sqm'] = self._extract_number(value)
                        elif 'furnished' in key:
                            details['furnished'] = value.lower() != 'no'
                            
        # Extract rates and levies
        details.update(self._extract_costs(soup))
        
        # Extract complex name
        details['complex_info'] = self._extract_complex_info(soup)
        
        # Extract amenities
        details.update(self._extract_amenities(soup))
        
        return details
        
    def _extract_costs(self, soup: BeautifulSoup) -> Dict:
        """Extract rates and levies"""
        costs = {}
        
        # Look for costs in various formats
        cost_patterns = [
            (r'rates.*?R\s*(\d+(?:[\s,]\d+)*)', 'rates_taxes'),
            (r'levy.*?R\s*(\d+(?:[\s,]\d+)*)', 'levy'),
            (r'levies.*?R\s*(\d+(?:[\s,]\d+)*)', 'levy'),
        ]
        
        text = soup.get_text()
        for pattern, key in cost_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount = re.sub(r'[^\d]', '', match.group(1))
                costs[key] = int(amount)
                
        # Calculate total monthly costs
        if 'rates_taxes' in costs or 'levy' in costs:
            costs['total_monthly_costs'] = costs.get('rates_taxes', 0) + costs.get('levy', 0)
            
        return costs
        
    def _extract_complex_info(self, soup: BeautifulSoup) -> Dict:
        """Extract complex name and details"""
        complex_info = {
            'complex_name': None,
            'complex_name_source': None,
            'is_in_complex': False,
            'complex_features': []
        }
        
        # Get full text
        text = soup.get_text()
        
        # Patterns to find complex names
        patterns = [
            r'(?:located in|situated in)\s+([A-Z][A-Za-z0-9\s&\-]+?)\s*(?:complex|estate|development)',
            r'([A-Z][A-Za-z0-9\s&\-]+?)\s*(?:Complex|Estate|Development)',
            r'in\s+the\s+([A-Z][A-Za-z0-9\s&\-]+?)\s*(?:complex|estate)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                complex_name = match.group(1).strip()
                # Clean up the name
                complex_name = re.sub(r'\s+', ' ', complex_name)
                if len(complex_name) > 3 and complex_name.lower() not in ['the', 'this', 'these']:
                    complex_info['complex_name'] = complex_name
                    complex_info['complex_name_source'] = 'description'
                    complex_info['is_in_complex'] = True
                    break
                    
        # Extract complex features
        feature_keywords = {
            '24hr_security': r'24[\s\-]*hour\s+security',
            'pool': r'(?:swimming\s+)?pool',
            'gym': r'gym(?:nasium)?',
            'clubhouse': r'club\s*house',
            'gated': r'gated|boom|access\s+control',
            'tennis': r'tennis\s+court',
            'playground': r'play\s*ground|jungle\s*gym',
            'braai': r'braai|bbq',
            'fiber': r'fi[b]re\s+internet|fibre',
        }
        
        for feature, pattern in feature_keywords.items():
            if re.search(pattern, text, re.IGNORECASE):
                complex_info['complex_features'].append(feature)
                
        return complex_info
        
    def _extract_amenities(self, soup: BeautifulSoup) -> Dict:
        """Extract property amenities"""
        amenities = {
            'amenities': [],
            'security_features': [],
            'outdoor_features': []
        }
        
        # Find features section
        features_section = soup.find(text=re.compile('Features|Amenities'))
        if features_section:
            features_container = features_section.find_parent('div')
            if features_container:
                feature_items = features_container.find_all(['li', 'span', 'div'])
                
                for item in feature_items:
                    text = item.text.strip()
                    if len(text) > 2:
                        # Categorize
                        if any(word in text.lower() for word in ['security', 'alarm', 'guard']):
                            amenities['security_features'].append(text)
                        elif any(word in text.lower() for word in ['garden', 'pool', 'braai', 'patio']):
                            amenities['outdoor_features'].append(text)
                        else:
                            amenities['amenities'].append(text)
                            
        return amenities
        
    async def _extract_images(self, page: Page) -> List[str]:
        """Extract property images"""
        images = []
        try:
            # Wait for images to load
            await page.wait_for_selector('img[src*="images.prop24.com"]', timeout=5000)
            
            # Get all property images
            image_elements = await page.query_selector_all('img[src*="images.prop24.com"]')
            
            for img in image_elements[:15]:  # Limit to 15 images
                src = await img.get_attribute('src')
                if src and 'prop24.com' in src and '/Ensure' in src:
                    # Get high-res version
                    high_res = src.replace('/Ensure', '/Ensure960x540')
                    images.append(high_res)
                    
        except Exception as e:
            print(f"Error extracting images: {e}")
            
        return images
        
    def _extract_property_id(self, url: str) -> Optional[str]:
        """Extract property ID from URL"""
        match = re.search(r'/(\d+)(?:\?|$)', url)
        return match.group(1) if match else None
        
    def _extract_city_from_breadcrumb(self, listing_data: Dict) -> Optional[str]:
        """Extract city from breadcrumb data"""
        breadcrumb = listing_data.get('breadcrumb', {})
        items = breadcrumb.get('itemListElement', [])
        
        # City is usually position 3
        for item in items:
            if item.get('position') == 3:
                return item.get('name')
                
        return None
        
    def _extract_number(self, text: str) -> Optional[int]:
        """Extract first number from text"""
        match = re.search(r'\d+', text)
        return int(match.group()) if match else None


async def test_new_scraper():
    """Test the updated scraper"""
    scraper = Property24ScraperV2()
    await scraper.init_browser()
    
    try:
        url = "https://www.property24.com/to-rent/waterkloof-ridge/pretoria/gauteng/3978/116226313"
        print(f"Testing new scraper on: {url}\n")
        
        data = await scraper.scrape_property(url)
        
        # Display key fields
        print("Extracted Data:")
        print(f"Property ID: {data.get('property_id')}")
        print(f"Price: R{data.get('price', 0):,}")
        print(f"Bedrooms: {data.get('bedrooms')}")
        print(f"Bathrooms: {data.get('bathrooms')}")
        print(f"Floor Size: {data.get('floor_size_sqm')} m²")
        print(f"Suburb: {data.get('suburb')}")
        print(f"City: {data.get('city')}")
        print(f"Province: {data.get('province')}")
        print(f"\nCosts:")
        print(f"Rates & Taxes: R{data.get('rates_taxes', 0):,}")
        print(f"Levy: R{data.get('levy', 0):,}")
        print(f"\nComplex: {data.get('complex_info', {}).get('complex_name')}")
        print(f"Complex Features: {', '.join(data.get('complex_info', {}).get('complex_features', []))}")
        print(f"\nImages found: {len(data.get('images', []))}")
        
        # Save full data
        with open('data/test_v2.json', 'w') as f:
            json.dump(data, f, indent=2)
        print("\nFull data saved to data/test_v2.json")
        
    finally:
        await scraper.close_browser()
        

if __name__ == "__main__":
    asyncio.run(test_new_scraper())