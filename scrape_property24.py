#!/usr/bin/env python3
"""
Property24 Scraper - Main script for scraping Property24 listings
"""

import asyncio
import argparse
import logging
from datetime import datetime
from pathlib import Path
import time
from typing import List, Optional
from tqdm.asyncio import tqdm

from scrapers.property24_scraper import Property24Scraper
from scrapers.data_storage import PropertyDataStorage


# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/scraper_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class Property24ScraperManager:
    def __init__(self, rate_limit: float = 2.0, max_retries: int = 3):
        self.scraper = Property24Scraper()
        self.storage = PropertyDataStorage()
        self.rate_limit = rate_limit  # Seconds between requests
        self.max_retries = max_retries
        self.last_request_time = 0
        
    async def scrape_with_rate_limit(self, url: str) -> dict:
        """Scrape a URL with rate limiting"""
        # Rate limiting
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        if time_since_last_request < self.rate_limit:
            await asyncio.sleep(self.rate_limit - time_since_last_request)
            
        self.last_request_time = time.time()
        
        # Scrape with retries
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Scraping {url} (attempt {attempt + 1}/{self.max_retries})")
                data = await self.scraper.scrape_property(url)
                
                if 'error' not in data:
                    return data
                    
                logger.warning(f"Error in scraped data: {data.get('error')}")
                
            except Exception as e:
                logger.error(f"Exception while scraping {url}: {str(e)}")
                
            if attempt < self.max_retries - 1:
                wait_time = (attempt + 1) * 5  # Exponential backoff
                logger.info(f"Retrying in {wait_time} seconds...")
                await asyncio.sleep(wait_time)
                
        return {'url': url, 'error': 'Max retries exceeded'}
        
    async def scrape_single_property(self, url: str) -> bool:
        """Scrape a single property and save to storage"""
        try:
            data = await self.scrape_with_rate_limit(url)
            
            if 'error' not in data:
                success = self.storage.save_property(data)
                if success:
                    logger.info(f"Successfully saved property {data.get('property_id')}")
                return success
            else:
                logger.error(f"Failed to scrape {url}: {data.get('error')}")
                return False
                
        except Exception as e:
            logger.error(f"Unexpected error processing {url}: {str(e)}")
            return False
            
    async def scrape_search_results(self, search_url: str, max_pages: int = 5):
        """Scrape all properties from search results"""
        await self.scraper.init_browser()
        
        try:
            # Get property URLs from search results
            logger.info(f"Fetching property URLs from {search_url}")
            property_urls = await self.scraper.scrape_search_results(search_url, max_pages)
            logger.info(f"Found {len(property_urls)} properties to scrape")
            
            # Scrape each property
            success_count = 0
            failed_urls = []
            
            with tqdm(total=len(property_urls), desc="Scraping properties") as pbar:
                for url in property_urls:
                    success = await self.scrape_single_property(url)
                    if success:
                        success_count += 1
                    else:
                        failed_urls.append(url)
                    pbar.update(1)
                    pbar.set_postfix({'Success': success_count, 'Failed': len(failed_urls)})
                    
            logger.info(f"Scraping completed: {success_count}/{len(property_urls)} successful")
            
            if failed_urls:
                logger.warning(f"Failed URLs: {failed_urls}")
                
            # Export results
            excel_file = self.storage.export_to_excel()
            logger.info(f"Results exported to {excel_file}")
            
        finally:
            await self.scraper.close_browser()
            
    async def scrape_from_file(self, file_path: str):
        """Scrape properties from a file containing URLs"""
        await self.scraper.init_browser()
        
        try:
            with open(file_path, 'r') as f:
                urls = [line.strip() for line in f if line.strip()]
                
            logger.info(f"Found {len(urls)} URLs in {file_path}")
            
            success_count = 0
            failed_urls = []
            
            with tqdm(total=len(urls), desc="Scraping properties") as pbar:
                for url in urls:
                    success = await self.scrape_single_property(url)
                    if success:
                        success_count += 1
                    else:
                        failed_urls.append(url)
                    pbar.update(1)
                    pbar.set_postfix({'Success': success_count, 'Failed': len(failed_urls)})
                    
            logger.info(f"Scraping completed: {success_count}/{len(urls)} successful")
            
            if failed_urls:
                logger.warning(f"Failed URLs: {failed_urls}")
                
        finally:
            await self.scraper.close_browser()


async def main():
    parser = argparse.ArgumentParser(description='Scrape Property24 listings')
    parser.add_argument('--url', help='Single property URL to scrape')
    parser.add_argument('--search', help='Search results URL to scrape')
    parser.add_argument('--file', help='File containing URLs to scrape')
    parser.add_argument('--pages', type=int, default=5, help='Max pages to scrape from search results')
    parser.add_argument('--rate-limit', type=float, default=2.0, help='Seconds between requests')
    parser.add_argument('--max-retries', type=int, default=3, help='Max retries per URL')
    
    args = parser.parse_args()
    
    # Create logs directory
    Path('logs').mkdir(exist_ok=True)
    
    # Initialize scraper manager
    manager = Property24ScraperManager(
        rate_limit=args.rate_limit,
        max_retries=args.max_retries
    )
    
    if args.url:
        # Scrape single property
        await manager.scraper.init_browser()
        try:
            success = await manager.scrape_single_property(args.url)
            if success:
                logger.info("Property scraped successfully")
            else:
                logger.error("Failed to scrape property")
        finally:
            await manager.scraper.close_browser()
            
    elif args.search:
        # Scrape search results
        await manager.scrape_search_results(args.search, args.pages)
        
    elif args.file:
        # Scrape from file
        await manager.scrape_from_file(args.file)
        
    else:
        # Default: scrape example URL
        example_url = "https://www.property24.com/to-rent/waterkloof-ridge/pretoria/gauteng/3978/116226313"
        logger.info(f"No arguments provided. Scraping example URL: {example_url}")
        
        await manager.scraper.init_browser()
        try:
            success = await manager.scrape_single_property(example_url)
            if success:
                logger.info("Example property scraped successfully")
            else:
                logger.error("Failed to scrape example property")
        finally:
            await manager.scraper.close_browser()


if __name__ == "__main__":
    asyncio.run(main())