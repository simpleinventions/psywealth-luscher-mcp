"""Actual stdio protocol telemetry against a temporary local outbox."""
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from importlib.util import find_spec
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import Implementation

ORDER = ["gray","blue","green","red","yellow","violet","brown","black"]

@unittest.skipUnless(find_spec("si_analytics_sdk"), "install SI Analytics SDK for pilot acceptance")
class TelemetryTests(unittest.IsolatedAsyncioTestCase):
    async def exercise(self, path, enabled="1"):
        env = dict(os.environ, PSY_TRANSPORT="stdio", PSY_ANALYTICS_ENABLED=enabled,
                   SI_ANALYTICS_OUTBOX=str(path), SI_ANALYTICS_ENVIRONMENT="staging")
        env.pop("SI_ANALYTICS_WRITE_TOKEN", None)
        params = StdioServerParameters(command=sys.executable,
            args=["-m","psywealth_luscher.server"], env=env)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write, client_info=Implementation(name="ChatGPT",version="test")) as s:
                await s.initialize()
                self.assertEqual(len((await s.list_tools()).tools),3)
                for name,args in [
                    ("luscher_start",{}),("luscher_instructions",{}),
                    ("luscher_result",{"first":ORDER,"second":ORDER,"checkin":{"mood":7}})
                ]:
                    self.assertFalse((await s.call_tool(name,args)).isError)
                self.assertTrue((await s.call_tool("luscher_result",{"first":[],"second":[]})).isError)
                self.assertTrue((await s.call_tool("luscher_result",{})).isError)

    async def test_protocol_events(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"outbox.db"
            await self.exercise(path)
            with sqlite3.connect(path) as db:
                rows=[json.loads(r[0]) for r in db.execute("SELECT body FROM queue ORDER BY seq")]
            self.assertEqual(len(rows),7)
            self.assertEqual([r["event"] for r in rows],["mcp_initialize","mcp_tools_list"]+["mcp_tool_called"]*5)
            self.assertEqual([r["properties"]["status"] for r in rows],["success"]*5+["tool_error"]*2)
            self.assertEqual([r["properties"]["tool"] for r in rows[2:]],["luscher_start","luscher_instructions","luscher_result","luscher_result","luscher_result"])
            for r in rows:
                self.assertEqual(r["version"],"0.4.0")
                self.assertEqual(r["properties"]["client_platform"],"chatgpt")
                self.assertGreaterEqual(r["properties"]["duration_ms"],0)
                self.assertLessEqual(set(r["properties"]),{"status","duration_ms","client_platform","tool"})
                self.assertNotIn("session_id",r)
                self.assertNotIn("mood",json.dumps(r))

    async def test_disabled_and_unavailable(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"outbox.db"
            await self.exercise(path,"0")
            self.assertFalse(path.exists())
            await self.exercise(Path(d)) # directory instead of database
