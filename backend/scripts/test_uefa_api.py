import urllib.request
import json
import re

def test_uefa():
    req = urllib.request.Request(
        "https://www.uefa.com/uefachampionsleague/draws/",
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
            print("HTML length:", len(html))
            
            # Check if any team names appear in the HTML
            teams_to_check = ["Real Madrid", "Paris", "Bayern", "Galatasaray", "Manchester City"]
            for t in teams_to_check:
                found = t.lower() in html.lower()
                print(f"Team '{t}' in HTML:", found)
                
            # Look for API endpoints in the page source
            api_matches = re.findall(r'https?://[a-zA-Z0-9\.\-_/]+(?:api|draw|match|comp)[a-zA-Z0-9\.\-_/]*', html)
            print("\nAPI URLs found in page:")
            for url in set(api_matches):
                print(" -", url)
    except Exception as e:
        print("Error fetching UEFA page:", e)

if __name__ == "__main__":
    test_uefa()
