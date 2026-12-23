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
from pydantic_ai.models.test import TestModel
feedback=dict(level=1,expected="0",observed="4",reproduced=True,retest="Restart twice")
agent=f.feedback_agent(TestModel(custom_output_args=feedback))
assert agent.run_sync("Restart twice showed 4 instead of 0").output.model_dump()==feedback
print("pydantic-ai check OK")
