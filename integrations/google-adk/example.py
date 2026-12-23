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
root_agent=f.google_team("gemini-2.5-flash")
assert len(root_agent.sub_agents)==2
if "--model" in sys.argv:
 from google.adk.runners import InMemoryRunner
 import asyncio
 print(asyncio.run(InMemoryRunner(agent=root_agent).run_debug("Design and test one original game.")))
print("google-adk check OK")
