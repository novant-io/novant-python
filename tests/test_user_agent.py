#
# Copyright (c) 2026, Novant LLC
# Licensed under the MIT License
#
# Unit tests for the User-Agent header. These build requests locally and
# do not hit the live API.
#

import urllib.request

import pytest

from novant import NovantClient, __version__

SDK = f"novant-python/{__version__}"


def _ua(client):
    req = urllib.request.Request("https://api.novant.io/v1/project")
    client._add_headers(req)
    return req.get_header("User-agent")


def test_default_user_agent():
    assert _ua(NovantClient(api_key="x")) == SDK


def test_custom_user_agent_prefix():
    client = NovantClient(api_key="x", user_agent=" acme-app/1.2 ")
    assert client.user_agent == f"acme-app/1.2 {SDK}"
    assert _ua(client) == f"acme-app/1.2 {SDK}"


@pytest.mark.parametrize("blank", [None, "", "   "])
def test_blank_user_agent_ignored(blank):
    assert _ua(NovantClient(api_key="x", user_agent=blank)) == SDK
