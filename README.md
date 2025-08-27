# Emploitic Job Scraper

A Python script to scrape job listings from the Emploitic API and export them to CSV format.

## Features

- **Comprehensive Data Extraction**: Extracts detailed job information including:
  - Job title and alias
  - Company name and sector
  - Location information
  - Contract type (CDI, CDD, etc.)
  - Experience requirements
  - Education level requirements
  - Job level (Junior, Senior, etc.)
  - Profession category
  - Work mode (onsite, remote, hybrid)
  - Number of open positions
  - Publication date
  - Job description (cleaned of HTML tags)
  - Additional criteria summary

- **Pagination Support**: Automatically handles multiple pages of results
- **Rate Limiting**: Includes delays between requests to be respectful to the API
- **Error Handling**: Robust error handling and logging
- **Statistics Generation**: Provides insights about the scraped data
- **CSV Export**: Clean, organized CSV output with proper encoding

## Installation

1. **Clone or download the files** to your local machine
2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

Run the scraper with default settings (scrapes first 5 pages):

```bash
python emploitic_scraper.py
```

### Customizing the Scraper

You can modify the script to:
- Change the number of pages to scrape by modifying the `max_pages` parameter in the `main()` function
- Adjust the delay between requests by changing the `time.sleep(0.5)` value
- Modify the CSV filename format
- Add additional data fields to extract

### Example Output

The script will create a CSV file with the following columns:
- `job_title`: The job position title
- `company_name`: Company offering the position
- `company_sector`: Industry sector of the company
- `location`: Job location(s)
- `contract_type`: Type of employment contract
- `experience_years`: Required years of experience
- `education_level`: Required education level
- `job_level`: Seniority level of the position
- `profession`: Professional category
- `work_mode`: Work arrangement (onsite/remote/hybrid)
- `open_positions`: Number of available positions
- `published_at`: When the job was posted
- `is_anonymous`: Whether the company name is hidden
- `description`: Cleaned job description
- `criteria_summary`: Additional criteria information

## API Endpoint

The scraper uses the Emploitic API endpoint:
```
https://emploitic.com/api/v4/jobs?sort[0]=publishedAt_timestamp:desc&pagination[page]=1&pagination[pageSize]=100
```

## Features

### Data Cleaning
- Removes HTML tags from job descriptions
- Decodes HTML entities and escape characters
- Formats lists and paragraphs for better readability
- Handles special characters properly

### Statistics and Analytics
The scraper provides comprehensive statistics including:
- Total number of jobs scraped
- Unique companies and locations
- Distribution of contract types
- Experience level breakdowns
- Education requirement analysis
- Top companies by job count
- Top locations by job count

### Error Handling
- Network request error handling
- JSON parsing error handling
- Individual job parsing error handling
- Comprehensive logging for debugging

## Customization

### Adding New Fields
To extract additional data fields, modify the `parse_job()` method in the `EmploiticScraper` class.

### Changing Output Format
Modify the `save_to_csv()` method to change the output format or add additional processing.

### Rate Limiting
Adjust the `time.sleep(0.5)` value in the `scrape_all_jobs()` method to control request frequency.

## Notes

- The script includes a 0.5-second delay between API requests to be respectful to the server
- By default, it limits to 5 pages for testing purposes
- The CSV file is saved with a timestamp in the filename to avoid overwriting
- All text is properly encoded in UTF-8 for international character support

## Legal and Ethical Considerations

- This scraper is for educational and research purposes
- Respect the website's robots.txt and terms of service
- Include reasonable delays between requests
- Don't overload the server with excessive requests
- Use the data responsibly and in accordance with applicable laws

## Troubleshooting

### Common Issues

1. **Import Errors**: Make sure you have installed the required packages with `pip install -r requirements.txt`
2. **Network Errors**: Check your internet connection and firewall settings
3. **Permission Errors**: Ensure you have write permissions in the current directory for CSV output
4. **Encoding Issues**: The script uses UTF-8 encoding - ensure your system supports it

### Getting Help

If you encounter issues:
1. Check the console output for error messages
2. Review the logging information
3. Verify the API endpoint is accessible
4. Check your network configuration

## License

This project is provided as-is for educational purposes. Please use responsibly and in accordance with the target website's terms of service.
