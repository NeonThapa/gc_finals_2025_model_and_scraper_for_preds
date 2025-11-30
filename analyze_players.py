import json
from collections import defaultdict
import sys

def analyze_players():
    try:
        with open("matches.json", "r", encoding="utf-8") as f:
            matches = json.load(f)
    except Exception as e:
        with open("player_stats_output.txt", "w") as f:
            f.write(f"Error: {e}")
        return

    target_teams = ["Team Liquid Brazil", "Shopify Rebellion Gold"]
    
    # Structure: stats[team][map] = {"ratings": [], "acs": []}
    stats = defaultdict(lambda: defaultdict(lambda: {"ratings": [], "acs": []}))
    
    found_codes = set()

    for m in matches:
        team_a = m['team_a']
        team_b = m['team_b']
        
        # Only process matches involving our target teams
        if team_a not in target_teams and team_b not in target_teams:
            continue

        for map_data in m['maps']:
            map_name = map_data['map_name']
            
            for p in map_data['players']:
                code = p['team']
                found_codes.add(code)
                stats[code][map_name]["ratings"].append(p['rating'])
                stats[code][map_name]["acs"].append(p['acs'])

    output = []
    output.append(f"Found Team Codes: {found_codes}")
    output.append("\nAverage Player Stats per Map (Rating / ACS):")
    
    for team_code, maps in stats.items():
        output.append(f"\nTeam: {team_code}")
        for map_name in sorted(maps.keys()):
            ratings = maps[map_name]["ratings"]
            acs_list = maps[map_name]["acs"]
            
            if not ratings: continue
            
            avg_rating = sum(ratings) / len(ratings)
            avg_acs = sum(acs_list) / len(acs_list)
            
            output.append(f"  {map_name}: Rating {avg_rating:.2f}, ACS {avg_acs:.0f} (Samples: {len(ratings)})")

    with open("player_stats_output.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(output))

if __name__ == "__main__":
    analyze_players()
