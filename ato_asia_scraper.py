#!/usr/bin/env python3
"""
ATO ASIA Web Scraper
Scrapes HTML content, downloads PDFs and other files from ATO ASIA website
"""

import os
import re
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from pathlib import Path
import logging
from typing import List, Set, Dict
import mimetypes

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ATOAsiaScraper:
    """Scraper for ATO ASIA website"""
    
    def __init__(self, base_url: str, output_dir: str = "scraped_data"):
        """
        Initialize the scraper
        
        Args:
            base_url: Base URL of the ATO ASIA website
            output_dir: Directory to save scraped files
        """
        self.base_url = base_url
        self.output_dir = output_dir
        self.visited_urls: Set[str] = set()
        self.downloaded_files: List[str] = []
        
        # Create output directories
        self.html_dir = os.path.join(output_dir, "html")
        self.pdf_dir = os.path.join(output_dir, "pdf")
        self.files_dir = os.path.join(output_dir, "files")
        
        for directory in [self.html_dir, self.pdf_dir, self.files_dir]:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        # Session for requests
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # File extensions to download
        self.file_extensions = {
            '.pdf': self.pdf_dir,
            '.doc': self.files_dir,
            '.docx': self.files_dir,
            '.xls': self.files_dir,
            '.xlsx': self.files_dir,
            '.ppt': self.files_dir,
            '.pptx': self.files_dir,
            '.txt': self.files_dir,
            '.csv': self.files_dir,
            '.zip': self.files_dir,
            '.rar': self.files_dir
        }
    
    def is_valid_url(self, url: str) -> bool:
        """Check if URL is valid and belongs to the same domain"""
        try:
            parsed = urlparse(url)
            base_parsed = urlparse(self.base_url)
            return bool(parsed.netloc) and parsed.netloc == base_parsed.netloc
        except Exception:
            return False
    
    def get_page_content(self, url: str) -> BeautifulSoup:
        """
        Fetch and parse HTML content from URL
        
        Args:
            url: URL to fetch
            
        Returns:
            BeautifulSoup object with parsed HTML
        """
        try:
            logger.info(f"Fetching: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            logger.error(f"Error fetching {url}: {e}")
            return None
    
    def save_html_content(self, url: str, soup: BeautifulSoup):
        """
        Save HTML content to file
        
        Args:
            url: Source URL
            soup: BeautifulSoup object with parsed HTML
        """
        try:
            # Create filename from URL
            parsed_url = urlparse(url)
            filename = parsed_url.path.strip('/').replace('/', '_')
            if not filename:
                filename = 'index'
            filename = f"{filename}.html"
            
            filepath = os.path.join(self.html_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(soup.prettify())
            
            logger.info(f"Saved HTML: {filepath}")
            
            # Also save extracted text
            text_content = soup.get_text(separator='\n', strip=True)
            text_filepath = filepath.replace('.html', '.txt')
            with open(text_filepath, 'w', encoding='utf-8') as f:
                f.write(text_content)
            
            logger.info(f"Saved text: {text_filepath}")
            
        except Exception as e:
            logger.error(f"Error saving HTML from {url}: {e}")
    
    def download_file(self, url: str, file_type: str = None):
        """
        Download file from URL
        
        Args:
            url: URL of the file to download
            file_type: Type of file (pdf, doc, etc.)
        """
        try:
            logger.info(f"Downloading file: {url}")
            response = self.session.get(url, timeout=30, stream=True)
            response.raise_for_status()
            
            # Determine file extension
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            
            if not filename or '.' not in filename:
                # Try to get from Content-Disposition header
                content_disposition = response.headers.get('Content-Disposition', '')
                if 'filename=' in content_disposition:
                    filename = content_disposition.split('filename=')[1].strip('"\'')
                else:
                    # Generate filename based on content type
                    content_type = response.headers.get('Content-Type', '')
                    ext = mimetypes.guess_extension(content_type.split(';')[0])
                    filename = f"file_{len(self.downloaded_files)}{ext or '.bin'}"
            
            # Determine output directory
            file_ext = os.path.splitext(filename)[1].lower()
            output_dir = self.file_extensions.get(file_ext, self.files_dir)
            
            # Save file
            filepath = os.path.join(output_dir, filename)
            
            # Handle duplicate filenames
            counter = 1
            base_filepath = filepath
            while os.path.exists(filepath):
                name, ext = os.path.splitext(base_filepath)
                filepath = f"{name}_{counter}{ext}"
                counter += 1
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            logger.info(f"Downloaded: {filepath}")
            self.downloaded_files.append(filepath)
            
            return filepath
            
        except Exception as e:
            logger.error(f"Error downloading {url}: {e}")
            return None
    
    def extract_links(self, soup: BeautifulSoup, base_url: str) -> Dict[str, List[str]]:
        """
        Extract all links from HTML
        
        Args:
            soup: BeautifulSoup object
            base_url: Base URL for resolving relative links
            
        Returns:
            Dictionary with 'pages' and 'files' lists
        """
        links = {'pages': [], 'files': []}
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            full_url = urljoin(base_url, href)
            
            # Check if it's a file or page
            parsed = urlparse(full_url)
            path = parsed.path.lower()
            
            # Check for file extensions
            is_file = False
            for ext in self.file_extensions.keys():
                if path.endswith(ext):
                    is_file = True
                    break
            
            if is_file:
                links['files'].append(full_url)
            elif self.is_valid_url(full_url) and full_url not in self.visited_urls:
                links['pages'].append(full_url)
        
        return links
    
    def scrape_page(self, url: str, max_depth: int = 2, current_depth: int = 0):
        """
        Scrape a single page and optionally follow links
        
        Args:
            url: URL to scrape
            max_depth: Maximum depth for recursive scraping
            current_depth: Current recursion depth
        """
        if url in self.visited_urls or current_depth > max_depth:
            return
        
        self.visited_urls.add(url)
        
        # Get page content
        soup = self.get_page_content(url)
        if not soup:
            return
        
        # Save HTML content
        self.save_html_content(url, soup)
        
        # Extract links
        links = self.extract_links(soup, url)
        
        # Download files
        for file_url in links['files']:
            if file_url not in self.visited_urls:
                self.visited_urls.add(file_url)
                self.download_file(file_url)
                time.sleep(0.5)  # Be polite to the server
        
        # Recursively scrape linked pages
        if current_depth < max_depth:
            for page_url in links['pages']:
                time.sleep(1)  # Be polite to the server
                self.scrape_page(page_url, max_depth, current_depth + 1)
    
    def scrape(self, max_depth: int = 2, specific_urls: List[str] = None):
        """
        Start scraping process
        
        Args:
            max_depth: Maximum depth for recursive scraping
            specific_urls: List of specific URLs to scrape (optional)
        """
        logger.info(f"Starting scrape of {self.base_url}")
        logger.info(f"Output directory: {self.output_dir}")
        logger.info(f"Max depth: {max_depth}")
        
        try:
            if specific_urls:
                # Scrape specific URLs
                for url in specific_urls:
                    self.scrape_page(url, max_depth=0)
                    time.sleep(1)
            else:
                # Scrape starting from base URL
                self.scrape_page(self.base_url, max_depth)
            
            logger.info(f"Scraping completed!")
            logger.info(f"Total pages visited: {len(self.visited_urls)}")
            logger.info(f"Total files downloaded: {len(self.downloaded_files)}")
            
            # Generate summary report
            self.generate_report()
            
        except KeyboardInterrupt:
            logger.info("Scraping interrupted by user")
        except Exception as e:
            logger.error(f"Error during scraping: {e}")
    
    def generate_report(self):
        """Generate a summary report of the scraping session"""
        report_path = os.path.join(self.output_dir, "scraping_report.txt")
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("ATO ASIA Scraping Report\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Base URL: {self.base_url}\n")
            f.write(f"Total URLs visited: {len(self.visited_urls)}\n")
            f.write(f"Total files downloaded: {len(self.downloaded_files)}\n\n")
            
            f.write("Downloaded Files:\n")
            f.write("-" * 50 + "\n")
            for filepath in self.downloaded_files:
                f.write(f"  - {filepath}\n")
            
            f.write("\n" + "=" * 50 + "\n")
        
        logger.info(f"Report generated: {report_path}")


def main():
    """Main function to run the scraper"""
    import argparse
    
    parser = argparse.ArgumentParser(description='ATO ASIA Web Scraper')
    parser.add_argument('url', help='Base URL to scrape')
    parser.add_argument('-d', '--depth', type=int, default=2, 
                        help='Maximum depth for recursive scraping (default: 2)')
    parser.add_argument('-o', '--output', default='scraped_data',
                        help='Output directory (default: scraped_data)')
    parser.add_argument('-u', '--urls', nargs='+',
                        help='Specific URLs to scrape (optional)')
    
    args = parser.parse_args()
    
    # Create scraper instance
    scraper = ATOAsiaScraper(args.url, args.output)
    
    # Start scraping
    scraper.scrape(max_depth=args.depth, specific_urls=args.urls)


if __name__ == "__main__":
    main()
