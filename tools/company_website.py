from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.apify_client import charge_cap, run_actor, split_list, summary


class CompanyWebsiteTool(Tool):
    ACTOR = "datagleaner~company-domain-finder"

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        token = self.runtime.credentials["apify_api_token"]
        run_input = self._build_input(tool_parameters)
        if run_input is None:
            yield self.create_text_message("Give at least one company name.")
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
        companies = [c for c in str(p.get("companies") or "").replace(";", "\n").splitlines() if c.strip()]
        if not companies:
            return None
        run_input: dict[str, Any] = {"companies": [c.strip() for c in companies]}
        if p.get("country"):
            run_input["country"] = str(p["country"]).strip()
        if p.get("min_confidence") not in (None, ""):
            run_input["minConfidence"] = float(p["min_confidence"])
        return run_input
