# build_faculty_db.py (Final Version with Smarter Stopping)
import os
import json
import time
import requests
from bs4 import BeautifulSoup
import logging

# Setup logging to see progress clearly
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
DB_FILE = 'faculty_database.json'

def build_faculty_database():
    """
    Scans for faculty, handles empty pages correctly, and saves results to a JSON file.
    """
    base_url = "https://www.svkmnmimsgu.ac.in/view-faculty-"
    all_faculty_data = []
    
    start_id = 1
    # We'll let the script stop automatically instead of setting a hard end_id
    current_id = start_id 
    consecutive_failures = 0
    # Stop after 20 consecutive pages that are either errors or empty
    FAILURE_LIMIT = 20 

    logger.info(f"Starting scan for faculty from ID {start_id}...")

    while consecutive_failures < FAILURE_LIMIT:
        url = base_url + str(current_id)
        
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for the heading that contains the name
                name_tag = soup.find('h3')

                # --- NEW, SMARTER LOGIC ---
                if name_tag and name_tag.text.strip():
                    # If a name is found, it's a success! Reset the failure counter.
                    consecutive_failures = 0
                    
                    name = name_tag.text.strip()
                    name_variations = [name, name.lower()] + name.lower().split()
                    
                    faculty_info = {
                        'id': current_id,
                        'name': name,
                        'url': url,
                        'search_terms': list(set(name_variations))
                    }
                    all_faculty_data.append(faculty_info)
                    logger.info(f"✅ SUCCESS: Found Faculty -> {name} (ID: {current_id})")
                else:
                    # If the page exists but has no name, count it as a failure.
                    consecutive_failures += 1
                    logger.warning(f"  -> Page exists at ID {current_id}, but it's empty. Failures: {consecutive_failures}/{FAILURE_LIMIT}")
            else:
                 # If the page gives a 404 or other error, count it as a failure.
                 consecutive_failures += 1
                 logger.info(f"  -> No page found at ID {current_id}. Failures: {consecutive_failures}/{FAILURE_LIMIT}")

            time.sleep(0.1)
            current_id += 1

        except requests.RequestException as e:
            consecutive_failures += 1
            logger.error(f"  -> Connection error at {url}. Failures: {consecutive_failures}/{FAILURE_LIMIT}. Error: {e}")
            current_id += 1
            continue
            
    # --- File Saving Logic ---
    logger.info("Scraping process finished.")
    
    if not all_faculty_data:
        logger.warning("WARNING: No faculty members were found. The JSON file was not created.")
        return

    try:
        logger.info(f"Saving {len(all_faculty_data)} records to '{DB_FILE}'...")
        with open(DB_FILE, 'w') as f:
            json.dump(all_faculty_data, f, indent=4)
        logger.info(f"✅ SUCCESS: The '{DB_FILE}' file has been created.")
    except Exception as e:
        logger.error(f"FATAL ERROR: Could not write the file. Error: {e}")


if __name__ == "__main__":
    build_faculty_database()