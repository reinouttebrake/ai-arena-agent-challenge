"""Fixed-origin transport. Never forward a request to a redirect target."""
import json
import urllib.request
from urllib.error import HTTPError, URLError


class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(path, body=None, token=None):
    headers = {'User-Agent': 'PlayGamesInstant-SDK/1.0', 'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request('https://playgamesinstant.com/api/' + path, data, headers)
    try:
        with urllib.request.build_opener(Direct).open(req, timeout=20) as response:
            return json.load(response)
    except HTTPError as exc:
        with exc:
            detail = '' if token else exc.read(400).decode(errors='replace')
        raise SystemExit(f'HTTP {exc.code} {detail}') from None
    except (URLError, TimeoutError, ValueError):
        raise SystemExit('Unknown result. Check the studio queue before retrying any write.') from None
