# ATO ASIA Web Scraper

A comprehensive Python-based web scraper designed to extract content from ATO ASIA websites, including HTML pages, PDFs, and various document formats.

## Features

- **HTML Scraping**: Extracts and saves HTML content with text extraction
- **PDF Downloads**: Automatically downloads PDF files
- **Multi-format Support**: Downloads DOC, DOCX, XLS, XLSX, PPT, PPTX, TXT, CSV, ZIP, and RAR files
- **Recursive Crawling**: Follows links to scrape multiple pages with configurable depth
- **Smart File Organization**: Automatically organizes files by type
- **Logging**: Comprehensive logging to both file and console
- **Report Generation**: Creates a summary report after scraping
- **Polite Scraping**: Includes delays between requests to avoid overwhelming servers

## Installation

1. **Clone or download this repository**

2. **Install required dependencies:**

```bash
pip install -r requirements.txt
```

## Requirements

- Python 3.7+
- requests
- beautifulsoup4
- lxml

## Usage

### Basic Usage

Scrape a single website with default settings (depth=2):

```bash
python ato_asia_scraper.py https://example.ato-asia.com
```

### Advanced Usage

**Specify output directory:**
```bash
python ato_asia_scraper.py https://example.ato-asia.com -o my_output_folder
```

**Set maximum crawl depth:**
```bash
python ato_asia_scraper.py https://example.ato-asia.com -d 3
```

**Scrape specific URLs only:**
```bash
python ato_asia_scraper.py https://example.ato-asia.com -u https://example.ato-asia.com/page1 https://example.ato-asia.com/page2
```

**Combine options:**
```bash
python ato_asia_scraper.py https://example.ato-asia.com -d 2 -o ato_data -u https://example.ato-asia.com/documents
```

## Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `url` | - | Base URL to scrape (required) | - |
| `--depth` | `-d` | Maximum depth for recursive scraping | 2 |
| `--output` | `-o` | Output directory for scraped data | scraped_data |
| `--urls` | `-u` | Specific URLs to scrape (space-separated) | None |

## Output Structure

The scraper creates the following directory structure:

```
scraped_data/
├── html/           # HTML files and extracted text
├── pdf/            # PDF documents
├── files/          # Other file types (DOC, XLS, etc.)
├── scraper.log     # Detailed log file
└── scraping_report.txt  # Summary report
```

## Features in Detail

### HTML Content Extraction
- Saves complete HTML files
- Extracts and saves plain text content separately
- Preserves page structure

### File Downloads
- Automatically detects file types from URLs and headers
- Handles duplicate filenames
- Supports streaming for large files
- Organizes files by type

### Recursive Crawling
- Follows internal links within the same domain
- Respects maximum depth setting
- Avoids revisiting URLs
- Implements polite delays between requests

### Logging
- Logs all activities to `scraper.log`
- Console output for real-time monitoring
- Tracks errors and warnings

## Example Use Cases

### 1. Scrape a documentation site
```bash
python ato_asia_scraper.py https://docs.ato-asia.com -d 3 -o documentation
```

### 2. Download all PDFs from a specific page
```bash
python ato_asia_scraper.py https://ato-asia.com -u https://ato-asia.com/resources -d 0
```

### 3. Archive an entire website
```bash
python ato_asia_scraper.py https://archive.ato-asia.com -d 5 -o archive_backup
```

## Programmatic Usage

You can also use the scraper as a Python module:

```python
from ato_asia_scraper import ATOAsiaScraper

# Create scraper instance
scraper = ATOAsiaScraper(
    base_url="https://example.ato-asia.com",
    output_dir="my_data"
)

# Start scraping
scraper.scrape(max_depth=2)

# Or scrape specific URLs
scraper.scrape(
    max_depth=0,
    specific_urls=[
        "https://example.ato-asia.com/page1",
        "https://example.ato-asia.com/page2"
    ]
)
```

## Best Practices

1. **Respect robots.txt**: Check the website's robots.txt file before scraping
2. **Use appropriate delays**: The scraper includes delays, but adjust if needed
3. **Start with low depth**: Test with depth=1 before doing deep crawls
4. **Monitor disk space**: Large sites can generate significant data
5. **Check legal compliance**: Ensure you have permission to scrape the target website

## Troubleshooting

### Connection Errors
- Check your internet connection
- Verify the URL is accessible
- Some sites may block automated requests

### Missing Files
- Check the log file for errors
- Verify file permissions in the output directory
- Some files may be protected or require authentication

### Slow Performance
- Reduce the depth parameter
- Use specific URLs instead of full site crawling
- Check your network speed

## Limitations

- Only scrapes content from the same domain as the base URL
- Does not handle JavaScript-rendered content (requires Selenium for that)
- Does not bypass authentication or paywalls
- Respects same-origin policy

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## License

This tool is provided as-is for educational and legitimate web scraping purposes. Always ensure you have permission to scrape a website and comply with its terms of service.

## Disclaimer

This scraper should only be used for legitimate purposes and with permission from the website owner. The authors are not responsible for any misuse of this tool. Always respect website terms of service and robots.txt files.
