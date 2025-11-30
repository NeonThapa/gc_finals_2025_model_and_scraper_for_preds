import json
import sys

def analyze():
    try:
        with open("matches.json", "r", encoding="utf-8") as f:
            matches = json.load(f)
    except Exception as e:
        with open("analysis_output.txt", "w") as f:
            f.write(f"Error loading matches.json: {e}")
        return

    maps = set()
    tlv_matches = []
    srg_matches = []
    h2h = []

    for m in matches:
        # Check for maps
        for map_data in m['maps']:
            maps.add(map_data['map_name'])
        
        # Check teams
        teams = [m['team_a'], m['team_b']]
        if "Team Liquid Brazil" in teams:
            tlv_matches.append(m)
        if "Shopify Rebellion Gold" in teams:
            srg_matches.append(m)
        
        if "Team Liquid Brazil" in teams and "Shopify Rebellion Gold" in teams:
            h2h.append(m)

    output = []
    output.append(f"Map Pool: {sorted(list(maps))}")
    output.append(f"TLV Matches: {len(tlv_matches)}")
    output.append(f"SRG Matches: {len(srg_matches)}")
    output.append(f"Head-to-Head: {len(h2h)}")
    
    if h2h:
        output.append("Head-to-Head Results:")
        for m in h2h:
            output.append(f"  {m['team_a']} vs {m['team_b']} ({m['score_team_a']}:{m['score_team_b']})")
            for mp in m['maps']:
                output.append(f"    - {mp['map_name']}: {mp['score_team_a']}-{mp['score_team_b']}")
    
    with open("analysis_output.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(output))

if __name__ == "__main__":
    analyze()
