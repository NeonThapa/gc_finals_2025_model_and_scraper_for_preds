import sys

def predict(maps):
    # Stats derived from analysis
    # Format: "Map": {"TLV": {"wr": %, "rd": diff}, "SRG": {"wr": %, "rd": diff}}
    stats = {
        "Abyss": {"TLV": None, "SRG": {"wr": 100, "rd": 5.0}},
        "Bind": {"TLV": {"wr": 100, "rd": 7.0}, "SRG": None},
        "Corrode": {"TLV": {"wr": 50, "rd": -1.5}, "SRG": {"wr": 100, "rd": 4.5}},
        "Haven": {"TLV": {"wr": 100, "rd": 6.0}, "SRG": {"wr": 0, "rd": -4.0}},
        "Pearl": {"TLV": {"wr": 0, "rd": -3.0}, "SRG": {"wr": 100, "rd": 5.7}},
        "Split": {"TLV": {"wr": 100, "rd": 2.0}, "SRG": {"wr": 0, "rd": -7.0}},
        "Sunset": {"TLV": {"wr": 100, "rd": 6.0}, "SRG": {"wr": 50, "rd": 0.5}},
    }
    
    # Head-to-Head Boosts (Map Winner gets bonus)
    h2h = {
        "Haven": "TLV",
        "Pearl": "SRG",
        "Sunset": "TLV"
    }

    tlv_wins = 0
    srg_wins = 0
    
    output = []
    output.append("\n--- Match Prediction: Team Liquid Brazil vs Shopify Rebellion Gold ---\n")
    
    for i, m in enumerate(maps):
        if tlv_wins == 3 or srg_wins == 3:
            break
            
        output.append(f"Map {i+1}: {m}")
        
        if m not in stats:
            output.append(f"  Unknown map stats. Assuming 50/50.")
            tlv_score = 50
            srg_score = 50
        else:
            s = stats[m]
            
            # Base Score
            tlv_score = 50
            srg_score = 50
            
            # TLV Stats
            if s["TLV"]:
                tlv_score += (s["TLV"]["wr"] - 50) * 0.5 # Win rate weight
                tlv_score += s["TLV"]["rd"] * 2 # Round diff weight
            
            # SRG Stats
            if s["SRG"]:
                srg_score += (s["SRG"]["wr"] - 50) * 0.5
                srg_score += s["SRG"]["rd"] * 2
            
            # H2H Boost
            if m in h2h:
                if h2h[m] == "TLV":
                    tlv_score += 15
                    output.append("  (H2H Boost for TLV)")
                else:
                    srg_score += 15
                    output.append("  (H2H Boost for SRG)")

        # Normalize to percentage
        total = tlv_score + srg_score
        tlv_prob = (tlv_score / total) * 100
        srg_prob = (srg_score / total) * 100
        
        winner = "TLV" if tlv_prob > srg_prob else "SRG"
        confidence = abs(tlv_prob - srg_prob)
        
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
    with open("prediction_result.txt", "w", encoding="utf-8") as f:
        f.write(final_output)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python predict_match.py Map1 Map2 Map3 Map4 Map5")
    else:
        predict(sys.argv[1:])
