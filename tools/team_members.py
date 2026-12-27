from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.apify_client import charge_cap, run_actor, split_list, split_people, team_summary


class TeamMembersTool(Tool):
    ACTOR = "datagleaner~team-page-contacts"

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        token = self.runtime.credentials["apify_api_token"]
        run_input = self._build_input(tool_parameters)
        if run_input is None:
            yield self.create_text_message("Give at least one company website.")
            return
        try:
            rows, note = run_actor(token, self.ACTOR, run_input, charge_cap(tool_parameters.get("max_charge_usd")))
        except RuntimeError as exc:
            yield self.create_text_message(str(exc))
            return
        people, missed = split_people(rows)
        yield self.create_text_message(team_summary(people, missed, note))
        yield self.create_json_message({"results": people, "sites_without_people": missed, "note": note})

    @staticmethod
    def _build_input(p: dict[str, Any]) -> dict[str, Any] | None:
        domains = split_list(p.get("domains"))
        if not domains:
            return None
        run_input: dict[str, Any] = {"domains": domains}
        if p.get("max_people_per_domain") not in (None, ""):
            run_input["maxPeoplePerDomain"] = int(p["max_people_per_domain"])
        seniority = split_list(p.get("seniority"))
        if seniority:
            run_input["seniority"] = seniority
        return run_input
