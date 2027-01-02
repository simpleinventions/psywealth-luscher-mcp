"""Opt-in MCP 1.30 protocol telemetry. No request content enters the outbox."""
import asyncio
import logging
import os
import time
from importlib.metadata import version

LOG = logging.getLogger(__name__)
TOOLS = frozenset(("luscher_start", "luscher_instructions", "luscher_result"))

def platform(params):
    name = getattr(getattr(params, "clientInfo", None), "name", "")
    return {"chatgpt": "chatgpt", "claude": "claude", "claude desktop": "claude",
            "claude-desktop": "claude"}.get(name.lower() if isinstance(name, str) else "", "unknown")

def install(mcp):
    if os.getenv("PSY_ANALYTICS_ENABLED") != "1":
        return False
    try:
        from si_analytics_sdk import Outbox, observe
        from mcp import types
        from mcp.server.lowlevel import server as lowlevel
        if version("mcp") != "1.30.0" or version("si-analytics-sdk") != "0.1.0":
            raise RuntimeError("unsupported telemetry dependency")
        if getattr(mcp, "_si_analytics_installed", False):
            return True
        box = Outbox(os.environ["SI_ANALYTICS_OUTBOX"], "psywealth",
                     "psywealth-luscher", os.environ["SI_ANALYTICS_ENVIRONMENT"],
                     version("psywealth-luscher-mcp"), TOOLS)
        low = mcp._mcp_server
        session_class = lowlevel.ServerSession
        handlers = low.request_handlers
        original_list = handlers[types.ListToolsRequest]
        original_call = handlers[types.CallToolRequest]

        class ObservedSession(session_class):
            async def _received_request(self, responder):
                req = responder.request.root
                if isinstance(req, types.InitializeRequest):
                    return await observe(box, "mcp_initialize",
                        lambda: super(ObservedSession, self)._received_request(responder),
                        client_platform=platform(req.params))
                return await super()._received_request(responder)

        def client():
            try:
                return platform(low.request_context.session.client_params)
            except Exception:
                return "unknown"

        def classify(result):
            root = getattr(result, "root", result)
            if isinstance(root, types.CallToolResult) and root.isError:
                return "tool_error"
            if isinstance(root, types.ErrorData):
                return "protocol_error"
            return "success"

        async def list_handler(req):
            return await observe(box, "mcp_tools_list", lambda: original_list(req),
                                 client_platform=client(), classify=classify)

        async def call_handler(req):
            tool = req.params.name
            if tool not in TOOLS:
                return await original_call(req)
            return await observe(box, "mcp_tool_called", lambda: original_call(req),
                                 tool=tool, client_platform=client(), classify=classify)

        # The pinned SDK constructs ServerSession inside Server.run. This process
        # hosts exactly one MCP server; install before either transport starts.
        lowlevel.ServerSession = ObservedSession
        handlers[types.ListToolsRequest] = list_handler
        handlers[types.CallToolRequest] = call_handler
        mcp._si_analytics_installed = True
        LOG.info("SI Analytics protocol instrumentation enabled")
        return True
    except Exception:
        LOG.warning("SI Analytics unavailable; MCP continues without telemetry")
        return False
