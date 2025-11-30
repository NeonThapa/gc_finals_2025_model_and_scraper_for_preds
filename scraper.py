import requests
from bs4 import BeautifulSoup
from typing import List, Optional
import time
from models import Match, MapStats, PlayerStats

class VLRScraper:
    BASE_URL = "https://www.vlr.gg"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    def get_match_links(self, event_url: str) -> List[str]:
        """Extracts match URLs from the event page."""
        print(f"Fetching event page: {event_url}")
        response = requests.get(event_url, headers=self.HEADERS)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        links = []
        # Look for match links. This selector might need adjustment based on exact page structure
        # VLR event pages usually list matches in cards
        for a in soup.find_all('a', href=True):
            href = a['href']
            # Match links usually follow pattern /<id>/<team-vs-team>
            # We want to avoid other links. 
            # The event page links to matches often have class 'wf-module-item' or similar
            if '/matches/' in event_url and href.startswith('/') and len(href.split('/')) > 2 and href.split('/')[1].isdigit():
                 full_link = self.BASE_URL + href
                 if full_link not in links:
                     links.append(full_link)
            # Alternative: check if it's a match card
            elif a.get('class') and 'wf-module-item' in a.get('class') and href.split('/')[1].isdigit():
                 full_link = self.BASE_URL + href
                 if full_link not in links:
                     links.append(full_link)

        print(f"Found {len(links)} match links.")
        return links

    def get_match_details(self, match_url: str) -> Optional[Match]:
        """Parses a single match page."""
        print(f"Scraping match: {match_url}")
        try:
            response = requests.get(match_url, headers=self.HEADERS)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            # Extract Match Header Info
            match_header = soup.find('div', class_='match-header-vs')
            if not match_header:
                print("Could not find match header")
                return None

            team_names = soup.find_all('div', class_='wf-title-med')
            if len(team_names) >= 2:
                team_a = team_names[0].text.strip()
                team_b = team_names[1].text.strip()
            else:
                team_a = "Unknown"
                team_b = "Unknown"

            score_span = soup.find('div', class_='match-header-vs-score')
            if score_span:
                scores = score_span.find_all('span')
                if len(scores) >= 3: # score : score
                    score_a = int(scores[0].text.strip())
                    score_b = int(scores[2].text.strip())
                else:
                    # sometimes score is just text "2 : 1"
                    score_text = score_span.find('div', class_='js-spoiler').text.strip()
                    parts = score_text.split(':')
                    score_a = int(parts[0].strip())
                    score_b = int(parts[1].strip())
            else:
                score_a = 0
                score_b = 0
            
            match_id = match_url.split('/')[-2] if match_url.endswith('/') else match_url.split('/')[-1] # simplistic ID extraction
            if not match_id.isdigit():
                 match_id = match_url.split('/')[-2]

            match_data = Match(
                id=match_id,
                team_a=team_a,
                team_b=team_b,
                score_team_a=score_a,
                score_team_b=score_b
            )

            # Parse Maps
            # Maps are in div.vm-stats-game
            stats_containers = soup.find_all('div', class_='vm-stats-game')
            
            for container in stats_containers:
                game_id = container.get('data-game-id')
                if game_id == 'all':
                    continue # Skip aggregate stats for now, or handle separately

                # Find map name
                map_header = container.find('div', class_='map')
                if map_header:
                    # Map name is usually in a span or div, text might include "PICK"
                    # Based on HTML: <div class="map"> ... <span>Haven<span class="picked ...">PICK</span></span>
                    map_name_span = map_header.find('span', style="position: relative;")
                    if map_name_span:
                        # Get text only from the first text node if possible, or strip "PICK"
                        map_name = map_name_span.text.replace("PICK", "").strip()
                    else:
                        map_name = "Unknown"
                else:
                    map_name = "Unknown"

                # Map Score
                # Based on HTML: <div class="score ">9 </div> ... <div class="score mod-win">13</div>
                # Need to be careful to associate score with team A/B correctly.
                # The container has two 'team' divs.
                team_divs = container.find_all('div', class_='team')
                map_score_a = 0
                map_score_b = 0
                if len(team_divs) >= 2:
                     score_div_a = team_divs[0].find('div', class_='score')
                     score_div_b = team_divs[1].find('div', class_='score')
                     map_score_a = int(score_div_a.text.strip()) if score_div_a else 0
                     map_score_b = int(score_div_b.text.strip()) if score_div_b else 0

                map_stats = MapStats(
                    map_name=map_name,
                    score_team_a=map_score_a,
                    score_team_b=map_score_b
                )

                # Parse Player Stats Table
                # table class="wf-table-inset mod-overview"
                overview_tables = container.find_all('table', class_='mod-overview')
                for overview_table in overview_tables:
                    rows = overview_table.find('tbody').find_all('tr')
                    for row in rows:
                        player_stats = self._parse_player_row(row)
                        if player_stats:
                            map_stats.players.append(player_stats)
                
                match_data.maps.append(map_stats)

            return match_data

        except Exception as e:
            print(f"Error scraping {match_url}: {e}")
            return None

    def _parse_player_row(self, row) -> Optional[PlayerStats]:
        try:
            # Player Name & Team
            player_div = row.find('td', class_='mod-player')
            name_div = player_div.find('div', class_='text-of')
            name = name_div.text.strip()
            team_div = player_div.find('div', class_='ge-text-light')
            team = team_div.text.strip() if team_div else "Unknown"

            # Agent
            agent_td = row.find('td', class_='mod-agents')
            img = agent_td.find('img')
            agent = img['title'] if img else "Unknown"

            # Stats columns
            # The columns are standard, but let's rely on order or class if possible.
            # Classes: mod-stat
            stats = row.find_all('td', class_='mod-stat')
            
            # Mapping based on standard VLR table layout (index in mod-stat list)
            # 0: Rating (R)
            # 1: ACS
            # 2: Kills (mod-vlr-kills)
            # 3: Deaths (mod-vlr-deaths)
            # 4: Assists (mod-vlr-assists)
            # 5: +/- (mod-kd-diff)
            # 6: KAST
            # 7: ADR (mod-combat) - wait, check HTML
            # 8: HS%
            # 9: FK (mod-fb)
            # 10: FD (mod-fd)
            # 11: FK/FD Diff (mod-fk-diff)
            
            # Let's verify with HTML classes where possible
            
            def get_text(idx):
                if idx < len(stats):
                    return stats[idx].find('span', class_='mod-both').text.strip()
                return "0"

            # Helper to clean numbers (remove %, handle empty)
            def clean_num(txt):
                if not txt or txt == '-': return 0
                return txt.replace('%', '')

            rating = float(clean_num(get_text(0)))
            acs = int(clean_num(get_text(1)))
            
            # K/D/A have specific classes
            k_cell = row.find('td', class_='mod-vlr-kills')
            kills = int(clean_num(k_cell.find('span', class_='mod-both').text.strip())) if k_cell else 0
            
            d_cell = row.find('td', class_='mod-vlr-deaths')
            # Deaths format is often / 17 /
            deaths_txt = d_cell.find('span', class_='mod-both').text.strip() if d_cell else "0"
            deaths = int(clean_num(deaths_txt.replace('/', '').strip()))
            
            a_cell = row.find('td', class_='mod-vlr-assists')
            assists = int(clean_num(a_cell.find('span', class_='mod-both').text.strip())) if a_cell else 0

            pm_cell = row.find('td', class_='mod-kd-diff')
            pm = int(clean_num(pm_cell.find('span', class_='mod-both').text.strip())) if pm_cell else 0

            # KAST is usually next after +/-
            kast = get_text(6) # 6th mod-stat? 
            # Let's count indices carefully from HTML
            # 0: R
            # 1: ACS
            # 2: K (has class)
            # 3: D (has class)
            # 4: A (has class)
            # 5: +/- (has class)
            # 6: KAST
            # 7: ADR (mod-combat?? No, ADR is usually separate)
            # Wait, looking at HTML:
            # <td class="mod-stat"> ... R ... </td> (0)
            # <td class="mod-stat"> ... ACS ... </td> (1)
            # <td class="mod-stat mod-vlr-kills"> ... </td> (2)
            # <td class="mod-stat mod-vlr-deaths"> ... </td> (3)
            # <td class="mod-stat mod-vlr-assists"> ... </td> (4)
            # <td class="mod-stat mod-kd-diff"> ... </td> (5)
            # <td class="mod-stat"> ... KAST ... </td> (6)
            # <td class="mod-stat"> ... ADR ... </td> (7) -- wait, HTML line 5120 has class "mod-combat" inside span?
            # <td class="mod-stat"> ... HS% ... </td> (8)
            # <td class="mod-stat mod-fb"> ... </td> (9)
            # <td class="mod-stat mod-fd"> ... </td> (10)
            # <td class="mod-stat mod-fk-diff"> ... </td> (11)

            kast = get_text(6)
            adr = float(clean_num(get_text(7)))
            hs_percent = get_text(8)
            
            fk_cell = row.find('td', class_='mod-fb')
            fk = int(clean_num(fk_cell.find('span', class_='mod-both').text.strip())) if fk_cell else 0
            
            fd_cell = row.find('td', class_='mod-fd')
            fd = int(clean_num(fd_cell.find('span', class_='mod-both').text.strip())) if fd_cell else 0
            
            fk_diff_cell = row.find('td', class_='mod-fk-diff')
            fk_fd_diff = int(clean_num(fk_diff_cell.find('span', class_='mod-both').text.strip())) if fk_diff_cell else 0

            return PlayerStats(
                name=name,
                team=team,
                agent=agent,
                rating=rating,
                acs=acs,
                kills=kills,
                deaths=deaths,
                assists=assists,
                plus_minus=pm,
                kast=kast,
                adr=adr,
                hs_percent=hs_percent,
                fk=fk,
                fd=fd,
                fk_fd_diff=fk_fd_diff
            )

        except Exception as e:
            print(f"Error parsing player row: {e}")
            return None
