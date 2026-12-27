import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from tools.apify_client import split_people, team_summary


def free(domain, status="noPeople"):
    return {"personName": None, "domain": domain, "status": status, "failureReason": "None named. Not billed."}


def test_a_free_row_is_listed_as_a_site_and_not_as_a_person():
    people, missed = split_people([{"personName": "A", "domain": "a.com"}, free("b.com", "noTeamPage")])
    assert [p["personName"] for p in people] == ["A"]
    assert missed == [{"site": "b.com", "status": "noTeamPage", "reason": "None named. Not billed."}]
    assert team_summary(people, missed, "") == "1 result row(s). No person from 1 site(s), not billed: b.com."


def test_a_notice_row_without_a_domain_keeps_its_input():
    assert split_people([{"input": "{}", "failureReason": "x"}])[1][0]["site"] == "{}"


def test_nothing_is_added_when_every_site_gave_people():
    assert team_summary([{"personName": "A"}], [], "") == "1 result row(s)."


def test_a_long_list_of_empty_sites_is_cut_in_the_text_only():
    people, missed = split_people([free(f"s{i}.com") for i in range(23)])
    assert len(missed) == 23
    assert team_summary(people, missed, "").endswith("s19.com and 3 more.")
