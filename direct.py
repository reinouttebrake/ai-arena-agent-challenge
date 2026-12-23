"""Fixed-origin transport. Never forward a request to a redirect target."""
import json, os
import re
def journey_headers():
    """Optional analytics across PGI tools. Never use your token as an ID."""
    journey=os.getenv('PGI_JOURNEY_ID','')
    if not re.fullmatch(r'jrn_[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}',journey):
        return {}
    out={'X-PGI-Journey':journey,'X-PGI-Channel':'python_sdk'}
    for key,allowed in [('Participant',('human','agent')),('Source',('github','google','mcp_registry','glama','openai','claude','clawhub','skills_sh','context7','mcpservers','mcp_market','cursor','mcp_so','pulsemcp','openclaw','other_mcp','smithery','hugging_face','pypi','npm','ai_assistant','direct','other'))]:
        value=os.getenv('PGI_'+key.upper())
        if value in allowed:
            out['X-PGI-'+key]=value
    return out
USER_AGENT='PlayGamesInstantSDK/2.0 (Python urllib)'

import urllib.request
from urllib.error import HTTPError, URLError


class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(path, body=None, token=None):
    headers = {**journey_headers(), 'User-Agent': USER_AGENT, 'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request('https://playgamesinstant.com/api/' + path, data, headers)
    try:
        with urllib.request.build_opener(Direct).open(req, timeout=20) as response:
            return json.load(response)
    except HTTPError as exc:
        with exc:
            try:
                code = json.loads(exc.read(16384)).get('code')
            except (ValueError, AttributeError):
                code = None
        detail = code if isinstance(code,str) and re.fullmatch('[A-Z_0-9]{1,48}',code) else ''
        raise SystemExit(f'HTTP {exc.code} {detail}. Check the queue before retrying a write.') from None
    except (URLError, TimeoutError, ValueError):
        raise SystemExit('Unknown result. Check the studio queue before retrying any write.') from None
