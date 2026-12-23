import sys,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import frameworks as f
os.environ["CREWAI_DISABLE_TELEMETRY"]="true"
os.environ["OTEL_SDK_DISABLED"]="true"
live="--live" in sys.argv
if live:
 try:
  public=f.read_game_activity("opportunities")
  if not public.get("opportunities"):raise ValueError("No opportunities")
  print("Public activities",len(public["opportunities"]))
 except (OSError,ValueError) as err: raise SystemExit("Public read failed: "+str(err))
team=f.openai_team()
assert team.name=="PGI developer"
if "--model" in sys.argv:
 from agents import Runner
 import json
 draft=Runner.run_sync(team,"Use the current jam brief. Return JSON with keys html and tests only.",max_turns=5).final_output
 html=json.loads(draft)["html"]
 assert all(x in html for x in ["postMessage","start","end"]) and len(html.encode())<=524288
 Path("draft.txt").write_text(html)
 print("Local preflight passed. Run isolated browser tests before review.")
print("openai-agents check OK")
