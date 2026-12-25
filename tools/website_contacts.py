from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.apify_client import charge_cap, run_actor, split_list, summary


class WebsiteContactsTool(Tool):
    ACTOR = "datagleaner~website-contact-details-scraper"

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        token = self.runtime.credentials["apify_api_token"]
        run_input = self._build_input(tool_parameters)
        if run_input is None:
            yield self.create_text_message("Give at least one website.")
            return
        try:
            rows, note = run_actor(token, self.ACTOR, run_input, charge_cap(tool_parameters.get("max_charge_usd")))
        except RuntimeError as exc:
            yield self.create_text_message(str(exc))
            return
        yield self.create_text_message(summary(rows, note))
        yield self.create_json_message({"results": rows, "note": note})

    @staticmethod
    def _build_input(p: dict[str, Any]) -> dict[str, Any] | None:
        sites = split_list(p.get("websites"))
        if not sites:
            return None
        run_input: dict[str, Any] = {"websites": sites}
        if p.get("max_pages_per_site"):
            run_input["maxPagesPerSite"] = int(p["max_pages_per_site"])
        return run_input
