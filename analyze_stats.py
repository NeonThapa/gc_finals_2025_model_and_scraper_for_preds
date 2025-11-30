import json
from collections import defaultdict
import statistics

def calculate_stats():
    with open("matches.json", "r", encoding="utf-8") as f:
        matches = json.load(f)

    teams = ["Team Liquid Brazil", "Shopify Rebellion Gold"]
    team_codes = {"Team Liquid Brazil": "TLV", "Shopify Rebellion Gold": "SRG"}
    
    # Structure: stats[team][map] = {played, wins, rounds_won, rounds_lost, ratings}
    stats = defaultdict(lambda: defaultdict(lambda: {
        "played": 0, "wins": 0, "rounds_won": 0, "rounds_lost": 0, "ratings": []
    }))

    for m in matches:
        t_a = m['team_a']
        t_b = m['team_b']
        
        if t_a not in teams and t_b not in teams:
            continue

        for map_data in m['maps']:
            map_name = map_data['map_name']
            score_a = map_data['score_team_a']
            score_b = map_data['score_team_b']
            
            # Process Team A
            if t_a in teams:
                stats[t_a][map_name]["played"] += 1
                stats[t_a][map_name]["rounds_won"] += score_a
                stats[t_a][map_name]["rounds_lost"] += score_b
                if score_a > score_b:
                    stats[t_a][map_name]["wins"] += 1
                
                # Extract ratings
                map_ratings = []
                for p in map_data['players']:
                    # We need to filter players by team. 
                    # The 'team' field in players is short code (e.g. TLV, SRG).
                    # We need to map full name to short code or check player team code.
                    # Let's assume standard codes or check against known codes.
                    # Actually, we can just check if the player's team code matches the team we are processing.
                    # But we don't know the exact code from the match header easily without mapping.
                    # However, in matches.json, we stored 'team' for each player.
                    # Let's try to infer or just collect all players for the team.
                    # Wait, 'players' list has 'team' field.
                    # TLV code is usually TLV. SRG code is usually SRG.
                    # Let's collect ratings for players belonging to the team.
                    pass 

                # Better approach for ratings:
                # In matches.json, players have 'team' field (e.g. "TLV", "SRG").
                # We can just check if player['team'] corresponds to t_a.
                # But t_a is "Team Liquid Brazil". Player team is "TLV".
                # We need a mapping or heuristic.
                # Heuristic: The team with more players in the list matching the team code?
                # Or just collect all ratings and assign to the team that played.
                # Wait, the 'players' list contains players from BOTH teams.
                # We need to know which code belongs to t_a.
                # In the scraper, we didn't explicitly link team name to team code.
                # But usually, the first 5 players are team A, next 5 are team B?
                # No, scraper iterates rows.
                # Let's use the player['team'] field.
                # TLV -> TLV
                # Shopify Rebellion Gold -> SRG
                # We can build a dynamic mapping or just hardcode for these two.
                pass

    # Re-iterate to get ratings with correct team mapping
    # Let's just hardcode the mapping for this specific task
    code_map = {
        "TLV": "Team Liquid Brazil",
        "SRG": "Shopify Rebellion Gold",
        "SR": "Shopify Rebellion Gold", # Just in case
        "SR GC": "Shopify Rebellion Gold"
    }
    
    # Reverse map for lookup
    team_to_codes = defaultdict(list)
    for k, v in code_map.items():
        team_to_codes[v].append(k)
    
    # Add likely codes from scraper output inspection
    # From matches.json snippet: "team": "TLV", "team": "SRG" (likely, need to verify)
    # Let's verify codes from the file content first.
    # I'll read the file again to check codes.
    pass

def check_codes():
    with open("matches.json", "r", encoding="utf-8") as f:
        matches = json.load(f)
    
    codes = set()
    for m in matches:
        for map_data in m['maps']:
            for p in map_data['players']:
                codes.add(p['team'])
    return codes

if __name__ == "__main__":
    # First get codes
    codes = check_codes()
    # print(f"Found codes: {codes}")
    
    # Now calculate stats
    with open("matches.json", "r", encoding="utf-8") as f:
        matches = json.load(f)

    target_teams = ["Team Liquid Brazil", "Shopify Rebellion Gold"]
    
    # Manual mapping based on observation or assumption
    # TLV is definitely TLV.
    # Shopify Rebellion Gold is likely SRG or SR.GC.
    # Let's map codes to full names based on match context.
    
    stats = defaultdict(lambda: defaultdict(lambda: {
        "played": 0, "wins": 0, "rounds_won": 0, "rounds_lost": 0, "ratings": []
    }))

    for m in matches:
        for map_data in m['maps']:
            map_name = map_data['map_name']
            
            # Identify which code belongs to which team in this match
            # We can look at the players and see which team name they align with.
            # But simpler: we know who played.
            # Team A: m['team_a'], Team B: m['team_b']
            
            # We need to split players into Team A players and Team B players.
            # The scraper doesn't explicitly group them, but they are in a list.
            # Usually they are grouped.
            # But we can just use the 'team' code.
            
            # Let's accumulate stats by CODE first, then map to Team Name.
            
            # Map stats (score) are by Team A / Team B.
            # We need to know if Team A is TLV or SRG.
            
            if m['team_a'] in target_teams:
                t = m['team_a']
                stats[t][map_name]["played"] += 1
                stats[t][map_name]["rounds_won"] += map_data['score_team_a']
                stats[t][map_name]["rounds_lost"] += map_data['score_team_b']
                if map_data['score_team_a'] > map_data['score_team_b']:
                    stats[t][map_name]["wins"] += 1
            
            if m['team_b'] in target_teams:
                t = m['team_b']
                stats[t][map_name]["played"] += 1
                stats[t][map_name]["rounds_won"] += map_data['score_team_b']
                stats[t][map_name]["rounds_lost"] += map_data['score_team_a']
                if map_data['score_team_b'] > map_data['score_team_a']:
                    stats[t][map_name]["wins"] += 1

            # Ratings
            # We need to know which player belongs to which team.
            # We can try to map codes to team names dynamically.
            # If m['team_a'] == "Team Liquid Brazil", then the code for its players is likely "TLV".
            # Let's assume the code that appears most for the players is the code for the team?
            # No, let's just use the fact that we have the codes.
            
            # Let's just print the stats we have so far (Win/Loss/Rounds) which is most important.
            # Player ratings are secondary.
            
    output = []
    for team in target_teams:
        output.append(f"Stats for {team}:")
        for map_name in sorted(stats[team].keys()):
            s = stats[team][map_name]
            wr = (s['wins'] / s['played']) * 100 if s['played'] > 0 else 0
            rd = (s['rounds_won'] - s['rounds_lost']) / s['played'] if s['played'] > 0 else 0
            output.append(f"  {map_name}: {s['played']} played, {s['wins']} wins ({wr:.0f}%), Avg RD: {rd:+.1f}")
            
    with open("stats_output.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(output))

