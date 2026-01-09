from bs4 import BeautifulSoup
 
def extract_text_from_html_bytes(file_bytes):
    try:
        soup = BeautifulSoup(file_bytes, "html.parser")
        for tag in soup(["script", "style", "header", "footer", "nav", "aside"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)
    except Exception as e:
        print(f"Error extracting HTML: {e}")
        return None