"""Wire-level smoke test over stdio, without touching production."""
import json
import sys
import unittest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl

URI = "ui://widget/luscher-v040.html"
ORDER = ["gray", "blue", "green", "red", "yellow", "violet", "brown", "black"]

def unpack(result):
    if result.isError:
        raise AssertionError(str(result.content))
    return result.structuredContent or json.loads(result.content[0].text)

class AppsTests(unittest.IsolatedAsyncioTestCase):
    async def test_ui_and_scoring(self):
        params = StdioServerParameters(command=sys.executable,
            args=["-m", "psywealth_luscher.server"],
            env={"PSY_TRANSPORT": "stdio"})
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = {t.name: t for t in (await session.list_tools()).tools}
                self.assertEqual(set(tools), {"luscher_start", "luscher_result", "luscher_instructions"})
                self.assertEqual(tools["luscher_start"].meta["ui"]["resourceUri"], URI)
                for tool in tools.values():
                    self.assertTrue(tool.annotations.readOnlyHint)
                resource = await session.read_resource(AnyUrl(URI))
                self.assertEqual(resource.contents[0].mimeType, "text/html;profile=mcp-app")
                self.assertIn("ui/initialize", resource.contents[0].text)
                self.assertIn("luscher_result", resource.contents[0].text)
                self.assertIn('id="color-only"', resource.contents[0].text)
                self.assertIn('id="skip-checkin"', resource.contents[0].text)
                self.assertIn('input.type="range"', resource.contents[0].text)
                self.assertIn("renderRatings", resource.contents[0].text)
                self.assertEqual(len(unpack(await session.call_tool("luscher_start", {}))["colors"]), 8)
                result = unpack(await session.call_tool("luscher_result", {"first": ORDER, "second": ORDER[::-1]}))
                self.assertEqual(result["spearman_rho_between_passes"], -1.0)
                self.assertIsNone(result["self_report"])
                self.assertEqual(result["reflection_report"]["state"], [])
                self.assertEqual(len(result["reflection_report"]["themes"]), 3)
                for locale in ("en", "es", "ru"):
                    data = unpack(await session.call_tool("luscher_start", {"locale": locale}))
                    self.assertEqual(data["locale"], locale)
                    self.assertEqual(len(data["colors"]), 8)
                    for key in ("choice_title", "color_only", "add_checkin", "skip_checkin", "mood_short", "select_rating"):
                        self.assertTrue(data["ui"][key])
                    skipped = unpack(await session.call_tool("luscher_result", {"first": ORDER, "second": ORDER, "locale": locale, "checkin": {}}))
                    self.assertIsNone(skipped["self_report"])
                    report = unpack(await session.call_tool("luscher_result", {"first": ORDER, "second": ORDER[::-1], "locale": locale, "checkin": {"mood": 0, "energy": 10}}))
                    self.assertEqual(report["locale"], locale)
                    self.assertEqual(report["spearman_rho_between_passes"], -1.0)
                    self.assertEqual(report["self_report"]["ratings"], {"mood": 0, "energy": 10})
                    self.assertIsNone(report["clinical_interpretation"])
                    self.assertEqual({x["id"]: x["value"] for x in report["reflection_report"]["state"]}, {"mood": 0, "energy": 10})
                invalid = await session.call_tool("luscher_result", {"first": ORDER, "second": ORDER, "checkin": {"mood": 11}})
                self.assertTrue(invalid.isError)
                bad = await session.call_tool("luscher_result", {"first": ORDER[:-1], "second": ORDER})
                self.assertTrue(bad.isError)
