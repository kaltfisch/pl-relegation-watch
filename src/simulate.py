import numpy as np
import pandas as pd
from src.model import X, Y, score_grid


def make_table(matches, teams):
    table = pd.DataFrame(0, index=teams, columns=["Pts", "GD", "GF"])
    for m in matches.itertuples():
        h, a, hg, ag = m.HomeTeam, m.AwayTeam, int(m.FTHG), int(m.FTAG)
        table.loc[h] += [3 * (hg > ag) + (hg == ag), hg - ag, hg]
        table.loc[a] += [3 * (ag > hg) + (hg == ag), ag - hg, ag]
    return table


def draw_scores(lams, mus, rho, N, rng):
    home_goals = np.empty((N, len(lams)), dtype=int)
    away_goals = np.empty((N, len(lams)), dtype=int)
    for m, (lam, mu) in enumerate(zip(lams, mus)):
        draws = rng.choice(X.size, size=N, p=score_grid(lam, mu, rho).ravel())
        home_goals[:, m] = X.ravel()[draws]
        away_goals[:, m] = Y.ravel()[draws]
    return home_goals, away_goals


def simulate_season(s, start, fixtures, home_goals, away_goals):
    t = {team: row.copy() for team, row in start.items()}

    for i, m in enumerate(fixtures):
        home, away = t[m["HomeTeam"]], t[m["AwayTeam"]]
        hg, ag = home_goals[s, i], away_goals[s, i]

        home["GD"] += hg - ag
        away["GD"] -= hg - ag
        home["GF"] += hg
        away["GF"] += ag

        if hg == ag:
            home["Pts"] += 1
            away["Pts"] += 1
        elif hg > ag:
            home["Pts"] += 3
        else:
            away["Pts"] += 3

    return sorted(t, key=lambda x: (t[x]["Pts"], t[x]["GD"], t[x]["GF"]), reverse=True)


def finish_probs(table, remaining, lams, mus, rho, N=10_000, seed=42):
    rng = np.random.default_rng(seed)
    home_goals, away_goals = draw_scores(lams, mus, rho, N, rng)
    start = table.to_dict("index")
    fixtures = remaining[["HomeTeam", "AwayTeam"]].to_dict("records")

    row = {team: i for i, team in enumerate(table.index)}
    counts = np.zeros((len(table), len(table)))
    for s in range(N):
        ranked = simulate_season(s, start, fixtures, home_goals, away_goals)
        for place, team in enumerate(ranked):
            counts[row[team], place] += 1
    return pd.DataFrame(counts / N, index=table.index, columns=range(1, len(table) + 1))


def relegation_probs(positions):
    return positions.iloc[:, -3:].sum(axis=1).sort_values(ascending=False)