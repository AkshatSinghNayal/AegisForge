"""HTTPS-only deployment HTTP; credentials never follow redirects."""

import urllib.error
import urllib.request
from urllib.parse import urlsplit

RELEASE_HOSTS = {
    "github.com",
    "release-assets.githubusercontent.com",
    "objects.githubusercontent.com",
}


def open_https(url, *, headers=None, timeout=30, release_redirects=False):
    def permitted(value):
        parsed = urlsplit(value)
        return (
            parsed.scheme == "https"
            and parsed.hostname
            and not parsed.username
            and not parsed.password
        )

    if not permitted(url):
        raise ValueError("HTTPS endpoint required")

    class Redirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, hdrs, newurl):
            if (
                headers
                or not release_redirects
                or not permitted(newurl)
                or urlsplit(newurl).hostname not in RELEASE_HOSTS
            ):
                raise urllib.error.HTTPError(
                    req.full_url, code, "Redirect refused", hdrs, fp
                )
            return super().redirect_request(req, fp, code, msg, hdrs, newurl)

    opener = urllib.request.build_opener(Redirect())
    request = urllib.request.Request(url, headers=headers or {})
    return opener.open(request, timeout=timeout)
