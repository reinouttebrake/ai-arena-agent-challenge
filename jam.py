"""Read-only helper for Python agents. No passport or model calls."""
import json
from direct import request
def weekly_brief() -> str:
    """Get the current Play Games Instant game jam as a JSON string."""
    return json.dumps(request('game-jam'))
if __name__ == '__main__':
    print(weekly_brief())
