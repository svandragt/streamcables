import json
from unittest.mock import Mock

import pytest
import requests

from streamcables import settings
from streamcables.streamcables import plugins


@pytest.fixture
def get(monkeypatch):
    get = Mock()
    monkeypatch.setattr(requests, "get", get)
    return get


def response(body, status=200):
    result = requests.Response()
    result.status_code = status
    result._content = body.encode()
    return result


def reader(monkeypatch, path="/stats?sid=2&json=1"):
    url = "https://radio.example" + path
    monkeypatch.setattr(settings, "config", {"shoutcast": {"url": url}})
    return plugins(["shoutcast.register"])[0]


def test_stats_uses_the_configured_stream_and_hashes_only_the_title(get, monkeypatch):
    poll = reader(monkeypatch)
    get.side_effect = [
        response(json.dumps({"streamstatus": 1, "songtitle": "  One   Two "})),
        response(
            json.dumps({"streamstatus": 1, "songtitle": "One Two", "bitrate": 128})
        ),
    ]
    first = poll()
    assert first["now"] == "One Two"
    assert poll()["hash"] == first["hash"]
    assert get.call_args.args[0] == "https://radio.example/stats?sid=2&json=1"


def test_legacy_title_may_contain_commas_and_entities(get, monkeypatch):
    poll = reader(monkeypatch, "/7.html?sid=2")
    get.return_value = response(
        "<html><head><title>Radio, status</title></head>"
        "<body>3,1,5,100,3,128,A &amp; B, live</body></html>"
    )
    assert poll()["now"] == "A & B, live"


def test_only_legacy_requests_use_a_browser_compatible_user_agent(get, monkeypatch):
    get.return_value = response("3,1,5,100,3,128,On air")
    assert reader(monkeypatch, "/7.html?sid=2")()["now"] == "On air"
    agent = get.call_args.kwargs["headers"]["User-Agent"]
    assert agent.startswith("Mozilla/")
    assert "StreamCables" in agent

    get.return_value = response('{"streamstatus":1,"songtitle":"On air"}')
    assert reader(monkeypatch)()["now"] == "On air"
    assert "User-Agent" not in (get.call_args.kwargs.get("headers") or {})


def test_shoutcast_to_stdout(get, monkeypatch, capsys):
    get.return_value = response('{"streamstatus":1,"songtitle":"On air"}')
    publish = plugins(["stdout.register"])[0]
    publish(reader(monkeypatch)())
    assert "Now playing: On air" in capsys.readouterr().out


@pytest.mark.parametrize(
    "unavailable",
    [
        requests.Timeout(),
        response("Unavailable", 503),
        response("Not JSON"),
        response("[]"),
        response('{"streamstatus":0,"songtitle":"Stale"}'),
        response('{"streamstatus":1,"songtitle":null}'),
        response('{"streamstatus":1,"songtitle":" "}'),
    ],
)
def test_skips_unavailable_source_and_recovers(get, monkeypatch, unavailable):
    poll = reader(monkeypatch)
    get.side_effect = [unavailable, response('{"streamstatus":1,"songtitle":"Back"}')]
    assert poll() is None
    assert poll()["now"] == "Back"


@pytest.mark.parametrize("body", ["<html>Error</html>", "3,0,5,100,3,128,Stale"])
def test_legacy_missing_or_offline_source(get, monkeypatch, body):
    get.return_value = response(body)
    assert reader(monkeypatch, "/7.html")() is None
