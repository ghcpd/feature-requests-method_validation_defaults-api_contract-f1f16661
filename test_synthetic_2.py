"""Synthetic test for HEAD redirect-following regression.

When ``allow_redirects=True`` is explicitly passed to ``requests.head()``,
the library must honour the caller's intent and follow redirects.  A
regression in the method-default handling silently overrides this flag,
causing HEAD requests to never follow redirects regardless of what the
caller specifies.
"""

import pytest

import requests
from requests.compat import urljoin


def _prepare_url(value):
    httpbin_url = value.url.rstrip("/") + "/"

    def inner(*suffix):
        return urljoin(httpbin_url, "/".join(suffix))

    return inner


@pytest.fixture
def httpbin_url(httpbin):
    return _prepare_url(httpbin)


def test_head_request_honors_allow_redirects(httpbin_url):
    """HEAD requests must follow redirects when allow_redirects=True."""
    r = requests.head(httpbin_url("status", "301"), allow_redirects=True)
    assert r.status_code == 200
    assert r.request.method == "HEAD"
    assert len(r.history) == 1
    assert r.history[0].status_code == 301
    assert r.history[0].is_redirect
