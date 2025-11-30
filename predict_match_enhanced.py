import sys

def predict(maps):
    # Stats derived from analysis (Win Rate, Round Diff)
    # Format: "Map": {"TLV": {"wr": %, "rd": diff}, "SRG": {"wr": %, "rd": diff}}
    team_stats = {
        "Abyss": {"TLV": None, "SRG": {"wr": 100, "rd": 5.0}},
        "Bind": {"TLV": {"wr": 100, "rd": 7.0}, "SRG": None},
        "Corrode": {"TLV": {"wr": 50, "rd": -1.5}, "SRG": {"wr": 100, "rd": 4.5}},
        "Haven": {"TLV": {"wr": 100, "rd": 6.0}, "SRG": {"wr": 0, "rd": -4.0}},
        "Pearl": {"TLV": {"wr": 0, "rd": -3.0}, "SRG": {"wr": 100, "rd": 5.7}},
        "Split": {"TLV": {"wr": 100, "rd": 2.0}, "SRG": {"wr": 0, "rd": -7.0}},
        "Sunset": {"TLV": {"wr": 100, "rd": 6.0}, "SRG": {"wr": 50, "rd": 0.5}},
    }
    
    # Player Ratings (Avg per map)
    # Derived from player_stats_output.txt
    # If missing, we use a default average (approx 1.00)
    player_stats = {
        "Abyss": {"TLV": 1.00, "SRG": 1.11},
        "Bind": {"TLV": 1.26, "SRG": 1.00}, # SRG no data
        "Corrode": {"TLV": 0.89, "SRG": 1.12},
        "Haven": {"TLV": 1.07, "SRG": 0.93},
        "Pearl": {"TLV": 0.85, "SRG": 1.22},
        "Split": {"TLV": 1.07, "SRG": 0.84},
        "Sunset": {"TLV": 1.08, "SRG": 1.12},
    }
    
    # Head-to-Head Boosts
    h2h = {
        "Haven": "TLV",
        "Pearl": "SRG",
        "Sunset": "TLV"
    }

    tlv_wins = 0
    srg_wins = 0
    
    output = []
    output.append("\n--- Match Prediction (Enhanced): Team Liquid Brazil vs Shopify Rebellion Gold ---\n")
    
    for i, m in enumerate(maps):
        if tlv_wins == 3 or srg_wins == 3:
            break
            
        output.append(f"Map {i+1}: {m}")
        
        # Base Score
        tlv_score = 50
        srg_score = 50
        
        # 1. Team Stats (Win Rate & Round Diff)
        if m in team_stats:
            s = team_stats[m]
            if s["TLV"]:
                tlv_score += (s["TLV"]["wr"] - 50) * 0.4 # Reduced weight from 0.5
                tlv_score += s["TLV"]["rd"] * 1.5 # Reduced weight from 2.0
            if s["SRG"]:
                srg_score += (s["SRG"]["wr"] - 50) * 0.4
                srg_score += s["SRG"]["rd"] * 1.5
        
        # 2. Player Stats (Rating Diff)
        # Weight: 1.0 Rating Diff = 40 points (Huge impact) -> 0.1 diff = 4 points
        if m in player_stats:
            p = player_stats[m]
            tlv_r = p["TLV"]
            srg_r = p["SRG"]
            
            diff = tlv_r - srg_r
            # If TLV has 1.10 and SRG has 1.00, diff is 0.1. Score += 4.
            tlv_score += diff * 40
            # Alternatively subtract from SRG? No, just add/sub from one relative to 50/50 base?
            # Let's just add to TLV score (positive or negative)
            # Wait, we need to balance.
            # Let's add (diff * 20) to TLV and subtract (diff * 20) from SRG?
            # Or just add (diff * 40) to TLV.
            # If diff is negative (SRG better), TLV score goes down.
            
            output.append(f"  Stats: TLV Rating {tlv_r:.2f} vs SRG {srg_r:.2f}")
            
        # 3. H2H Boost
        if m in h2h:
            if h2h[m] == "TLV":
                tlv_score += 10 # Reduced from 15
                output.append("  (H2H Boost for TLV)")
            else:
                srg_score += 10
                output.append("  (H2H Boost for SRG)")

        # Normalize
        total = tlv_score + srg_score
        tlv_prob = (tlv_score / total) * 100
        srg_prob = (srg_score / total) * 100
        
        winner = "TLV" if tlv_prob > srg_prob else "SRG"
        
        output.append(f"  Prediction: {winner} wins ({max(tlv_prob, srg_prob):.1f}% confidence)")
        
        if winner == "TLV":
            tlv_wins += 1
        else:
            srg_wins += 1
            
        output.append(f"  Series Score: TLV {tlv_wins} - {srg_wins} SRG\n")

    output.append("------------------------------------------------")
    output.append(f"FINAL PREDICTION: {'Team Liquid Brazil' if tlv_wins > srg_wins else 'Shopify Rebellion Gold'} wins {max(tlv_wins, srg_wins)}-{min(tlv_wins, srg_wins)}")
    output.append("------------------------------------------------")
    
    final_output = "\n".join(output)
    print(final_output)
    with open("prediction_result_enhanced.txt", "w", encoding="utf-8") as f:
        f.write(final_output)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python predict_match_enhanced.py Map1 Map2 Map3 Map4 Map5")
    else:
        predict(sys.argv[1:])
