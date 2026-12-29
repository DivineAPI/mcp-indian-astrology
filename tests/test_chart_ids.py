"""The birth chart and matching chart tools must send chart_id in the exact spelling the API accepts.

The API compares chart_id letter by letter: D1 to D60, SUN and MOON only in capitals,
chalit and cuspal only in small letters. Any other spelling gets "Please enter valid chart id."

With the server's packages installed (pip install .), run from the repo root:
    python -m unittest discover tests
"""

import asyncio
import importlib.util
import logging
import os
import unittest
from pathlib import Path
from unittest import mock

import httpx

ROOT = Path(__file__).resolve().parent.parent

# The hosted server runs server.py; PyPI ships the copy inside the package.
COPIES = ["server.py", "divineapi_indian_astrology_mcp/server.py"]

BIRTH = {
    "full_name": "Test Person", "gender": "male",
    "day": "24", "month": "05", "year": "1990", "hour": "14", "min": "30",
    "place": "New Delhi", "lat": "28.6139", "lon": "77.2090", "tzone": "5.5",
}
COUPLE = {f"{person}_{field}": value for person in ("p1", "p2") for field, value in BIRTH.items()}

TOOLS = [
    ("divine_get_horoscope_chart", BIRTH, "/indian-api/v1/horoscope-chart/"),
    ("divine_get_matching_horoscope_chart", COUPLE, "/indian-api/v1/matching/horoscope-chart/"),
]

# chart_id as the caller writes it: chart_id as the API must get it
SPELLINGS = {
    "sun": "SUN", "Sun": "SUN", "SUN": "SUN",
    "moon": "MOON", "Moon": "MOON", "MOON": "MOON",
    "chalit": "chalit", "Chalit": "chalit", "CHALIT": "chalit",
    "cuspal": "cuspal", "Cuspal": "cuspal", "CUSPAL": "cuspal",
    "D1": "D1", "d9": "D9", "D60": "D60",
}


def load_server(copy):
    """Import one copy of server.py with made-up credentials."""
    spec = importlib.util.spec_from_file_location("server_under_test", ROOT / copy)
    module = importlib.util.module_from_spec(spec)
    env = {"MCP_TRANSPORT": "stdio", "DIVINE_API_KEY": "test-key", "DIVINE_AUTH_TOKEN": "test-token"}
    with mock.patch.dict(os.environ, env):
        spec.loader.exec_module(module)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    return module


def paths_asked(server, tool, arguments):
    """Call one tool with only the network replaced; return the path of every request it made."""
    paths = []

    def answer(request):
        paths.append(request.url.path)
        return httpx.Response(200, json={"success": "1", "data": {"svg": "<svg/>", "data": {}}})

    real_client = httpx.AsyncClient
    with mock.patch.object(httpx, "AsyncClient", lambda: real_client(transport=httpx.MockTransport(answer))):
        asyncio.run(server.mcp.call_tool(tool, arguments))
    return paths


class ChartIdTest(unittest.TestCase):
    def test_chart_id_is_sent_in_the_spelling_the_api_accepts(self):
        for copy in COPIES:
            server = load_server(copy)
            for tool, details, path in TOOLS:
                for written, sent in SPELLINGS.items():
                    with self.subTest(copy=copy, tool=tool, chart_id=written):
                        asked = paths_asked(server, tool, {**details, "chart_id": written})
                        self.assertEqual(asked, [path + sent])


if __name__ == "__main__":
    unittest.main()
