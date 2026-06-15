import requests
from bs4 import BeautifulSoup

def fetch_company_news(company_name, limit=100):
    """
    Scrapes the live Google News RSS feed for the target brand/company.
    Now defaults to pulling up to 100 articles to provide enough data for a chart.
    """
    url = f"https://news.google.com/rss/search?q={company_name}+when:7d"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, "xml")
        
        # Grab up to 100 items instead of 10
        items = soup.find_all("item")[:limit]
        
        news_data = []
        for item in items:
            raw_desc = item.description.text if item.description else ""
            clean_desc = BeautifulSoup(raw_desc, "html.parser").text
            
            news_data.append({
                "title": item.title.text,
                "published_date": item.pubDate.text, # We will keep the full date string here
                "content": clean_desc,
                "url": item.link.text
            })
            
        return news_data
    except Exception as e:
        print(f"Error executing data ingestion: {e}")
        return []