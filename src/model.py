import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import poisson

# X[i, j] is home goals and Y[i, j] is away goals
goals = np.arange(11)
X, Y = np.meshgrid(goals, goals, indexing="ij")


def tau(x, y, lam, mu, rho):
    return np.select(
        [(x == 0) & (y == 0), (x == 1) & (y == 0),
         (x == 0) & (y == 1), (x == 1) & (y == 1)],
        [1 - lam * mu * rho, 1 + mu * rho, 1 + lam * rho, 1 - rho],
        default=1.0,
    )


def fit_dixon_coles(matches, xi=0.0019):
    teams = sorted(set(matches["HomeTeam"]) | set(matches["AwayTeam"]))
    n = len(teams)
    index = {t: i for i, t in enumerate(teams)}
    h = matches["HomeTeam"].map(index).to_numpy()
    a = matches["AwayTeam"].map(index).to_numpy()
    x = matches["FTHG"].to_numpy()
    y = matches["FTAG"].to_numpy()

    days_ago = (matches["Date"].max() - matches["Date"]).dt.days.to_numpy()
    w = np.exp(-xi * days_ago)

    def unpack(p):
        att, dfn = p[:n], p[n:2 * n]
        return att - att.mean(), dfn - dfn.mean(), p[-3], p[-2], p[-1]

    def neg_log_lik(p):
        att, dfn, base, home_adv, rho = unpack(p)
        lam = np.exp(base + home_adv + att[h] - dfn[a])
        mu = np.exp(base + att[a] - dfn[h])
        t = np.clip(tau(x, y, lam, mu, rho), 1e-10, None)
        ll = np.log(t) + x * np.log(lam) - lam + y * np.log(mu) - mu
        return -np.sum(w * ll)

    start = np.concatenate([np.zeros(2 * n), [0.2, 0.2, -0.05]])
    bounds = [(-3, 3)] * (2 * n + 2) + [(-0.2, 0.2)]
    res = minimize(neg_log_lik, start, method="L-BFGS-B", bounds=bounds,
                   options={"maxfun": 100_000})
    assert res.success, res.message

    att, dfn, base, home_adv, rho = unpack(res.x)
    return pd.DataFrame({"attack": att, "defense": dfn}, index=teams), base, home_adv, rho


def expected_goals(home_teams, away_teams, ratings, base, home_adv):
    lam = np.exp(base + home_adv
                 + home_teams.map(ratings["attack"])
                 - away_teams.map(ratings["defense"]))
    mu = np.exp(base
                + away_teams.map(ratings["attack"])
                - home_teams.map(ratings["defense"]))
    return lam, mu


def score_grid(lam, mu, rho):
    grid = np.outer(poisson.pmf(goals, lam), poisson.pmf(goals, mu))
    grid = grid * tau(X, Y, lam, mu, rho)
    return grid / grid.sum()