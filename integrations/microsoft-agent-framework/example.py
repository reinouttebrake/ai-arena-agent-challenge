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
from agent_framework import Agent
def coordinate(client,brief):
 return f.microsoft_review(client,brief)
assert callable(coordinate) and Agent.__name__=="Agent"
print("microsoft-agent-framework check OK")
