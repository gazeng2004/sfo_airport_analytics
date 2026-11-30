import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, unquote
from pathlib import Path
import re

download_dir = Path("../data/raw")
download_dir.mkdir(parents=True, exist_ok=True)

url_2020s = "https://www.flysfo.com/about/media/facts-statistics/air-traffic-statistics"
url_2010s = "https://www.flysfo.com/about/media/facts-statistics/air-traffic-statistics-archive-1999-2020"

headers = {
    "User-Agent": "Mozilla/5.0"
}

month_dict = {
    "01": "Jan", "02": "Feb", "03": "Mar",
    "04": "Apr", "05": "May", "06": "Jun",
    "07": "Jul", "08": "Aug", "09": "Sep",
    "10": "Oct", "11": "Nov", "12": "Dec"
}

def get_pdf_links():
    pdf_links = []
    
    for url in [url_2020s, url_2010s]:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        for link in soup.find_all("a", href=True):
            href = link["href"]
            decoded_href = unquote(href).lower()
            if ".pdf" not in decoded_href:
                continue
            if (
                "air traffic" in decoded_href
                or "air_traffic" in decoded_href
                or re.search(r"as\d{6}\.pdf$", decoded_href)
            ):
                pdf_url = urljoin(url, href)
                if pdf_url not in pdf_links:
                    pdf_links.append(pdf_url)
    return pdf_links

def download_pdfs(pdf_links, start_year, end_year):
    for pdf_url in pdf_links:
        original_name = Path(
            unquote(urlparse(pdf_url).path)
        ).stem

        match = re.search(
            r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*[^\d]*(20\d{2})",
            original_name,
            re.IGNORECASE
        )
        if match:
            month, year = match.groups()
            month = month[:3].capitalize()
        else:
            match = re.search(
                r"(?<!\d)(0[1-9]|1[0-2])(20\d{2})(?!\d)",
                original_name
            )
            if match:
                month, year = match.groups()
                month = month_dict[month]
            else:
                match = re.search(
                    r"(20\d{2})(0[1-9]|1[0-2])(?!\d)",
                    original_name
                )
                if match:
                    year, month = match.groups()
                    month = month_dict[month]
                else:
                    print(f"Could not identify date: {original_name}")
                    continue

        year = int(year)

        if not start_year <= year <= end_year:
            continue

        filename = f"sfo_air_traffic_{year}_{month}.pdf"
        file_path = download_dir / filename

        if file_path.exists():
            print(f"Already exists: {filename}")
            continue

        try:
            response = requests.get(
                pdf_url,
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            if not response.content.startswith(b"%PDF"):
                print(f"Not a valid PDF: {filename}")
                continue
            file_path.write_bytes(response.content)
            print(f"Downloaded: {filename}")
        except requests.exceptions.RequestException as e:
            print(f"Failed: {filename} | {e}")

if __name__ == "__main__":
    pdf_links = get_pdf_links()
    print(f"Total reports found: {len(pdf_links)}")
    download_pdfs(pdf_links)