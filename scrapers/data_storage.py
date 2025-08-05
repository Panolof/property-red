import json
import csv
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd


class PropertyDataStorage:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Create subdirectories
        self.csv_dir = self.data_dir / "csv"
        self.json_dir = self.data_dir / "json"
        self.db_dir = self.data_dir / "db"
        
        for dir in [self.csv_dir, self.json_dir, self.db_dir]:
            dir.mkdir(exist_ok=True)
            
        self.db_path = self.db_dir / "property24.db"
        self._init_database()
        
    def _init_database(self):
        """Initialize SQLite database with property tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Main properties table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS properties (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_id TEXT UNIQUE,
                url TEXT,
                listing_type TEXT,
                scraped_at TIMESTAMP,
                
                -- Price info
                price INTEGER,
                price_display TEXT,
                price_period TEXT,
                annual_rental INTEGER,
                
                -- Property features
                property_type TEXT,
                bedrooms INTEGER,
                bathrooms INTEGER,
                floor_size_sqm INTEGER,
                erf_size_sqm INTEGER,
                parking_spaces INTEGER,
                parking_type TEXT,
                
                -- Location
                full_address TEXT,
                suburb TEXT,
                city TEXT,
                province TEXT,
                latitude REAL,
                longitude REAL,
                
                -- Costs
                rates_taxes INTEGER,
                levy INTEGER,
                total_monthly_costs INTEGER,
                
                -- Description
                description TEXT,
                description_length INTEGER,
                has_security BOOLEAN,
                pet_friendly BOOLEAN,
                furnished BOOLEAN,
                
                -- Agent info
                agent_name TEXT,
                agency_name TEXT,
                
                -- Complex info
                complex_name TEXT,
                complex_name_source TEXT,
                is_in_complex BOOLEAN,
                
                -- Availability
                available_date TEXT,
                lease_period_months INTEGER,
                
                -- Metadata
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Complex features table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS complex_features (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_id TEXT,
                feature_name TEXT,
                FOREIGN KEY (property_id) REFERENCES properties (property_id)
            )
        """)
        
        # Property amenities table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS property_amenities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_id TEXT,
                amenity_type TEXT,
                amenity_name TEXT,
                FOREIGN KEY (property_id) REFERENCES properties (property_id)
            )
        """)
        
        # Property images table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS property_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_id TEXT,
                image_url TEXT,
                image_order INTEGER,
                FOREIGN KEY (property_id) REFERENCES properties (property_id)
            )
        """)
        
        # Create indices
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_suburb ON properties (suburb)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_complex ON properties (complex_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_price ON properties (price)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_listing_type ON properties (listing_type)")
        
        conn.commit()
        conn.close()
        
    def save_property(self, property_data: Dict) -> bool:
        """Save a single property to all storage formats"""
        try:
            # Save to JSON
            self._save_to_json(property_data)
            
            # Save to CSV
            self._save_to_csv(property_data)
            
            # Save to database
            self._save_to_database(property_data)
            
            return True
        except Exception as e:
            print(f"Error saving property {property_data.get('property_id')}: {str(e)}")
            return False
            
    def save_properties_batch(self, properties: List[Dict]) -> int:
        """Save multiple properties at once"""
        saved_count = 0
        for property_data in properties:
            if self.save_property(property_data):
                saved_count += 1
        return saved_count
        
    def _save_to_json(self, property_data: Dict):
        """Save property data as individual JSON file"""
        property_id = property_data.get('property_id', 'unknown')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{property_id}_{timestamp}.json"
        
        file_path = self.json_dir / filename
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(property_data, f, indent=2, ensure_ascii=False)
            
    def _save_to_csv(self, property_data: Dict):
        """Append property data to CSV file"""
        csv_file = self.csv_dir / f"properties_{datetime.now().strftime('%Y%m')}.csv"
        
        # Flatten nested data
        flat_data = self._flatten_property_data(property_data)
        
        # Check if file exists to write headers
        file_exists = csv_file.exists()
        
        with open(csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=flat_data.keys())
            
            if not file_exists:
                writer.writeheader()
                
            writer.writerow(flat_data)
            
    def _save_to_database(self, property_data: Dict):
        """Save property data to SQLite database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Prepare main property data
            db_data = {
                'property_id': property_data.get('property_id'),
                'url': property_data.get('url'),
                'listing_type': property_data.get('listing_type'),
                'scraped_at': property_data.get('scraped_at'),
                
                # Price info
                'price': property_data.get('price'),
                'price_display': property_data.get('price_display'),
                'price_period': property_data.get('price_period'),
                'annual_rental': property_data.get('annual_rental'),
                
                # Property features
                'property_type': property_data.get('property_type'),
                'bedrooms': property_data.get('bedrooms'),
                'bathrooms': property_data.get('bathrooms'),
                'floor_size_sqm': property_data.get('floor_size_sqm'),
                'erf_size_sqm': property_data.get('erf_size_sqm'),
                'parking_spaces': property_data.get('parking_spaces'),
                'parking_type': property_data.get('parking_type'),
                
                # Location
                'full_address': property_data.get('full_address'),
                'suburb': property_data.get('suburb'),
                'city': property_data.get('city'),
                'province': property_data.get('province'),
                'latitude': property_data.get('latitude'),
                'longitude': property_data.get('longitude'),
                
                # Costs
                'rates_taxes': property_data.get('rates_taxes'),
                'levy': property_data.get('levy'),
                'total_monthly_costs': property_data.get('total_monthly_costs'),
                
                # Description
                'description': property_data.get('description'),
                'description_length': property_data.get('description_length'),
                'has_security': property_data.get('has_security'),
                'pet_friendly': property_data.get('pet_friendly'),
                'furnished': property_data.get('furnished'),
                
                # Agent info
                'agent_name': property_data.get('agent_name'),
                'agency_name': property_data.get('agency_name'),
                
                # Complex info
                'complex_name': property_data.get('complex_info', {}).get('complex_name'),
                'complex_name_source': property_data.get('complex_info', {}).get('complex_name_source'),
                'is_in_complex': property_data.get('complex_info', {}).get('is_in_complex'),
                
                # Availability
                'available_date': property_data.get('available_date'),
                'lease_period_months': property_data.get('lease_period_months'),
            }
            
            # Insert or update main property
            columns = ', '.join(db_data.keys())
            placeholders = ', '.join(['?' for _ in db_data])
            update_clause = ', '.join([f"{k}=?" for k in db_data.keys()])
            
            cursor.execute(f"""
                INSERT OR REPLACE INTO properties ({columns})
                VALUES ({placeholders})
            """, list(db_data.values()))
            
            property_id = property_data.get('property_id')
            
            # Save complex features
            if property_data.get('complex_info', {}).get('complex_features'):
                cursor.execute("DELETE FROM complex_features WHERE property_id = ?", (property_id,))
                for feature in property_data['complex_info']['complex_features']:
                    cursor.execute("""
                        INSERT INTO complex_features (property_id, feature_name)
                        VALUES (?, ?)
                    """, (property_id, feature))
                    
            # Save amenities
            cursor.execute("DELETE FROM property_amenities WHERE property_id = ?", (property_id,))
            for amenity_type in ['amenities', 'security_features', 'outdoor_features']:
                if amenity_type in property_data:
                    for amenity in property_data[amenity_type]:
                        cursor.execute("""
                            INSERT INTO property_amenities (property_id, amenity_type, amenity_name)
                            VALUES (?, ?, ?)
                        """, (property_id, amenity_type, amenity))
                        
            # Save images
            if 'images' in property_data:
                cursor.execute("DELETE FROM property_images WHERE property_id = ?", (property_id,))
                for i, image_url in enumerate(property_data['images']):
                    cursor.execute("""
                        INSERT INTO property_images (property_id, image_url, image_order)
                        VALUES (?, ?, ?)
                    """, (property_id, image_url, i))
                    
            conn.commit()
            
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
            
    def _flatten_property_data(self, property_data: Dict) -> Dict:
        """Flatten nested property data for CSV storage"""
        flat_data = {}
        
        for key, value in property_data.items():
            if isinstance(value, dict):
                # Handle nested dictionaries
                for sub_key, sub_value in value.items():
                    flat_data[f"{key}_{sub_key}"] = sub_value
            elif isinstance(value, list):
                # Convert lists to comma-separated strings
                flat_data[key] = ', '.join(str(item) for item in value)
            else:
                flat_data[key] = value
                
        return flat_data
        
    def get_property_by_id(self, property_id: str) -> Optional[Dict]:
        """Retrieve a property by its ID"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM properties WHERE property_id = ?", (property_id,))
        row = cursor.fetchone()
        
        if row:
            property_data = dict(row)
            
            # Get complex features
            cursor.execute("SELECT feature_name FROM complex_features WHERE property_id = ?", (property_id,))
            property_data['complex_features'] = [row['feature_name'] for row in cursor.fetchall()]
            
            # Get amenities
            cursor.execute("SELECT amenity_type, amenity_name FROM property_amenities WHERE property_id = ?", (property_id,))
            amenities = cursor.fetchall()
            
            property_data['amenities'] = []
            property_data['security_features'] = []
            property_data['outdoor_features'] = []
            
            for amenity in amenities:
                property_data[amenity['amenity_type']].append(amenity['amenity_name'])
                
            # Get images
            cursor.execute("SELECT image_url FROM property_images WHERE property_id = ? ORDER BY image_order", (property_id,))
            property_data['images'] = [row['image_url'] for row in cursor.fetchall()]
            
            conn.close()
            return property_data
            
        conn.close()
        return None
        
    def search_properties(self, filters: Dict) -> List[Dict]:
        """Search properties with filters"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = "SELECT * FROM properties WHERE 1=1"
        params = []
        
        # Build dynamic query based on filters
        if 'suburb' in filters:
            query += " AND suburb = ?"
            params.append(filters['suburb'])
            
        if 'min_price' in filters:
            query += " AND price >= ?"
            params.append(filters['min_price'])
            
        if 'max_price' in filters:
            query += " AND price <= ?"
            params.append(filters['max_price'])
            
        if 'bedrooms' in filters:
            query += " AND bedrooms >= ?"
            params.append(filters['bedrooms'])
            
        if 'listing_type' in filters:
            query += " AND listing_type = ?"
            params.append(filters['listing_type'])
            
        if 'complex_name' in filters:
            query += " AND complex_name = ?"
            params.append(filters['complex_name'])
            
        cursor.execute(query, params)
        properties = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        return properties
        
    def export_to_excel(self, filename: str = None):
        """Export all properties to Excel file"""
        if not filename:
            filename = f"properties_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
        conn = sqlite3.connect(self.db_path)
        
        # Read main properties table
        properties_df = pd.read_sql_query("SELECT * FROM properties", conn)
        
        # Read related tables
        features_df = pd.read_sql_query("SELECT * FROM complex_features", conn)
        amenities_df = pd.read_sql_query("SELECT * FROM property_amenities", conn)
        images_df = pd.read_sql_query("SELECT * FROM property_images", conn)
        
        conn.close()
        
        # Write to Excel with multiple sheets
        excel_path = self.data_dir / filename
        with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
            properties_df.to_excel(writer, sheet_name='Properties', index=False)
            features_df.to_excel(writer, sheet_name='Complex Features', index=False)
            amenities_df.to_excel(writer, sheet_name='Amenities', index=False)
            images_df.to_excel(writer, sheet_name='Images', index=False)
            
        return excel_path