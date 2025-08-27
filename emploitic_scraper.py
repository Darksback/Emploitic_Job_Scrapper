import requests
import csv
import json
from datetime import datetime
import time
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EmploiticScraper:
    def __init__(self):
        self.base_url = "https://emploitic.com/api/v4/jobs"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def get_jobs_page(self, page: int = 1, page_size: int = 100) -> Dict[str, Any]:
        """Fetch a single page of jobs from the API"""
        params = {
            'sort[0]': 'publishedAt_timestamp:desc',
            'pagination[page]': page,
            'pagination[pageSize]': page_size
        }
        
        try:
            response = self.session.get(self.base_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching page {page}: {e}")
            return None
    
    def parse_job(self, job: Dict[str, Any]) -> Dict[str, Any]:
        """Parse a single job entry and extract relevant information"""
        try:
            # Extract basic job information
            parsed_job = {
                'job_title': self._clean_text(job.get('title', '')),
                'job_alias': job.get('alias', ''),
                'company_name': self._clean_text(job.get('company', {}).get('name', '') if job.get('company') else ''),
                'company_sector': self._clean_text(job.get('company', {}).get('sector', {}).get('label', '') if job.get('company', {}).get('sector') else ''),
                'location': self._extract_locations(job),
                'contract_type': self._extract_contract_types(job),
                'experience_years': self._extract_experience_years(job),
                'education_level': self._extract_education_levels(job),
                'job_level': self._extract_job_levels(job),
                'profession': self._extract_professions(job),
                'work_mode': job.get('workMode', ''),
                'open_positions': job.get('openPositions', 1),
                'published_at': job.get('publishedAt', ''),
                'is_anonymous': job.get('isAnonymous', False),
                'description': self._clean_description(job.get('description', '')),
                'criteria_summary': self._extract_criteria_summary(job)
            }
            return parsed_job
        except Exception as e:
            logger.error(f"Error parsing job {job.get('title', 'Unknown')}: {e}")
            return {}
    
    def _clean_text(self, text: str) -> str:
        """Clean text and properly decode French characters"""
        if not text:
            return ''
        
        # Check if the text already contains proper French characters
        # If it does, don't apply any encoding fixes
        if any(char in text for char in ['é', 'è', 'à', 'â', 'ê', 'î', 'ô', 'û', 'ç', 'á', 'í', 'ó', 'ú', 'ñ', 'ä', 'ë', 'ï', 'ö', 'ü', 'å', 'æ', 'ø']):
            return text
        
        # Check if the text contains garbled characters (like Ã© -> é)
        # This happens when UTF-8 text is incorrectly decoded as Latin-1
        if any(garbled in text for garbled in ['Ã©', 'Ã©', 'Ã¨', 'Ã ', 'Ã¢', 'Ãª', 'Ã®', 'Ã´', 'Ã»', 'Ã§']):
            try:
                # Method: encode as latin-1, decode as utf-8
                # This reverses the double-encoding that causes Ã© instead of é
                cleaned_text = text.encode('latin-1').decode('utf-8')
                return cleaned_text
            except (UnicodeEncodeError, UnicodeDecodeError):
                pass
        
        # Try Unicode escape sequences
        try:
            import codecs
            cleaned_text = codecs.decode(text, 'unicode_escape')
            return cleaned_text
        except (UnicodeDecodeError, ValueError):
            pass
        
        # If all else fails, use manual replacement for common French characters
        unicode_map = {
            '\\u00e9': 'é',  # é
            '\\u00e8': 'è',  # è
            '\\u00e0': 'à',  # à
            '\\u00e2': 'â',  # â
            '\\u00ea': 'ê',  # ê
            '\\u00ee': 'î',  # î
            '\\u00f4': 'ô',  # ô
            '\\u00fb': 'û',  # û
            '\\u00e7': 'ç',  # ç
            '\\u00e1': 'á',  # á
            '\\u00ed': 'í',  # í
            '\\u00f3': 'ó',  # ó
            '\\u00fa': 'ú',  # ú
            '\\u00f1': 'ñ',  # ñ
            '\\u00e4': 'ä',  # ä
            '\\u00eb': 'ë',  # ë
            '\\u00ef': 'ï',  # ï
            '\\u00f6': 'ö',  # ö
            '\\u00fc': 'ü',  # ü
            '\\u00e5': 'å',  # å
            '\\u00e6': 'æ',  # æ
            '\\u00f8': 'ø',  # ø
        }
        
        cleaned_text = text
        for unicode_seq, char in unicode_map.items():
            cleaned_text = cleaned_text.replace(unicode_seq, char)
        
        return cleaned_text
    
    def _extract_locations(self, job: Dict[str, Any]) -> str:
        """Extract and format location information"""
        locations = job.get('criteria', {}).get('location', [])
        if locations:
            location_labels = [self._clean_text(loc.get('label', '')) for loc in locations]
            return ', '.join(location_labels)
        return ''
    
    def _extract_contract_types(self, job: Dict[str, Any]) -> str:
        """Extract and format contract type information"""
        contract_types = job.get('criteria', {}).get('contractType', [])
        if contract_types:
            contract_labels = [self._clean_text(ct.get('label', '')) for ct in contract_types]
            return ', '.join(contract_labels)
        return ''
    
    def _extract_experience_years(self, job: Dict[str, Any]) -> str:
        """Extract and format experience years information"""
        experience = job.get('criteria', {}).get('experienceYears', [])
        if experience:
            experience_labels = [self._clean_text(exp.get('label', '')) for exp in experience]
            return ', '.join(experience_labels)
        return ''
    
    def _extract_education_levels(self, job: Dict[str, Any]) -> str:
        """Extract and format education level information"""
        education = job.get('criteria', {}).get('educationLevel', [])
        if education:
            education_labels = [self._clean_text(edu.get('label', '')) for edu in education]
            return ', '.join(education_labels)
        return ''
    
    def _extract_job_levels(self, job: Dict[str, Any]) -> str:
        """Extract and format job level information"""
        levels = job.get('criteria', {}).get('jobLevel', [])
        if levels:
            level_labels = [self._clean_text(level.get('label', '')) for level in levels]
            return ', '.join(level_labels)
        return ''
    
    def _extract_professions(self, job: Dict[str, Any]) -> str:
        """Extract and format profession information"""
        professions = job.get('criteria', {}).get('profession', [])
        if professions:
            profession_labels = [self._clean_text(prof.get('label', '')) for prof in professions]
            return ', '.join(profession_labels)
        return ''
    
    def _clean_description(self, description: str) -> str:
        """Clean HTML tags and escape characters from description"""
        if not description:
            return ''
        
        # Remove HTML tags and decode HTML entities
        import re
        import codecs
        
        # Remove HTML tags
        clean_text = re.sub(r'<[^>]+>', '', description)
        
        # Check if the text already contains proper French characters
        # If it does, don't apply any encoding fixes
        if any(char in clean_text for char in ['é', 'è', 'à', 'â', 'ê', 'î', 'ô', 'û', 'ç', 'á', 'í', 'ó', 'ú', 'ñ', 'ä', 'ë', 'ï', 'ö', 'ü', 'å', 'æ', 'ø']):
            pass  # Text is already correct, no need to fix
        else:
            # Check if the text contains garbled characters (like Ã© -> é)
            # This happens when UTF-8 text is incorrectly decoded as Latin-1
            if any(garbled in clean_text for garbled in ['Ã©', 'Ã©', 'Ã¨', 'Ã ', 'Ã¢', 'Ãª', 'Ã®', 'Ã´', 'Ã»', 'Ã§']):
                try:
                    # Method: encode as latin-1, decode as utf-8
                    # This reverses the double-encoding that causes Ã© instead of é
                    clean_text = clean_text.encode('latin-1').decode('utf-8')
                except (UnicodeEncodeError, UnicodeDecodeError):
                    pass
            
            # Try Unicode escape sequences
            try:
                # Handle Unicode escape sequences like \u00e9 (é)
                clean_text = codecs.decode(clean_text, 'unicode_escape')
            except (UnicodeDecodeError, ValueError):
                # If that fails, try manual replacement for common French characters
                unicode_map = {
                    '\\u00e9': 'é',  # é
                    '\\u00e8': 'è',  # è
                    '\\u00e0': 'à',  # à
                    '\\u00e2': 'â',  # â
                    '\\u00ea': 'ê',  # ê
                    '\\u00ee': 'î',  # î
                    '\\u00f4': 'ô',  # ô
                    '\\u00fb': 'û',  # û
                    '\\u00e7': 'ç',  # ç
                    '\\u00e1': 'á',  # á
                    '\\u00ed': 'í',  # í
                    '\\u00f3': 'ó',  # ó
                    '\\u00fa': 'ú',  # ú
                    '\\u00f1': 'ñ',  # ñ
                    '\\u00e4': 'ä',  # ä
                    '\\u00eb': 'ë',  # ë
                    '\\u00ef': 'ï',  # ï
                    '\\u00f6': 'ö',  # ö
                    '\\u00fc': 'ü',  # ü
                    '\\u00e5': 'å',  # å
                    '\\u00e6': 'æ',  # æ
                    '\\u00f8': 'ø',  # ø
                }
                
                for unicode_seq, char in unicode_map.items():
                    clean_text = clean_text.replace(unicode_seq, char)
        
        # Decode other common HTML entities
        clean_text = clean_text.replace('\\u003c', '<').replace('\\u003e', '>')
        clean_text = clean_text.replace('\\u0026nbsp;', ' ')
        clean_text = clean_text.replace('\\u003cp\\u003e', '\n').replace('\\u003c/p\\u003e', '')
        clean_text = clean_text.replace('\\u003cul\\u003e', '\n').replace('\\u003c/ul\\u003e', '')
        clean_text = clean_text.replace('\\u003cli\\u003e', '• ').replace('\\u003c/li\\u003e', '')
        
        # Clean up extra whitespace
        clean_text = re.sub(r'\n\s*\n', '\n', clean_text)
        clean_text = clean_text.strip()
        
        return clean_text
    
    def _extract_criteria_summary(self, job: Dict[str, Any]) -> str:
        """Create a summary of all criteria for easy reference"""
        criteria = job.get('criteria', {})
        summary_parts = []
        
        if criteria.get('alternativeCompanyName'):
            summary_parts.append(f"Company: {self._clean_text(criteria['alternativeCompanyName'])}")
        
        if criteria.get('salary'):
            summary_parts.append(f"Salary: {self._clean_text(criteria['salary'])}")
        
        if criteria.get('languages'):
            languages = [self._clean_text(lang.get('label', '')) for lang in criteria['languages']]
            summary_parts.append(f"Languages: {', '.join(languages)}")
        
        return ' | '.join(summary_parts)
    
    def scrape_all_jobs(self, max_pages: int = None) -> List[Dict[str, Any]]:
        """Scrape all available jobs from the API"""
        all_jobs = []
        page = 1
        
        logger.info("Starting job scraping...")
        
        while True:
            logger.info(f"Fetching page {page}...")
            data = self.get_jobs_page(page)
            
            if not data or 'results' not in data:
                logger.warning(f"No data received for page {page}")
                break
            
            jobs = data['results']
            if not jobs:
                logger.info(f"No more jobs found on page {page}")
                break
            
            # Parse jobs on this page
            for job in jobs:
                parsed_job = self.parse_job(job)
                if parsed_job:
                    all_jobs.append(parsed_job)
            
            logger.info(f"Page {page}: {len(jobs)} jobs processed. Total so far: {len(all_jobs)}")
            
            # Check pagination info
            pagination = data.get('pagination', {})
            total_pages = pagination.get('totalPages', 1)
            current_page = pagination.get('page', page)
            
            logger.info(f"Page {current_page} of {total_pages}")
            
            # Check if we should continue
            if max_pages and page >= max_pages:
                logger.info(f"Reached maximum page limit ({max_pages})")
                break
            
            if current_page >= total_pages:
                logger.info("Reached last page")
                break
            
            page += 1
            
            # Add a small delay to be respectful to the API
            time.sleep(0.5)
        
        logger.info(f"Scraping completed. Total jobs collected: {len(all_jobs)}")
        return all_jobs
    
    def save_to_csv(self, jobs: List[Dict[str, Any]], filename: str = None) -> str:
        """Save jobs data to CSV file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"emploitic_jobs_{timestamp}.csv"
        
        try:
            # Use UTF-8 with BOM for better Excel compatibility
            with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
                if not jobs:
                    logger.warning("No jobs to save")
                    return filename
                
                # Get fieldnames from the first job
                fieldnames = list(jobs[0].keys())
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for job in jobs:
                    writer.writerow(job)
            
            logger.info(f"Successfully saved {len(jobs)} jobs to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error saving to CSV: {e}")
            raise
    
    def get_job_statistics(self, jobs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate statistics about the scraped jobs"""
        if not jobs:
            return {}
        
        stats = {
            'total_jobs': len(jobs),
            'companies': len(set(job['company_name'] for job in jobs if job['company_name'])),
            'locations': len(set(job['location'] for job in jobs if job['location'])),
            'contract_types': {},
            'experience_levels': {},
            'education_levels': {},
            'work_modes': {},
            'top_companies': {},
            'top_locations': {}
        }
        
        # Count various categories
        for job in jobs:
            # Contract types
            if job['contract_type']:
                for ct in job['contract_type'].split(', '):
                    stats['contract_types'][ct] = stats['contract_types'].get(ct, 0) + 1
            
            # Experience levels
            if job['experience_years']:
                for exp in job['experience_years'].split(', '):
                    stats['experience_levels'][exp] = stats['experience_levels'].get(exp, 0) + 1
            
            # Education levels
            if job['education_level']:
                for edu in job['education_level'].split(', '):
                    stats['education_levels'][edu] = stats['education_levels'].get(edu, 0) + 1
            
            # Work modes
            if job['work_mode']:
                stats['work_modes'][job['work_mode']] = stats['work_modes'].get(job['work_mode'], 0) + 1
            
            # Company counts
            if job['company_name']:
                stats['top_companies'][job['company_name']] = stats['top_companies'].get(job['company_name'], 0) + 1
            
            # Location counts
            if job['location']:
                for loc in job['location'].split(', '):
                    stats['top_locations'][loc] = stats['top_locations'].get(loc, 0) + 1
        
        # Sort top companies and locations
        stats['top_companies'] = dict(sorted(stats['top_companies'].items(), key=lambda x: x[1], reverse=True)[:10])
        stats['top_locations'] = dict(sorted(stats['top_locations'].items(), key=lambda x: x[1], reverse=True)[:10])
        
        return stats

def main():
    """Main function to run the scraper"""
    scraper = EmploiticScraper()
    
    try:
        # Scrape all jobs (you can limit pages by setting max_pages parameter)
        print("Starting Emploitic job scraper...")
        jobs = scraper.scrape_all_jobs(max_pages=5)  # Limit to 5 pages for testing
        
        if jobs:
            # Save to CSV
            csv_filename = scraper.save_to_csv(jobs)
            print(f"\nJobs saved to: {csv_filename}")
            
            # Generate and display statistics
            stats = scraper.get_job_statistics(jobs)
            print(f"\n=== SCRAPING STATISTICS ===")
            print(f"Total jobs scraped: {stats['total_jobs']}")
            print(f"Unique companies: {stats['companies']}")
            print(f"Unique locations: {stats['locations']}")
            
            print(f"\nTop 5 companies:")
            for company, count in list(stats['top_companies'].items())[:5]:
                print(f"  {company}: {count} jobs")
            
            print(f"\nTop 5 locations:")
            for location, count in list(stats['top_locations'].items())[:5]:
                print(f"  {location}: {count} jobs")
            
            print(f"\nContract types:")
            for contract, count in stats['contract_types'].items():
                print(f"  {contract}: {count} jobs")
            
            print(f"\nWork modes:")
            for mode, count in stats['work_modes'].items():
                print(f"  {mode}: {count} jobs")
                
        else:
            print("No jobs were scraped.")
            
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
