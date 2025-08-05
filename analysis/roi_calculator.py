"""
ROI Calculator for Property Investments
Calculates true return on investment including all costs
"""

import sqlite3
import pandas as pd
from pathlib import Path
from typing import Dict, Optional


class PropertyROICalculator:
    def __init__(self, db_path: str = "data/db/property24.db"):
        self.db_path = Path(db_path)
        
    def calculate_rental_yield(self, purchase_price: int, monthly_rental: int, 
                             rates_taxes: int = 0, levy: int = 0) -> Dict:
        """Calculate various yield metrics for a property"""
        
        # Annual figures
        annual_rental = monthly_rental * 12
        annual_costs = (rates_taxes + levy) * 12
        
        # Net rental income
        net_annual_rental = annual_rental - annual_costs
        net_monthly_rental = net_annual_rental / 12
        
        # Gross yield
        gross_yield = (annual_rental / purchase_price) * 100 if purchase_price > 0 else 0
        
        # Net yield
        net_yield = (net_annual_rental / purchase_price) * 100 if purchase_price > 0 else 0
        
        # Effective purchase price (as discussed in the transcript)
        # This accounts for the ongoing costs as part of the investment
        cost_capitalization_rate = 0.10  # Assuming 10% discount rate
        capitalized_costs = annual_costs / cost_capitalization_rate
        effective_purchase_price = purchase_price + capitalized_costs
        
        # True yield based on effective purchase price
        true_yield = (net_annual_rental / effective_purchase_price) * 100 if effective_purchase_price > 0 else 0
        
        return {
            'purchase_price': purchase_price,
            'effective_purchase_price': int(effective_purchase_price),
            'monthly_rental': monthly_rental,
            'annual_rental': annual_rental,
            'monthly_costs': rates_taxes + levy,
            'annual_costs': annual_costs,
            'net_monthly_rental': int(net_monthly_rental),
            'net_annual_rental': int(net_annual_rental),
            'gross_yield': round(gross_yield, 2),
            'net_yield': round(net_yield, 2),
            'true_yield': round(true_yield, 2),
            'price_increase_factor': round(effective_purchase_price / purchase_price, 2) if purchase_price > 0 else 0
        }
        
    def analyze_complex_returns(self, complex_name: str) -> pd.DataFrame:
        """Analyze all properties in a complex to find benchmarks and outliers"""
        conn = sqlite3.connect(self.db_path)
        
        query = """
            SELECT 
                property_id,
                url,
                listing_type,
                price,
                rates_taxes,
                levy,
                bedrooms,
                bathrooms,
                floor_size_sqm,
                suburb
            FROM properties
            WHERE complex_name = ? AND price IS NOT NULL
        """
        
        df = pd.read_sql_query(query, conn, params=[complex_name])
        
        if df.empty:
            conn.close()
            return pd.DataFrame()
            
        # Get rental prices for the complex
        rental_query = """
            SELECT 
                AVG(price) as avg_rental,
                MIN(price) as min_rental,
                MAX(price) as max_rental,
                COUNT(*) as rental_count
            FROM properties
            WHERE complex_name = ? 
                AND listing_type = 'rental' 
                AND price IS NOT NULL
        """
        
        rental_stats = pd.read_sql_query(rental_query, conn, params=[complex_name])
        conn.close()
        
        # Calculate price per square meter
        df['price_per_sqm'] = df['price'] / df['floor_size_sqm']
        
        # Calculate ROI for sales properties
        if not rental_stats.empty and rental_stats.iloc[0]['avg_rental'] is not None:
            avg_rental = rental_stats.iloc[0]['avg_rental']
            
            for idx, row in df.iterrows():
                if row['listing_type'] == 'sale':
                    roi_data = self.calculate_rental_yield(
                        row['price'],
                        avg_rental,
                        row['rates_taxes'] or 0,
                        row['levy'] or 0
                    )
                    
                    for key, value in roi_data.items():
                        df.at[idx, f'roi_{key}'] = value
                        
        # Calculate complex statistics
        if 'price_per_sqm' in df.columns:
            df['price_deviation'] = (df['price_per_sqm'] - df['price_per_sqm'].mean()) / df['price_per_sqm'].std()
            
        return df
        
    def find_investment_opportunities(self, min_yield: float = 8.0, 
                                    max_price: Optional[int] = None) -> pd.DataFrame:
        """Find properties with good investment potential"""
        conn = sqlite3.connect(self.db_path)
        
        # Find properties for sale with rental comparables in the same complex
        query = """
            WITH complex_rentals AS (
                SELECT 
                    complex_name,
                    AVG(price) as avg_rental,
                    COUNT(*) as rental_count
                FROM properties
                WHERE listing_type = 'rental' 
                    AND price IS NOT NULL
                    AND complex_name IS NOT NULL
                GROUP BY complex_name
                HAVING COUNT(*) >= 2
            )
            SELECT 
                p.property_id,
                p.url,
                p.complex_name,
                p.suburb,
                p.price as purchase_price,
                p.rates_taxes,
                p.levy,
                p.bedrooms,
                p.bathrooms,
                p.floor_size_sqm,
                cr.avg_rental,
                cr.rental_count
            FROM properties p
            JOIN complex_rentals cr ON p.complex_name = cr.complex_name
            WHERE p.listing_type = 'sale'
                AND p.price IS NOT NULL
        """
        
        if max_price:
            query += f" AND p.price <= {max_price}"
            
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        if df.empty:
            return pd.DataFrame()
            
        # Calculate ROI for each property
        roi_results = []
        
        for idx, row in df.iterrows():
            roi_data = self.calculate_rental_yield(
                row['purchase_price'],
                row['avg_rental'],
                row['rates_taxes'] or 0,
                row['levy'] or 0
            )
            
            if roi_data['net_yield'] >= min_yield:
                result = row.to_dict()
                result.update(roi_data)
                roi_results.append(result)
                
        results_df = pd.DataFrame(roi_results)
        
        if not results_df.empty:
            # Sort by true yield
            results_df = results_df.sort_values('true_yield', ascending=False)
            
            # Add ranking
            results_df['yield_rank'] = range(1, len(results_df) + 1)
            
        return results_df
        
    def generate_investment_report(self, output_file: str = "investment_opportunities.xlsx"):
        """Generate comprehensive investment report"""
        opportunities = self.find_investment_opportunities()
        
        if opportunities.empty:
            print("No investment opportunities found matching criteria")
            return
            
        # Create Excel writer
        with pd.ExcelWriter(output_file, engine='xlsxwriter') as writer:
            workbook = writer.book
            
            # Define formats
            money_fmt = workbook.add_format({'num_format': 'R#,##0'})
            percent_fmt = workbook.add_format({'num_format': '0.00%'})
            
            # Write opportunities sheet
            opportunities.to_excel(writer, sheet_name='Opportunities', index=False)
            worksheet = writer.sheets['Opportunities']
            
            # Format columns
            worksheet.set_column('E:E', 15, money_fmt)  # Purchase price
            worksheet.set_column('F:G', 12, money_fmt)  # Rates and levy
            worksheet.set_column('K:K', 15, money_fmt)  # Avg rental
            
            # Summary statistics
            summary_data = {
                'Metric': [
                    'Total Properties Analyzed',
                    'Average Gross Yield',
                    'Average Net Yield',
                    'Average True Yield',
                    'Best True Yield',
                    'Properties with >10% True Yield'
                ],
                'Value': [
                    len(opportunities),
                    f"{opportunities['gross_yield'].mean():.2f}%",
                    f"{opportunities['net_yield'].mean():.2f}%",
                    f"{opportunities['true_yield'].mean():.2f}%",
                    f"{opportunities['true_yield'].max():.2f}%",
                    len(opportunities[opportunities['true_yield'] > 10])
                ]
            }
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
        print(f"Investment report generated: {output_file}")
        print(f"Found {len(opportunities)} investment opportunities")
        print(f"Average true yield: {opportunities['true_yield'].mean():.2f}%")
        print(f"Best opportunity: {opportunities.iloc[0]['complex_name']} - {opportunities.iloc[0]['true_yield']:.2f}% yield")


if __name__ == "__main__":
    calculator = PropertyROICalculator()
    
    # Example: Calculate ROI for a specific property
    roi = calculator.calculate_rental_yield(
        purchase_price=1_350_000,
        monthly_rental=14_600,
        rates_taxes=1_500,
        levy=2_000
    )
    
    print("Example ROI Calculation:")
    print(f"Purchase Price: R{roi['purchase_price']:,}")
    print(f"Effective Purchase Price: R{roi['effective_purchase_price']:,}")
    print(f"Price Increase Factor: {roi['price_increase_factor']:.2f}x")
    print(f"Gross Yield: {roi['gross_yield']}%")
    print(f"Net Yield: {roi['net_yield']}%")
    print(f"True Yield: {roi['true_yield']}%")
    
    # Generate investment report
    print("\nGenerating investment report...")
    calculator.generate_investment_report()