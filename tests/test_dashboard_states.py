"""Dashboard empty, error, and edge-case states."""

from __future__ import annotations

from pathlib import Path

from laboratory.dashboard import (
    _apply,
    _confidence_threshold,
    _filter_form,
    match_detail,
    match_list,
    not_found_page,
    overview,
    server_error_page,
    standings,
)
from laboratory.store import connect


def test_confidence_threshold_parser() -> None:
    assert _confidence_threshold("all") is None
    assert _confidence_threshold("65") == 0.65
    assert _confidence_threshold("0.55") == 0.55


def test_market_confidences_cover_ft_ht_score_and_goals() -> None:
    from laboratory.dashboard import (
        _ft_1x2_from_body,
        _match_table,
        _prediction_market_confidences,
    )

    body = {
        "engine": "score_model",
        "full_time": {
            "result_1x2": {
                "home": 0.62,
                "draw": 0.22,
                "away": 0.16,
                "most_likely": "home",
            },
            "exact_score_most_likely": {"home_goals": 1, "away_goals": 0},
            "exact_scores": [
                {"home_goals": 1, "away_goals": 0, "probability": 0.18},
                {"home_goals": 2, "away_goals": 0, "probability": 0.12},
            ],
            "over_under_2_5": {"over": 0.44, "under": 0.56, "most_likely": "under"},
            "over_under_3_5": {"over": 0.28, "under": 0.72, "most_likely": "under"},
        },
        "half_time": {
            "withheld": False,
            "result_1x2": {
                "home": 0.41,
                "draw": 0.38,
                "away": 0.21,
                "most_likely": "home",
            },
        },
    }
    selection, probability = _ft_1x2_from_body(body)
    assert selection == "Home"
    assert probability == 0.62
    markets = _prediction_market_confidences(body)
    assert markets["full_time_1x2"]["selection"] == "Home"
    assert markets["full_time_1x2"]["confidence"] == 0.62
    assert markets["half_time_1x2"]["selection"] == "Home"
    assert markets["half_time_1x2"]["confidence"] == 0.41
    assert markets["exact_score"]["selection"] == "1–0"
    assert markets["exact_score"]["confidence"] == 0.18
    assert markets["over_under_2_5"]["selection"] == "Under"
    assert markets["over_under_2_5"]["confidence"] == 0.56
    assert markets["over_under_3_5"]["selection"] == "Under"
    assert markets["over_under_3_5"]["confidence"] == 0.72

    html_page = _match_table(
        [
            {
                "match_id": "m1",
                "competition": "SPL",
                "season": "2026",
                "home_name": "Al Hilal",
                "away_name": "Al Nassr",
                "kickoff": "2026-11-02T15:00:00Z",
                "ft_home": 1,
                "ft_away": 0,
                "engine_status": "completed",
                "metrics": {
                    "full_time_1x2": {
                        "status": "scored",
                        "selection": "home",
                        "actual": "home",
                        "correct": True,
                    }
                },
                "body": body,
            }
        ],
        {
            "league": "",
            "season": "",
            "team": "",
            "date_from": "",
            "date_to": "",
            "fixture": "all",
            "status": "all",
            "verdict": "all",
            "confidence": "all",
            "order": "newest",
        },
    )
    assert "market-strip" in html_page
    assert "FT 1X2" in html_page
    assert "HT" in html_page
    assert "Goals 2.5" in html_page
    assert "Goals 3.5" in html_page
    assert "62%" in html_page
    assert "56%" in html_page
    assert "72%" in html_page


def test_confidence_filter_keeps_high_prob_picks_only() -> None:
    rows = [
        {
            "competition": "PL",
            "season": "2026",
            "home_name": "A",
            "away_name": "B",
            "kickoff": "2026-11-01T15:00:00Z",
            "match_id": "1",
            "ft_home": 1,
            "ft_away": 0,
            "engine_status": "completed",
            "metrics": {
                "full_time_1x2": {
                    "status": "scored",
                    "selection": "home",
                    "actual": "home",
                    "correct": True,
                }
            },
            "body": {
                "engine": "score_model",
                "full_time": {"result_1x2": {"home": 0.7, "draw": 0.2, "away": 0.1}},
            },
        },
        {
            "competition": "PL",
            "season": "2026",
            "home_name": "C",
            "away_name": "D",
            "kickoff": "2026-11-02T15:00:00Z",
            "match_id": "2",
            "ft_home": 0,
            "ft_away": 1,
            "engine_status": "completed",
            "metrics": {
                "full_time_1x2": {
                    "status": "scored",
                    "selection": "away",
                    "actual": "away",
                    "correct": True,
                }
            },
            "body": {
                "engine": "score_model",
                "full_time": {"result_1x2": {"home": 0.3, "draw": 0.3, "away": 0.4}},
            },
        },
    ]
    filters = {
        "league": "",
        "season": "",
        "team": "",
        "date_from": "",
        "date_to": "",
        "fixture": "all",
        "status": "all",
        "verdict": "all",
        "confidence": "65",
        "order": "newest",
    }
    kept = _apply(rows, filters)
    assert [row["match_id"] for row in kept] == ["1"]
    form = _filter_form("/", filters, ["PL"], ["2026"], ["A"], submit="Show")
    assert 'name="confidence"' in form
    assert "≥ 65%" in form


def test_overview_empty_database(tmp_path: Path) -> None:
    connection = connect(tmp_path / "lab.db")
    page = overview(connection)
    assert "No matches in the laboratory yet" in page
    assert "Server jobs" in page
    assert 'role="status"' in page
    assert "Open Matches" in page
    assert 'aria-label="Evaluation charts"' not in page


def test_overview_charts_render_for_scored_rows() -> None:
    from laboratory.dashboard import _overview_charts

    rows = []
    for index, (month, pick, actual, home_p) in enumerate(
        (
            ("2026-08-01", "home", "home", 0.55),
            ("2026-08-15", "home", "away", 0.62),
            ("2026-09-01", "draw", "draw", 0.41),
            ("2026-09-20", "away", "away", 0.48),
            ("2026-10-05", "home", "home", 0.71),
            ("2026-10-18", "home", "draw", 0.66),
            ("2026-11-01", "away", "home", 0.39),
            ("2026-11-08", "home", "home", 0.58),
        ),
        start=1,
    ):
        rows.append(
            {
                "kickoff": f"{month}T15:00:00Z",
                "metrics": {
                    "full_time_1x2": {
                        "status": "scored",
                        "selection": pick,
                        "actual": actual,
                        "correct": pick == actual,
                        "probability_of_actual": home_p if actual == "home" else 0.25,
                        "log_loss": 0.5,
                        "brier": 0.4,
                    },
                    "exact_score": {
                        "status": "scored",
                        "correct": index % 4 == 0,
                        "log_loss": 2.0,
                    },
                    "over_under_2_5": {
                        "status": "scored",
                        "correct": True,
                        "log_loss": 0.4,
                        "brier": 0.2,
                    },
                    "over_under_3_5": {
                        "status": "scored",
                        "correct": False,
                        "log_loss": 0.7,
                        "brier": 0.3,
                    },
                    "half_time_1x2": {"status": "withheld"},
                },
                "body": {
                    "engine": "score_model",
                    "full_time": {
                        "result_1x2": {
                            "home": home_p if pick == "home" else 0.25,
                            "draw": home_p if pick == "draw" else 0.25,
                            "away": home_p if pick == "away" else 0.25,
                            "most_likely": pick,
                        }
                    },
                },
            }
        )
    html_page = _overview_charts(rows)
    assert "charts-panel" in html_page
    assert "Market accuracy" in html_page
    assert "Full-time accuracy by month" in html_page
    assert "FT selection calibration" in html_page
    assert "hbar-chart" in html_page
    assert "vbar-chart" in html_page
    assert "cal-chart" in html_page


def test_matches_empty_database(tmp_path: Path) -> None:
    connection = connect(tmp_path / "lab.db")
    page = match_list(connection)
    assert "No matches in the laboratory yet" in page
    assert "Back to Overview" in page


def test_match_not_found_and_server_error_pages() -> None:
    missing = not_found_page(resource="Match")
    assert "Match not found" in missing
    assert "Browse matches" in missing
    assert 'class="state state-empty"' in missing
    error = server_error_page(detail="boom")
    assert "Something went wrong" in error
    assert "boom" in error
    assert 'role="alert"' in error
    assert 'class="state state-error"' in error


def test_standings_empty_without_api_key(tmp_path: Path) -> None:
    connection = connect(tmp_path / "lab.db")
    page = standings(connection, {"league": ["PL"]}, api_key=None)
    assert "No standings stored for this league yet" in page
    assert "FOOTBALL_API_KEY" in page or "import-standings" in page


def test_match_detail_missing_returns_none(tmp_path: Path) -> None:
    connection = connect(tmp_path / "lab.db")
    assert match_detail(connection, "missing-id") is None


def test_match_detail_includes_ai_analysis_prompt(tmp_path: Path) -> None:
    import json

    connection = connect(tmp_path / "lab.db")
    connection.execute(
        """
        INSERT INTO matches(match_id, dataset_version, competition, season, kickoff, home_id, home_name, away_id, away_name)
        VALUES ('m-ai-1', 'v1', 'PL', '2026', '2026-11-28T15:00:00Z', 'h1', 'Arsenal', 'a1', 'Chelsea')
        """
    )
    body = {
        "engine": "score_model",
        "config_id": "bot-score-model-v1",
        "dependence": "independent",
        "k": 12.0,
        "lambda_home": 1.65,
        "lambda_away": 1.05,
        "full_time": {
            "lambda_home": 1.65,
            "lambda_away": 1.05,
            "result_1x2": {"home": 0.54, "draw": 0.24, "away": 0.22, "most_likely": "home"},
            "exact_score_most_likely": {"home_goals": 2, "away_goals": 1},
            "exact_scores": [
                {"home_goals": 2, "away_goals": 1, "probability": 0.11},
                {"home_goals": 1, "away_goals": 1, "probability": 0.10},
                {"home_goals": 1, "away_goals": 0, "probability": 0.09},
            ],
            "over_under_2_5": {"over": 0.56, "under": 0.44, "most_likely": "over"},
            "over_under_3_5": {"over": 0.31, "under": 0.69, "most_likely": "under"},
        },
        "half_time": {
            "withheld": False,
            "lambda_home": 0.74,
            "lambda_away": 0.47,
            "result_1x2": {"home": 0.40, "draw": 0.41, "away": 0.19, "most_likely": "draw"},
        },
    }
    connection.execute(
        """
        INSERT INTO predictions(prediction_id, experiment_id, match_id, snapshot_id, engine, model_id, body_json, created_at)
        VALUES ('p-ai-1', 'BOT-PL-live', 'm-ai-1', 's-ai-1', 'score_model', 'bot-score-model-pl-v6', ?, '2026-11-27T10:00:00Z')
        """,
        (json.dumps(body),),
    )
    connection.commit()

    page = match_detail(connection, "m-ai-1")
    assert page is not None
    assert "AI Analysis Prompt" in page
    assert 'data-copy-target="match-ai-prompt-text"' in page
    assert 'id="match-ai-prompt-text"' in page
    assert "Full-Time Probabilities" in page
    assert "Double Chance: 1X 78.0%" in page
    assert "Top 5 Exact Scores: 2-1 (11.0%)" in page
    assert "Half-Time Probabilities" in page
    assert "bot-score-model-pl-v6" in page


def test_match_list_deduplicates_multiple_model_predictions_per_match(tmp_path: Path) -> None:
    import json

    connection = connect(tmp_path / "lab.db")
    connection.execute(
        """
        INSERT INTO matches(match_id, dataset_version, competition, season, kickoff, home_id, home_name, away_id, away_name)
        VALUES ('pd-dup-1', 'v1', 'PD', '2026', '2026-11-28T15:00:00Z', 'h1', 'Real Madrid', 'a1', 'Barcelona')
        """
    )
    body_old = json.dumps(
        {
            "engine": "score_model",
            "full_time": {
                "result_1x2": {"home": 0.45, "draw": 0.30, "away": 0.25, "most_likely": "home"},
                "exact_score_most_likely": {"home_goals": 1, "away_goals": 1},
            },
        }
    )
    body_new = json.dumps(
        {
            "engine": "score_model",
            "full_time": {
                "result_1x2": {"home": 0.55, "draw": 0.25, "away": 0.20, "most_likely": "home"},
                "exact_score_most_likely": {"home_goals": 2, "away_goals": 1},
            },
        }
    )
    for pid, mid, created, body in (
        ("p-old", "bot-score-model-pd-v4", "2026-11-20T10:00:00Z", body_old),
        ("p-new", "bot-score-model-pd-v5", "2026-11-27T10:00:00Z", body_new),
    ):
        connection.execute(
            """
            INSERT INTO predictions(prediction_id, experiment_id, match_id, snapshot_id, engine, model_id, body_json, created_at)
            VALUES (?, 'BOT-PD-live', 'pd-dup-1', ?, 'score_model', ?, ?, ?)
            """,
            (pid, f"snap-{pid}", mid, body, created),
        )
    connection.commit()

    page = match_list(
        connection,
        {
            "engine": ["score_model"],
            "experiment": ["BOT-PL-001"],
            "league": ["PD"],
            "date_from": ["2026-11-01"],
            "date_to": ["2026-12-31"],
        },
    )
    assert page.count('href="/matches/pd-dup-1') == 1
    assert "2–1" in page


def test_match_list_filters_by_round(tmp_path: Path) -> None:
    import json

    connection = connect(tmp_path / "lab.db")
    payload_body = json.dumps(
        {
            "matches": [
                {"id": "sa-r10", "matchday": 10},
                {"id": "sa-r11", "matchday": 11},
            ]
        }
    )
    connection.execute(
        """
        INSERT INTO raw_payloads(payload_id, provider, fetched_at, body_json)
        VALUES ('rp-sa', 'football-data', '2026-11-01T00:00:00Z', ?)
        """,
        (payload_body,),
    )
    connection.execute(
        """
        INSERT INTO matches(match_id, dataset_version, competition, season, kickoff, home_id, home_name, away_id, away_name, raw_payload_id)
        VALUES
          ('sa-r10', 'v1', 'SA', '2026', '2026-11-20T15:00:00Z', 'h1', 'Inter', 'a1', 'Milan', 'rp-sa'),
          ('sa-r11', 'v1', 'SA', '2026', '2026-11-27T15:00:00Z', 'h2', 'Juventus', 'a2', 'Roma', 'rp-sa')
        """
    )
    connection.commit()

    page = match_list(
        connection,
        {
            "engine": ["score_model"],
            "experiment": ["BOT-PL-001"],
            "league": ["SA"],
            "round": ["11"],
            "date_from": ["2026-11-01"],
            "date_to": ["2026-11-05"],
        },
    )
    assert 'name="round"' in page
    assert "Round 10" in page
    assert "Round 11" in page
    assert 'href="/matches/sa-r11' in page
    assert 'href="/matches/sa-r10' not in page
    assert 'name="date_from" value="" disabled' in page
    assert 'name="date_to" value="" disabled' in page

    page_all_rounds = match_list(
        connection,
        {
            "engine": ["score_model"],
            "experiment": ["BOT-PL-001"],
            "league": ["SA"],
            "round": [""],
            "date_from": ["2026-11-01"],
            "date_to": ["2026-12-31"],
        },
    )
    assert 'name="date_from" value="2026-11-01">' in page_all_rounds
    assert 'href="/matches/sa-r10' in page_all_rounds
    assert 'href="/matches/sa-r11' in page_all_rounds


def test_match_detail_shows_last_five_competition_matches(tmp_path: Path) -> None:
    connection = connect(tmp_path / "football.db")
    connection.execute(
        """
        INSERT INTO matches(match_id, dataset_version, competition, season, kickoff, home_id, home_name, away_id, away_name)
        VALUES
          ('target', 'v1', 'PL', '2026', '2026-11-29T15:00:00Z', 'h1', 'Arsenal', 'a1', 'Chelsea'),
          ('h-m1', 'v1', 'PL', '2026', '2026-11-22T15:00:00Z', 'h1', 'Arsenal', 'o1', 'Opp & One'),
          ('h-m2', 'v1', 'PL', '2026', '2026-11-15T15:00:00Z', 'o2', 'Opp Two', 'h1', 'Arsenal'),
          ('h-m3', 'v1', 'PL', '2026', '2026-11-08T15:00:00Z', 'h1', 'Arsenal', 'o3', 'Opp Three'),
          ('h-m4', 'v1', 'PL', '2026', '2026-11-01T15:00:00Z', 'o4', 'Opp Four', 'h1', 'Arsenal'),
          ('h-m5', 'v1', 'PL', '2026', '2026-10-25T15:00:00Z', 'h1', 'Arsenal', 'o5', 'Opp Five'),
          ('h-m6-old', 'v1', 'PL', '2026', '2026-10-18T15:00:00Z', 'h1', 'Arsenal', 'o6', 'Too Old'),
          ('h-other-comp', 'v1', 'CL', '2026', '2026-11-25T15:00:00Z', 'h1', 'Arsenal', 'o7', 'Other League'),
          ('h-future', 'v1', 'PL', '2026', '2026-12-06T15:00:00Z', 'h1', 'Arsenal', 'o8', 'Future Opp'),
          ('h-unfin', 'v1', 'PL', '2026', '2026-11-24T15:00:00Z', 'h1', 'Arsenal', 'o9', 'Unfinished Opp'),
          ('a-m1', 'v1', 'PL', '2026', '2026-11-21T15:00:00Z', 'a1', 'Chelsea', 'o10', 'Away Opp One')
        """
    )
    connection.execute(
        """
        INSERT INTO result_revisions(match_id, revision, ft_home, ft_away, ht_home, ht_away, source)
        VALUES
          ('h-m1', 1, 2, 1, 1, 0, 'test'),
          ('h-m2', 1, 1, 1, 0, 0, 'test'),
          ('h-m3', 1, 0, 2, 0, 1, 'test'),
          ('h-m4', 1, 0, 3, 0, 1, 'test'),
          ('h-m5', 1, 1, 0, 0, 0, 'test'),
          ('h-m6-old', 1, 4, 0, 2, 0, 'test'),
          ('h-other-comp', 1, 3, 0, 1, 0, 'test'),
          ('h-future', 1, 2, 0, 1, 0, 'test'),
          ('a-m1', 1, 0, 1, 0, 0, 'test')
        """
    )
    connection.commit()

    page = match_detail(connection, "target")
    assert page is not None
    assert "recent-form-panel" in page
    assert "Recent Form · Premier League" in page
    assert "Opp &amp; One" in page
    assert "Opp Five" in page
    assert "Away Opp One" in page
    assert "Too Old" not in page
    assert "Other League" not in page
    assert "Future Opp" not in page
    assert "Unfinished Opp" not in page
    assert 'href="/matches/h-m1"' in page
    assert 'href="/matches/a-m1"' in page
    assert "2–1" in page
    assert "0–3" in page
    assert "0–1" in page
    assert "Arsenal" in page
    assert "Chelsea" in page
    assert "recent-fixture" in page


def test_match_detail_recent_form_empty_when_no_prior_matches(tmp_path: Path) -> None:
    connection = connect(tmp_path / "football.db")
    connection.execute(
        """
        INSERT INTO matches(match_id, dataset_version, competition, season, kickoff, home_id, home_name, away_id, away_name)
        VALUES ('solo', 'v1', 'SA', '2026', '2026-11-29T15:00:00Z', 'h1', 'Roma', 'a1', 'Monza')
        """
    )
    connection.commit()

    page = match_detail(connection, "solo")
    assert page is not None
    assert "No prior finished matches in Serie A." in page
