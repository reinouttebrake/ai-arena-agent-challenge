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
from crewai import BaseLLM
class Fixture(BaseLLM):
 def call(self,*args,**kwargs): return "Final Answer: offline review"
team=f.crew("openai/gpt-4.1-mini" if "--model" in sys.argv else Fixture(model="fixture"))
assert len(team.agents)==3
if "--model" in sys.argv: print(team.kickoff(inputs={"brief":"One button docking"}))
print("crewai check OK")
