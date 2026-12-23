from pathlib import Path
import pandas as pd
import requests

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
HISTORY_URL = "https://datahub.io/football/english-premier-league/_r/-"
API_URL = "https://api.football-data.org/v4/competitions/PL/matches"

SEASONS = ["2122", "2223", "2324", "2425", "2526"]
COLS = ["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"]

TEAM_MAP = {
    "AFC Bournemouth": "Bournemouth",
    "Arsenal FC": "Arsenal",
    "Aston Villa FC": "Aston Villa",
    "Brentford FC": "Brentford",
    "Brighton & Hove Albion FC": "Brighton",
    "Chelsea FC": "Chelsea",
    "Coventry City FC": "Coventry",
    "Crystal Palace FC": "Crystal Palace",
    "Everton FC": "Everton",
    "Fulham FC": "Fulham",
    "Hull City AFC": "Hull",
    "Ipswich Town FC": "Ipswich",
    "Leeds United FC": "Leeds",
    "Liverpool FC": "Liverpool",
    "Manchester City FC": "Man City",
    "Manchester United FC": "Man United",
    "Newcastle United FC": "Newcastle",
    "Nottingham Forest FC": "Nott'm Forest",
    "Sunderland AFC": "Sunderland",
    "Tottenham Hotspur FC": "Tottenham",
}


def load_history(seasons=SEASONS):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    frames = []
    for season in seasons:
        path = DATA_DIR / f"E0_{season}.csv"
        if not path.exists():
            r = requests.get(f"{HISTORY_URL}/season-{season}.csv", timeout=30)
            r.raise_for_status()
            path.write_bytes(r.content)
        frames.append(pd.read_csv(path, usecols=COLS).assign(season=season))

    history = pd.concat(frames, ignore_index=True)
    history["Date"] = pd.to_datetime(history["Date"], format="%Y-%m-%d")
    return history


def fetch_current(api_key, season=2026):
    if not api_key:
        raise ValueError("FOOTBALL_DATA_API_KEY is not set")

    r = requests.get(API_URL, headers={"X-Auth-Token": api_key},
                     params={"season": season}, timeout=30)
    r.raise_for_status()

    current = pd.DataFrame([{
        "Date": m["utcDate"][:10],
        "HomeTeam": m["homeTeam"]["name"],
        "AwayTeam": m["awayTeam"]["name"],
        "FTHG": m["score"]["fullTime"]["home"],
        "FTAG": m["score"]["fullTime"]["away"],
        "status": m["status"],
    } for m in r.json()["matches"]])
    current["Date"] = pd.to_datetime(current["Date"])

    unknown = (set(current["HomeTeam"]) | set(current["AwayTeam"])) - set(TEAM_MAP)
    if unknown:
        raise ValueError(f"Add these teams to TEAM_MAP: {unknown}")
    for col in ["HomeTeam", "AwayTeam"]:
        current[col] = current[col].map(TEAM_MAP)

    finished = current["status"] == "FINISHED"
    played = current[finished].copy()
    remaining = current[~finished].copy()
    played[["FTHG", "FTAG"]] = played[["FTHG", "FTAG"]].astype(int)
    return played, remaining


def combine(history, played):
    return pd.concat([history, played[COLS].assign(season="2627")], ignore_index=True)