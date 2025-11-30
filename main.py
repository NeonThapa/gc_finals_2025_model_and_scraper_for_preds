import json
import time
from dataclasses import asdict
from scraper import VLRScraper

def main():
    event_url = "https://www.vlr.gg/event/matches/2596/game-changers-2025-championship-seoul/?series_id=5066"
    scraper = VLRScraper()
    
    print("Starting VLR.gg scraper...")
    match_links = scraper.get_match_links(event_url)
    
    all_matches = []
    
    for i, link in enumerate(match_links):
        print(f"Processing match {i+1}/{len(match_links)}: {link}")
        match_data = scraper.get_match_details(link)
        if match_data:
            all_matches.append(asdict(match_data))
        
        time.sleep(1) # Be polite
        
    output_file = "matches.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_matches, f, indent=4, ensure_ascii=False)
        
    print(f"Scraping complete. Data saved to {output_file}")

if __name__ == "__main__":
    main()
