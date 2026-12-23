import json
import os
from datetime import date
from pathlib import Path

import numpy as np
from dotenv import load_dotenv

from src.data import combine, fetch_current, load_history
from src.model import expected_goals, fit_dixon_coles
from src.simulate import finish_probs, make_table, relegation_probs

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "docs" / "predictions.json"
N = 10000


def main():
    load_dotenv(ROOT / ".env")
    history = load_history()
    played, remaining = fetch_current(os.getenv("FOOTBALL_DATA_API_KEY"))
    assert len(played) + len(remaining) == 380

    ratings, base, home_adv, rho = fit_dixon_coles(combine(history, played))
    lams, mus = expected_goals(remaining["HomeTeam"], remaining["AwayTeam"],
                               ratings, base, home_adv)

    teams = sorted(set(played["HomeTeam"]) | set(remaining["HomeTeam"]))
    table = make_table(played, teams)
    positions = finish_probs(table, remaining, lams, mus, rho, N)
    relegation = relegation_probs(positions)
    assert np.isclose(relegation.sum(), 3)

    games = played["HomeTeam"].value_counts().add(
        played["AwayTeam"].value_counts(), fill_value=0)

    output = {
        "updated": date.today().isoformat(),
        "model": "Dixon-Coles",
        "simulations": N,
        "matches_played": len(played),
        "teams": [{
            "name": t,
            "played": int(games.get(t, 0)),
            "points": int(table.loc[t, "Pts"]),
            "goal_difference": int(table.loc[t, "GD"]),
            "goals_for": int(table.loc[t, "GF"]),
            "relegation": round(float(relegation[t]), 4),
            "positions": [round(float(p), 4) for p in positions.loc[t]],
        } for t in teams],
    }
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(output, indent=1))
    print(relegation.head(8).map("{:.1%}".format).to_string())


if __name__ == "__main__":
    main()