import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from bs4 import BeautifulSoup, Tag


class Property24DataExtractor:
    def __init__(self):
        self.complex_keywords = [
            'complex', 'estate', 'development', 'park', 'village', 
            'gardens', 'heights', 'court', 'mews', 'villas'
        ]
        
    def extract_all_data(self, soup: BeautifulSoup, url: str) -> Dict:
        """Extract all available data from a Property24 listing page"""
        data = {
            'url': url,
            'scraped_at': datetime.now().isoformat(),
            'listing_type': self._determine_listing_type(url),
            'property_id': self._extract_property_id(url)
        }
        
        # Core property details
        data.update(self._extract_price_info(soup))
        data.update(self._extract_property_features(soup))
        data.update(self._extract_location_info(soup))
        data.update(self._extract_costs_info(soup))
        
        # Additional details
        data.update(self._extract_description_info(soup))
        data.update(self._extract_agent_info(soup))
        data.update(self._extract_listing_details(soup))
        data.update(self._extract_amenities(soup))
        
        # Complex identification
        data['complex_info'] = self._identify_complex(data)
        
        return data
        
    def _determine_listing_type(self, url: str) -> str:
        if '/to-rent/' in url:
            return 'rental'
        elif '/for-sale/' in url:
            return 'sale'
        else:
            return 'unknown'
            
    def _extract_property_id(self, url: str) -> Optional[str]:
        match = re.search(r'/(\d+)(?:\?|$)', url)
        return match.group(1) if match else None
        
    def _extract_price_info(self, soup: BeautifulSoup) -> Dict:
        price_data = {}
        
        # Main price
        price_elem = soup.find('span', {'class': re.compile(r'Title_title__|price')})
        if price_elem:
            price_text = price_elem.text.strip()
            price_data['price_display'] = price_text
            price_data['price'] = self._parse_price(price_text)
            
            # Check if it's a rental price per month
            if 'month' in price_text.lower():
                price_data['price_period'] = 'monthly'
                price_data['annual_rental'] = price_data['price'] * 12 if price_data['price'] else None
                
        return price_data
        
    def _extract_property_features(self, soup: BeautifulSoup) -> Dict:
        features = {}
        
        # Look for feature icons/badges
        feature_elements = soup.find_all(['span', 'div'], {'class': re.compile(r'feature|icon|badge')})
        
        for elem in feature_elements:
            text = elem.text.strip()
            
            # Bedrooms
            if re.search(r'\d+\s*bed', text, re.IGNORECASE):
                features['bedrooms'] = self._extract_first_number(text)
                
            # Bathrooms
            elif re.search(r'\d+\s*bath', text, re.IGNORECASE):
                features['bathrooms'] = self._extract_first_number(text)
                
            # Floor size
            elif 'm²' in text or 'sqm' in text.lower():
                features['floor_size_sqm'] = self._extract_first_number(text)
                
            # Erf size
            elif 'erf' in text.lower():
                features['erf_size_sqm'] = self._extract_first_number(text)
                
            # Parking
            elif any(word in text.lower() for word in ['garage', 'parking', 'carport']):
                features['parking_spaces'] = self._extract_first_number(text) or 1
                features['parking_type'] = self._extract_parking_type(text)
                
        # Property type
        type_elem = soup.find(['h1', 'h2', 'span'], text=re.compile(r'apartment|flat|house|townhouse|studio', re.IGNORECASE))
        if type_elem:
            features['property_type'] = self._normalize_property_type(type_elem.text)
            
        return features
        
    def _extract_location_info(self, soup: BeautifulSoup) -> Dict:
        location = {}
        
        # Address from heading
        address_elem = soup.find(['h1', 'h2'], {'class': re.compile(r'address|location|title')})
        if address_elem:
            address_text = address_elem.text.strip()
            location['full_address'] = address_text
            
            # Parse address components
            parts = [p.strip() for p in address_text.split(',')]
            if parts:
                location['suburb'] = parts[0]
                if len(parts) > 1:
                    location['city'] = parts[1]
                if len(parts) > 2:
                    location['province'] = parts[2]
                    
        # Look for GPS coordinates (sometimes in data attributes)
        map_elem = soup.find(['div', 'iframe'], {'data-lat': True, 'data-lng': True})
        if map_elem:
            location['latitude'] = float(map_elem.get('data-lat'))
            location['longitude'] = float(map_elem.get('data-lng'))
            
        return location
        
    def _extract_costs_info(self, soup: BeautifulSoup) -> Dict:
        costs = {}
        
        # Look for costs section
        cost_elements = soup.find_all(['div', 'span', 'p'], text=re.compile(r'R\s*\d+', re.IGNORECASE))
        
        for elem in cost_elements:
            text = elem.text.strip().lower()
            parent_text = elem.parent.text.strip().lower() if elem.parent else ''
            combined_text = f"{parent_text} {text}"
            
            # Rates and taxes
            if any(word in combined_text for word in ['rates', 'taxes', 'municipal']):
                costs['rates_taxes'] = self._parse_price(elem.text)
                
            # Levies
            elif any(word in combined_text for word in ['levy', 'levies', 'body corporate']):
                costs['levy'] = self._parse_price(elem.text)
                
            # Total monthly costs
            elif 'total monthly' in combined_text:
                costs['total_monthly_costs'] = self._parse_price(elem.text)
                
        # Calculate total monthly costs if not provided
        if 'total_monthly_costs' not in costs and 'rates_taxes' in costs and 'levy' in costs:
            costs['total_monthly_costs'] = costs['rates_taxes'] + costs['levy']
            
        return costs
        
    def _extract_description_info(self, soup: BeautifulSoup) -> Dict:
        desc_data = {}
        
        # Main description
        desc_elem = soup.find(['div', 'p'], {'class': re.compile(r'description|content')})
        if desc_elem:
            description = desc_elem.text.strip()
            desc_data['description'] = description
            desc_data['description_length'] = len(description)
            
            # Extract key information from description
            desc_data['has_security'] = bool(re.search(r'security|guard|access control', description, re.IGNORECASE))
            desc_data['pet_friendly'] = bool(re.search(r'pet.?friendly|pets allowed', description, re.IGNORECASE))
            desc_data['furnished'] = bool(re.search(r'furnished|furniture', description, re.IGNORECASE))
            
        return desc_data
        
    def _extract_agent_info(self, soup: BeautifulSoup) -> Dict:
        agent_data = {}
        
        # Agent section
        agent_section = soup.find(['div', 'section'], {'class': re.compile(r'agent|contact')})
        if agent_section:
            # Agent name
            name_elem = agent_section.find(['h3', 'h4', 'span'], {'class': re.compile(r'name|agent')})
            if name_elem:
                agent_data['agent_name'] = name_elem.text.strip()
                
            # Agency
            agency_elem = agent_section.find(['p', 'span'], {'class': re.compile(r'agency|company')})
            if agency_elem:
                agent_data['agency_name'] = agency_elem.text.strip()
                
        return agent_data
        
    def _extract_listing_details(self, soup: BeautifulSoup) -> Dict:
        details = {}
        
        # Look for key-value pairs in details section
        detail_items = soup.find_all(['li', 'div'], {'class': re.compile(r'detail|feature')})
        
        for item in detail_items:
            text = item.text.strip().lower()
            
            # Available date
            if 'available' in text:
                date_match = re.search(r'\d{1,2}[\s/\-]\w+[\s/\-]\d{2,4}', text)
                if date_match:
                    details['available_date'] = date_match.group()
                    
            # Lease period
            elif 'lease' in text:
                period_match = re.search(r'\d+\s*month', text)
                if period_match:
                    details['lease_period_months'] = self._extract_first_number(period_match.group())
                    
        return details
        
    def _extract_amenities(self, soup: BeautifulSoup) -> Dict:
        amenities = {
            'amenities': [],
            'security_features': [],
            'outdoor_features': []
        }
        
        # Look for amenities list
        amenity_section = soup.find(['ul', 'div'], {'class': re.compile(r'amenity|feature')})
        if amenity_section:
            items = amenity_section.find_all(['li', 'span'])
            
            for item in items:
                text = item.text.strip()
                
                # Categorize amenities
                if any(word in text.lower() for word in ['security', 'alarm', 'camera', 'guard']):
                    amenities['security_features'].append(text)
                elif any(word in text.lower() for word in ['garden', 'pool', 'braai', 'patio']):
                    amenities['outdoor_features'].append(text)
                else:
                    amenities['amenities'].append(text)
                    
        return amenities
        
    def _identify_complex(self, data: Dict) -> Dict:
        """Identify complex name and details from various sources"""
        complex_info = {
            'complex_name': None,
            'complex_name_source': None,
            'is_in_complex': False,
            'complex_features': []
        }
        
        # Check description for complex name
        if 'description' in data:
            complex_name = self._extract_complex_from_text(data['description'])
            if complex_name:
                complex_info['complex_name'] = complex_name
                complex_info['complex_name_source'] = 'description'
                complex_info['is_in_complex'] = True
                
        # Check address
        if not complex_info['complex_name'] and 'full_address' in data:
            complex_name = self._extract_complex_from_text(data['full_address'])
            if complex_name:
                complex_info['complex_name'] = complex_name
                complex_info['complex_name_source'] = 'address'
                complex_info['is_in_complex'] = True
                
        # Extract complex features
        if complex_info['is_in_complex'] and 'description' in data:
            features = self._extract_complex_features(data['description'])
            complex_info['complex_features'] = features
            
        return complex_info
        
    def _extract_complex_from_text(self, text: str) -> Optional[str]:
        """Extract complex name from text using various patterns"""
        # Pattern 1: "in [Complex Name] complex/estate"
        pattern1 = r'in\s+([A-Z][A-Za-z0-9\s&\-]+?)\s*(?:' + '|'.join(self.complex_keywords) + ')'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
            
        # Pattern 2: "[Complex Name] Complex:" or similar
        pattern2 = r'([A-Z][A-Za-z0-9\s&\-]+?)\s*(?:' + '|'.join(self.complex_keywords) + ')[\s:,]'
        match = re.search(pattern2, text)
        if match:
            return match.group(1).strip()
            
        # Pattern 3: Look for capitalized phrases before complex keywords
        for keyword in self.complex_keywords:
            pattern = rf'([A-Z][A-Za-z0-9\s&\-]{{3,30}})\s+{keyword}'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
                
        return None
        
    def _extract_complex_features(self, description: str) -> List[str]:
        """Extract features commonly associated with complexes"""
        features = []
        
        feature_patterns = {
            '24hr_security': r'24[\s\-]*hour\s+security',
            'pool': r'(?:swimming\s+)?pool',
            'gym': r'gym(?:nasium)?',
            'clubhouse': r'club\s*house',
            'tennis_court': r'tennis\s+court',
            'playground': r'play\s*ground|jungle\s*gym',
            'gated': r'gated|boom|access\s+control',
            'garden': r'(?:communal\s+)?garden',
            'braai_area': r'braai\s+area',
            'laundry': r'laundry|laundromat'
        }
        
        for feature_name, pattern in feature_patterns.items():
            if re.search(pattern, description, re.IGNORECASE):
                features.append(feature_name)
                
        return features
        
    def _parse_price(self, price_str: str) -> Optional[int]:
        """Parse price from string, handling various formats"""
        if not price_str:
            return None
            
        # Remove currency symbols and spaces
        cleaned = re.sub(r'[R$,\s]', '', price_str)
        
        # Extract numeric value
        match = re.search(r'\d+(?:\.\d+)?', cleaned)
        if match:
            return int(float(match.group()))
            
        return None
        
    def _extract_first_number(self, text: str) -> Optional[int]:
        """Extract the first number from text"""
        match = re.search(r'\d+', text)
        return int(match.group()) if match else None
        
    def _extract_parking_type(self, text: str) -> str:
        """Determine parking type from text"""
        text_lower = text.lower()
        if 'garage' in text_lower:
            return 'garage'
        elif 'carport' in text_lower:
            return 'carport'
        elif 'open' in text_lower:
            return 'open'
        else:
            return 'parking'
            
    def _normalize_property_type(self, text: str) -> str:
        """Normalize property type descriptions"""
        text_lower = text.lower()
        if 'apartment' in text_lower or 'flat' in text_lower:
            return 'apartment'
        elif 'townhouse' in text_lower:
            return 'townhouse'
        elif 'house' in text_lower:
            return 'house'
        elif 'studio' in text_lower:
            return 'studio'
        else:
            return 'other'