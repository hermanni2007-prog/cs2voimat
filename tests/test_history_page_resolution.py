"""Offline regression fixtures; no Liquipedia requests and no repository DB writes."""
import sqlite3
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock, patch
import json

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from liquipedia_client import LiquipediaBlocked, LiquipediaClient
from collect_history import process_team
from check_pipeline_health import check_known_history_source_errors
from team_names import resolve_to_canonical

class FakeWiki:
    """Synthetic MediaWiki action=query pages, normalization and redirects."""
    def __init__(self, existing=(), redirects=None, normalized=None):
        self.existing = set(existing)
        self.redirects = redirects or {}
        self.normalized = normalized or {}
        self.requests = []

    def request(self, params, *args):
        self.requests.append(params)
        if params.get("action") != "query" or "titles" not in params:
            raise AssertionError(f"Unexpected request: {params}")
        pages, redirects, normalized = {}, [], []
        for i, initial in enumerate(params["titles"].split("|"), 1):
            title = initial
            if title in self.normalized:
                normalized.append({"from": title, "to": self.normalized[title]})
                title = self.normalized[title]
            seen = set()
            while title in self.redirects and title not in seen:
                seen.add(title)
                target = self.redirects[title]
                redirects.append({"from": title, "to": target})
                title = target
            page = {"title": title, "ns": 0}
            if title in self.existing:
                page["pageid"] = i
            else:
                page["missing"] = ""
            pages[str(i if title in self.existing else -i)] = page
        result = Mock()
        result.json.return_value = {"query": {"pages": pages, "redirects": redirects,
                                             "normalized": normalized}}
        return result

    def client(self):
        client = LiquipediaClient.__new__(LiquipediaClient)
        client._request = Mock(side_effect=self.request)
        return client


class PageResolutionTests(unittest.TestCase):
    def test_six_wrong_search_hits_rejected_without_full_text_search(self):
        wrong = {
            "Jam": "ESEA/Season 21/Intermediate/Australia",
            "Color": "CCT/2026/Europe/Series 8",
            "Butterfly": "Forester",
            "ASTRAL": "ESEA/Season 55/Elite/Europe/1",
            "ex-Zero Tenacity": "CCT/2026/Europe/Series 7",
            "THUNDERdOWNUNDER": "ANZ Circuit/Locals/2026/Autumn",
        }
        for team, title in wrong.items():
            with self.subTest(team=team):
                wiki = FakeWiki([title, title + "/Matches"], {team: title})
                client = wiki.client()
                self.assertIsNone(client.resolve_team_page(team))
                self.assertIsNone(client.resolve_team_base_page(team))
                self.assertFalse(any("list" in p for p in wiki.requests))

    def test_jam_cannot_be_space_jam(self):
        wiki = FakeWiki(["Space Jam", "Space Jam/Matches"], {"Jam": "Space Jam",
                         "Jam/Matches": "Space Jam/Matches"})
        self.assertIsNone(wiki.client().resolve_team_page("Jam"))

    def test_butterfly_wrong_roster_and_two_wrong_match_pages(self):
        for wrong in ("Nuclear TigeRES", "DONSTU Esports", "Butterfly Knife"):
            wiki = FakeWiki([wrong, wrong+"/Matches"], {"Butterfly": wrong,
                            "Butterfly/Matches": wrong+"/Matches"})
            self.assertIsNone(wiki.client().resolve_team_page("Butterfly (Russian team)"))
            self.assertIsNone(wiki.client().resolve_team_base_page("Butterfly"))

    def test_documented_exact_titles_and_legacy_lookup(self):
        for team, title in [("Jam", "JAM"), ("Color", "Color"),
                            ("Butterfly", "Butterfly"), ("ASTRAL Esports", "ASTRAL Esports"),
                            ("ex-Zero Tenacity", "ex-Z10")]:
            with self.subTest(team=team):
                wiki = FakeWiki([title, title+"/Matches"])
                self.assertEqual(wiki.client().resolve_team_page(team), title+"/Matches")
                self.assertEqual(wiki.client().resolve_team_base_page(team), title)

    def test_thunder_redirect_to_off_chops_and_no_current_roster_alias(self):
        wiki = FakeWiki(["Off Chops", "Off Chops/Matches"],
                        {"THUNDERdOWNUNDER/Matches":"Off Chops/Matches"})
        client = wiki.client()
        self.assertEqual(client.resolve_team_page("THUNDER dOWNUNDER"), "Off Chops/Matches")
        self.assertIsNone(client.resolve_team_base_page("THUNDERdOWNUNDER"))

    def test_base_redirect_to_team_match_page(self):
        wiki = FakeWiki(["Long Team Name", "Long Team Name/Matches"],
                        {"Short":"Long Team Name"})
        self.assertEqual(wiki.client().resolve_team_page("Short"), "Long Team Name/Matches")

    def test_normalization_and_multistep_redirect(self):
        wiki = FakeWiki(["Off Chops/Matches"], {"THUNDERdOWNUNDER/Matches":"Intermediate",
                        "Intermediate":"Off Chops/Matches"}, {"THUNDER dOWNUNDER/Matches":"THUNDERdOWNUNDER/Matches"})
        self.assertEqual(wiki.client().resolve_team_page("THUNDERdOWNUNDER"), "Off Chops/Matches")

    def test_missing_page_does_not_exist(self):
        self.assertFalse(FakeWiki().client().page_exists("Not found"))

    def test_empty_and_malformed_api_response_is_error(self):
        for data in ({}, {"query": {"pages":{}}}, {"error":{"code":"ratelimited"}},
                     {"query":{"pages":{"1":{"title":"Different","pageid":1,"ns":0}}}}):
            client = FakeWiki().client()
            client._request = Mock()
            client._request.return_value.json.return_value = data
            with self.assertRaises(RuntimeError):
                client.resolve_team_page("Jam")

    def test_block_is_not_not_found(self):
        client = FakeWiki().client()
        client._request = Mock(side_effect=LiquipediaBlocked("blocked"))
        with self.assertRaises(LiquipediaBlocked):
            client.resolve_team_page("Jam")

    def test_other_previously_successful_titles_offline(self):
        # Snapshot of progress titles, not a live check of their correctness.
        titles = json.loads((ROOT / "tests/history_page_titles_2026_12_18.json").read_text())
        self.assertEqual(len(titles), 68)
        for team, title in titles.items():
            with self.subTest(team=team):
                self.assertEqual(FakeWiki([title]).client().resolve_team_page(team), title)

    def test_strict_opponent_normalization(self):
        names = {"Jam", "Color", "Butterfly", "ASTRAL", "ex-Zero Tenacity", "THUNDERdOWNUNDER", "G2"}
        for raw, expected in [("JAM","Jam"), ("Space Jam","Space Jam"), ("Butterfly Knife","Butterfly Knife"),
                              ("ASTRAL Esports","ASTRAL"), ("ex-Z10","ex-Zero Tenacity"),
                              ("THUNDER dOWNUNDER","THUNDERdOWNUNDER"), ("Off Chops","Off Chops"),
                              ("G2 Esports","G2")]:
            self.assertEqual(resolve_to_canonical(raw, names), expected)


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.conn.executescript((ROOT / "db/schema.sql").read_text())
        self.cutoff = datetime(2026, 4, 22, tzinfo=timezone.utc)

    def tearDown(self):
        self.conn.close()

    def progress(self, team, page="Old/Matches"):
        self.conn.execute("INSERT INTO history_team_progress(team,status,liquipedia_page,matches_found,page_touched,content_hash) "
                          "VALUES (?, 'pending', ?, 7, 'old', 'old')", (team,page))
        self.conn.commit()

    @staticmethod
    def row(date, opp):
        return {"match_date_utc":date+"T12:00:00+00:00","opponent":opp,"tier":"B-Tier",
                "match_type":"Online","tournament":"Example","score_team":2,"score_opponent":0,
                "raw_score":"2:0","tournament_page":None}

    def test_not_found_resets_stale_page_and_cannot_skip(self):
        self.progress("Butterfly", "Nuclear TigeRES/Matches")
        client = FakeWiki().client()
        process_team(self.conn, client, "Butterfly", self.cutoff, touched="old", skip_if_unchanged=True)
        self.assertEqual(self.conn.execute("SELECT status,liquipedia_page,matches_found,page_touched,content_hash "
                                           "FROM history_team_progress").fetchone(),
                         ("not_found", None, 0, None, None))

    def test_new_source_and_rename_boundary(self):
        self.progress("THUNDERdOWNUNDER")
        client = FakeWiki(["Off Chops/Matches"]).client()
        client.fetch_rendered_html = Mock(return_value="fixture")
        rows = [self.row("2026-10-10","FlyQuest"), self.row("2026-10-11","FlyQuest"),
                self.row("2026-10-12","FlyQuest"), self.row("2026-10-09","Off Chops"),
                self.row("2026-04-21","FlyQuest")]
        with patch("collect_history.parse_matches_table",return_value=rows) as parse:
            process_team(self.conn, client, "THUNDERdOWNUNDER", self.cutoff)
            parse.assert_called_once_with("fixture",team_name="Off Chops")
        self.assertEqual(self.conn.execute("SELECT team,opponent,source_page FROM historical_matches").fetchall(),
                         [("THUNDERdOWNUNDER","FlyQuest","Off Chops/Matches")])
        self.assertEqual(self.conn.execute("SELECT status,matches_found FROM history_team_progress").fetchone(),
                         ("ok",1))

    def test_empty_parse_is_not_success(self):
        self.progress("Jam")
        client = FakeWiki(["Jam/Matches"]).client()
        client.fetch_rendered_html = Mock(return_value="fixture")
        with patch("collect_history.parse_matches_table",return_value=[]):
            process_team(self.conn, client, "Jam", self.cutoff)
        self.assertEqual(self.conn.execute("SELECT status FROM history_team_progress").fetchone(),("error",))

    def test_health_flags_but_preserves_contaminated_rows(self):
        self.conn.execute("INSERT INTO historical_matches(match_date_utc,team,opponent,source_page,collected_utc) "
                          "VALUES ('2026-10-11','Butterfly','X','DONSTU Esports/Matches','2026-10-12')")
        errors = check_known_history_source_errors(self.conn)
        self.assertEqual(errors[0][0],"VIRHE")
        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM historical_matches").fetchone(),(1,))

if __name__ == "__main__":
    unittest.main()
