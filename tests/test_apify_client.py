import json
import pathlib
import sys

import httpx
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from tools import apify_client  # noqa: E402

SITES = "datagleaner~website-contact-details-scraper"
TEAM = apify_client.TEAM_ACTOR


@pytest.fixture
def run(monkeypatch):
    real = httpx.Client

    def call(message, actor=SITES, rows=1, status="SUCCEEDED", summary=None, run_input=None):
        def handler(request):
            if "/key-value-stores/" in request.url.path:
                return httpx.Response(200 if summary is not None else 404, json=summary)
            if "/datasets/" in request.url.path:
                offset = int(request.url.params["offset"])
                return httpx.Response(200, json=[{"i": i} for i in range(rows)][offset:offset + 1000])
            data = {"id": "r1", "status": status, "statusMessage": message,
                    "defaultDatasetId": "d1", "defaultKeyValueStoreId": "k1"}
            assert json.loads(request.content) == (run_input or {})
            return httpx.Response(201, json={"data": data})

        monkeypatch.setattr(apify_client.httpx, "Client",
                            lambda **kw: real(transport=httpx.MockTransport(handler), **kw))
        return apify_client.run_actor("tok", actor, run_input or {}, 0.5)

    return call


@pytest.mark.parametrize("message, cut", [
    ("Done: 2 sites. Stopped at your max charge: 2 sites with an email billed, 0 not started.", False),
    ("Done: 2 sites. Stopped at your max charge: 2 sites with an email billed, 1 not started.", True),
    ("Done: 2 sites. Stopped at your max charge: 2 sites with an email billed, 10 not started.", True),
    ("2 of 2 names looked up. Done: 2 of 2 companies matched; stopped at your max total charge.", False),
    ("2 of 12 names looked up. Done: 2 of 12 companies matched; stopped at your max total charge.", True),
    ("Stopped at your max charge: remaining sites were not crawled.", True),
    ("Done: 2 sites with an email (billed).", False),
])
def test_a_cap_reached_on_the_last_item_is_a_finished_list(run, message, cut):
    rows, note = run(message)
    assert len(rows) == 1
    assert bool(note) is cut


@pytest.mark.parametrize("summary, run_input, cut", [
    ([{"peopleFound": 1, "peoplePushed": 1}], {}, False),
    ([{"peopleFound": 4, "peoplePushed": 1}], {}, True),
    ([{"peopleFound": 4, "peoplePushed": 1}], {"maxPeoplePerDomain": 1}, False),
    ([{"peopleFound": 4, "peoplePushed": 1}], {"maxPeoplePerDomain": 0}, True),
    (None, {}, True),
])
def test_people_held_back_by_the_cap_are_reported(run, summary, run_input, cut):
    message = "Done: 1 person found. Stopped at your max charge: 1 companies done, 0 not started."
    assert bool(run(message, TEAM, summary=summary, run_input=run_input)[1]) is cut


def test_every_page_is_returned_and_a_failed_run_says_so(run):
    assert len(run("Done.", rows=2100)[0]) == 2100
    assert "not finished" in run("Out of time.", status="TIMED-OUT")[1]
    with pytest.raises(RuntimeError, match="no results"):
        run("Bad input.", rows=0, status="FAILED")
