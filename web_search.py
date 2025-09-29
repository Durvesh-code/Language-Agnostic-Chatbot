# web_search.py (Using OpenRouter and GPT-3.5 Turbo)
import os
import time
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from dotenv import load_dotenv
import hashlib
from googleapiclient.discovery import build
import openai # <-- IMPORT OPENAI LIBRARY

# --- Configuration & Helpers (no changes needed) ---
IMAGE_FOLDER = 'static/scraped_images'; os.makedirs(IMAGE_FOLDER, exist_ok=True); load_dotenv()
def _download_image(url):
    try:
        response = requests.get(url, stream=True, timeout=10)
        if response.status_code == 200 and 'image' in response.headers.get('content-type', ''):
            filename = os.path.basename(urlparse(url).path);
            if not filename or len(filename) > 100:
                _, ext = os.path.splitext(filename); filename = hashlib.md5(url.encode()).hexdigest() + (ext if ext else ".jpg")
            filepath = os.path.join(IMAGE_FOLDER, filename);
            with open(filepath, 'wb') as f: f.write(response.content)
            web_path = filepath.replace('\\', '/'); return f"/{web_path}"
    except: return None

# --- NEW: Function to use OpenRouter API ---
def _summarize_with_openrouter(text_content, query):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key: return "Error: OpenRouter API key not configured in .env file."

    # Create an OpenAI client pointed at the OpenRouter API
    client = openai.OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    prompt = f"""Based on the scraped text below, answer the user's question.

    User Question: {query}

    Scraped Text:
    ---
    {text_content[:4000]}
    ---

    Answer:"""
    
    try:
        print("INFO: Generating response with OpenRouter (GPT-3.5 Turbo)...")
        completion = client.chat.completions.create(
            model="openai/gpt-3.5-turbo", # Model you requested
            messages=[
                {"role": "system", "content": "You are a helpful college information assistant."},
                {"role": "user", "content": prompt},
            ],
        )
        return completion.choices[0].message.content
    except Exception as e:
        print(f"OpenRouter API Error: {e}")
        return "There was an issue generating a response with the AI model."

def _perform_google_api_search(query):
    api_key, search_engine_id = os.getenv("GOOGLE_API_KEY"), os.getenv("CUSTOM_SEARCH_ENGINE_ID")
    if not api_key or not search_engine_id: return None
    if "cx=" in search_engine_id: search_engine_id = search_engine_id.split('cx=')[-1]
    try:
        service = build("customsearch", "v1", developerKey=api_key)
        result = service.cse().list(q=query, cx=search_engine_id, num=5).execute()
        if 'items' in result and result['items']:
            for item in result['items']:
                url = item['link']
                if not url.lower().endswith('.pdf'): return url
        return None
    except: return None

def get_web_search_answer(query, target_site):
    target_url = None
    try:
        with open('faculty_database.json', 'r') as f: data = json.load(f)
        query_words = query.lower().split()
        for faculty in data:
            if all(word in ' '.join(faculty['search_terms']) for word in query_words):
                target_url = faculty['url']; print(f"✅ Found in local DB: {target_url}"); break
    except: pass
    if not target_url:
        print("INFO: Not in local DB. Trying Google Custom Search API.")
        target_url = _perform_google_api_search(query)
    if not target_url:
        return {"answer": f"I performed multiple searches but could not find any information about '{query}'.", "images": []}
    
    chrome_options = Options(); chrome_options.add_argument("--headless")
    service = Service(ChromeDriverManager().install()); driver = webdriver.Chrome(service=service, options=chrome_options)
    try:
        print(f"🌐 Scraping: {target_url}"); driver.get(target_url); time.sleep(3)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        if soup.header: soup.header.decompose()
        if soup.footer: soup.footer.decompose()
        image_paths = []
        for img in soup.find_all('img')[:3]:
            src = img.get('src')
            if src and 'logo' not in src.lower():
                full_url = urljoin(target_url, src)
                local_path = _download_image(full_url)
                if local_path: image_paths.append(local_path)
        text_content = ' '.join(soup.stripped_strings)
        if not text_content or len(text_content) < 50:
            return {"answer": "The page was found, but it appears to be empty.", "images": image_paths}
        
        # Call the new OpenRouter function
        answer = _summarize_with_openrouter(text_content, query)
        
        return {"answer": answer, "images": image_paths}
    except Exception as e:
        return {"answer": f"I found a page but failed to scrape it: {e}", "images": []}
    finally:
        if driver: driver.quit()