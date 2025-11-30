import requests

url = "https://www.vlr.gg/581485/ninetails-vs-nova-esports-gc-game-changers-2025-championship-seoul-ur1"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

try:
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    with open("temp_match.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Successfully saved temp_match.html")
except Exception as e:
    print(f"Error: {e}")
