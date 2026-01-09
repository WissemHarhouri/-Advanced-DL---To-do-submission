import requests
from bs4 import BeautifulSoup
 
def fetch_and_extract_text_from_url(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=15, allow_redirects=True)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        doc_name = soup.title.string.strip() if soup.title else url
        for tag in soup(["script", "style", "header", "footer", "nav", "aside", "form", "meta", "link"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True), doc_name
    except Exception as e:
        print(f"Error fetching/extracting URL '{url}': {e}")
        return None, None
 