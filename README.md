# Game Changers 2025 Championship Prediction

This project scrapes match data from VLR.gg for the **Game Changers 2025 Championship Seoul** and predicts the outcome of the Grand Final between **Team Liquid Brazil** and **Shopify Rebellion Gold**.

## How It Works

1.  **Scraper (`scraper.py`, `main.py`)**: Fetches match data (scores, map stats, player stats) from VLR.gg and saves it to `matches.json`.
2.  **Analysis (`analyze_stats.py`, `analyze_players.py`)**: Processes the raw data to calculate:
    *   **Team Stats**: Win Rate and Average Round Difference per map.
    *   **Player Stats**: Average Rating and ACS per map.
3.  **Prediction (`predict_match_enhanced.py`)**: Uses a weighted model to predict the winner of each map in a Best-of-5 series.
    *   **Inputs**: The 5 picked maps.
    *   **Factors**: Team Win Rate, Round Dominance, Player Rating Diff, and Head-to-Head history.

## Usage

### Prerequisites
*   Python 3.x
*   `requests`
*   `beautifulsoup4`

```bash
pip install requests beautifulsoup4
```

### Running the Prediction
To run the prediction for the Grand Final (Maps: Haven, Pearl, Bind, Sunset, Split):

```bash
python predict_match_enhanced.py Haven Pearl Bind Sunset Split
```

### Re-Scraping Data
If you want to update the data with new matches:

```bash
python main.py
```

## Results
**Predicted Outcome**: Team Liquid Brazil wins 3-1.

*   **Haven**: TLV (79.8%)
*   **Pearl**: SRG (89.2%)
*   **Bind**: TLV (64.5%)
*   **Sunset**: TLV (63.3%)
