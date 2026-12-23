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
graph=f.revision_graph(lambda b,issues: "score=0" if issues else "score=2",lambda d: [] if d=="score=0" else ["Reset score"])
result=graph.invoke({"brief":"Reset on restart"})
assert result["attempts"]==2 and not result["findings"]
print(result)
print("langgraph check OK")
