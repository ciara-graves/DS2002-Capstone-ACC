"""ACC Reality Check API. Reads only acc.db, stored in the same folder."""
import os
import sqlite3
from contextlib import closing
from datetime import date as Date
from statistics import median

from fastapi import FastAPI, HTTPException

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "acc.db")
app = FastAPI(title="ACC Reality Check")


def query(sql, params=()):
    # mode=ro: fail loudly if acc.db is missing instead of creating an empty one
    with closing(sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params)]


SUMMARY_SQL = """
WITH latest AS (
    SELECT * FROM ratings
    WHERE snapshot_date = (SELECT MAX(snapshot_date) FROM ratings)
)
SELECT t.team_id,
       t.espn_name AS team,
       t.torvik_name,
       COUNT(tg.game_id) AS games_played,
       COALESCE(SUM(tg.win), 0) AS wins,
       COALESCE(SUM(1 - tg.win), 0) AS losses,
       ROUND(own.efficiency_margin, 2) AS efficiency_margin,
       ROUND(AVG(opp_r.barthag), 4) AS avg_opp_barthag,
       COUNT(tg.game_id) - COUNT(opp_r.barthag) AS unrated_opponents,
       own.snapshot_date AS ratings_date
FROM teams AS t
LEFT JOIN team_games AS tg ON tg.team_id = t.team_id
LEFT JOIN teams AS opp ON opp.team_id = tg.opponent_team_id
LEFT JOIN latest AS opp_r ON opp_r.team = opp.torvik_name
LEFT JOIN latest AS own ON own.team = t.torvik_name
WHERE t.is_acc = 1
GROUP BY t.team_id
ORDER BY own.efficiency_margin DESC
"""


def team_summaries():
    rows = query(SUMMARY_SQL)
    rated = [r["avg_opp_barthag"] for r in rows if r["avg_opp_barthag"] is not None]
    cutoff = median(rated) if rated else None
    for r in rows:
        # Label: record type, plus schedule compared with the ACC median
        if r["games_played"] == 0 or r["avg_opp_barthag"] is None:
            r["label"] = "not enough data"
            continue
        if r["losses"] == 0:
            record = "unbeaten"
        elif r["wins"] > r["losses"]:
            record = "winning record"
        else:
            record = "even or losing record"
        schedule = "weaker" if r["avg_opp_barthag"] < cutoff else "tougher"
        r["label"] = f"{record}, {schedule} schedule"
    return rows


def find_team(name):
    rows = query(
        "SELECT * FROM teams WHERE lower(espn_name) = lower(?) "
        "OR lower(torvik_name) = lower(?)",
        (name, name),
    )
    if not rows:
        raise HTTPException(404, f"no team named {name}")
    return rows[0]


@app.get("/teams")
def list_teams():
    return team_summaries()


@app.get("/teams/{team}")
def one_team(team: str):
    found = find_team(team)
    summary = next(
        (r for r in team_summaries() if r["team_id"] == found["team_id"]), None
    )
    if summary is None:
        raise HTTPException(404, f"{team} is not an ACC team")
    summary["last_five"] = query(
        """SELECT tg.game_date, tg.opponent_name AS opponent, tg.site,
                  tg.points_for, tg.points_against, tg.margin
           FROM team_games AS tg
           JOIN games AS g ON g.game_id = tg.game_id
           WHERE tg.team_id = ?
           ORDER BY g.start_time_utc DESC
           LIMIT 5""",
        (found["team_id"],),
    )
    return summary


@app.get("/games")
def games_on(date: Date):
    return query(
        """SELECT game_id, game_date, home_team, home_score,
                  away_team, away_score, neutral_site
           FROM games
           WHERE game_date = ?
           ORDER BY start_time_utc""",
        (date.isoformat(),),
    )


def current_rating(name):
    found = find_team(name)
    rows = query(
        """SELECT team, snapshot_date, record, barthag, adjoe, adjde,
                  efficiency_margin
           FROM ratings
           WHERE team = ?
             AND snapshot_date = (SELECT MAX(snapshot_date) FROM ratings)""",
        (found["torvik_name"],),
    )
    if not rows:
        raise HTTPException(404, f"no current rating for {name}")
    return rows[0]


@app.get("/matchup")
def matchup(a: str, b: str):
    first, second = current_rating(a), current_rating(b)
    if first["team"] == second["team"]:
        raise HTTPException(400, "choose two different teams")
    favorite = max((first, second), key=lambda r: r["barthag"])
    return {
        "a": first,
        "b": second,
        "favorite": favorite["team"],
        "efficiency_margin_gap": round(
            abs(first["efficiency_margin"] - second["efficiency_margin"]), 2
        ),
    }


STATS = {"points", "rebounds", "assists", "steals", "blocks"}


@app.get("/leaders")
def leaders(stat: str = ""):
    if stat not in STATS:
        raise HTTPException(400, f"stat must be one of {sorted(STATS)}")
    return query(
        """SELECT player_name, team, games_played, ROUND(per_game, 2) AS per_game
           FROM (
               SELECT pg.player_name,
                      t.espn_name AS team,
                      COUNT(x.value) AS games_played,
                      AVG(x.value) AS per_game
               FROM player_games AS pg
               JOIN teams AS t ON t.team_id = pg.team_id
               JOIN (
                   SELECT game_id, player_id,
                          CASE ?
                              WHEN 'points' THEN points
                              WHEN 'rebounds' THEN rebounds
                              WHEN 'assists' THEN assists
                              WHEN 'steals' THEN steals
                              WHEN 'blocks' THEN blocks
                          END AS value
                   FROM player_games
               ) AS x ON x.game_id = pg.game_id AND x.player_id = pg.player_id
               WHERE t.is_acc = 1
               GROUP BY pg.team_id, pg.player_id
           )
           WHERE games_played > 0
           ORDER BY per_game DESC, player_name""",
        (stat,),
    )
