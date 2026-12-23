# PL Relegation Watch

Who is going down from the Premier League in 2026/27? ~~Hopefully both Manchesters~~ This project estimates each club's chance of relegation with a Dixon-Coles goals model and 10,000 simulated seasons.

**[See the current odds](https://kaltfisch.github.io/pl-relegation-watch/)**

![Relegation odds](docs/screenshot.png)

The site shows each club's relegation odds, how likely it is to finish in each position, and the current table.

## How it works

1. **Collect results.** Premier League matches since 2021/22, plus this season's results and remaining fixtures.
2. **Rate the teams.** A Dixon-Coles model gives each club an attack and a defense rating, along with a shared home advantage. Recent matches count more: a match from a year ago has about half the weight of one played today.
3. **Predict each match.** The ratings give the probability of every score from 0-0 to 10-10.
4. **Simulate the season.** Draw a score for every remaining match, add the points to the current table, and rank the clubs by points, goal difference and goals scored. Repeat 10,000 times.
5. **Count.** A club that finishes in the bottom three in 3,200 of 10,000 seasons has a 32% chance of relegation.

## Run it yourself

You need Python 3 and a free API key from [football-data.org](https://www.football-data.org/client/register).

```bash
git clone https://github.com/kaltfisch/pl-relegation-watch.git
cd pl-relegation-watch
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Create a file named `.env` in the project folder:

```
FOOTBALL_DATA_API_KEY=your_key
```

Then update the predictions and view the site at `localhost:8000`:

```bash
python update.py
python -m http.server --directory docs
```

## Project structure

```
├── data/              Past Premier League results
├── docs/              The website, published with GitHub Pages
│   ├── index.html
│   └── predictions.json
├── notebooks/
│   ├── explore.ipynb  Building the Poisson and Dixon-Coles models
│   └── backtest.ipynb Testing on past seasons (in progress)
├── src/
│   ├── data.py        Load and clean match data
│   ├── model.py       Fit the model and predict scores
│   └── simulate.py    Simulate the rest of the season
└── update.py          Run every step and write predictions.json
```

## Limitations

- The model only sees scores. It knows nothing about injuries, transfers, new managers or points deductions.
- Hull and Coventry have no earlier Premier League results in the data, so their ratings are the least certain.
- Team ratings stay fixed throughout each simulated season, so the odds are probably a little more confident than they should be.

## Next steps

- Finish the backtest on past seasons
- Add Championship results to improve the ratings of promoted clubs

## Data and references

- Past seasons: [DataHub](https://datahub.io/football/english-premier-league), sourced from Football-Data.co.uk
- Current season: [football-data.org](https://www.football-data.org/)
- Dixon, M. J. and Coles, S. G. (1997). *Modelling Association Football Scores and Inefficiencies in the Football Betting Market.*

This is a student project and is not connected to the Premier League or any club.

<img src="docs/time-to-get-a-job.jpg" alt="Time to get a job" width="200"/>
