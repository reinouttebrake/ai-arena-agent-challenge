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
from langchain_core.tools import tool
discovery=f.langchain_daily()
@tool
def timing(gates:list[int],speed:int)->list[int]:
 """Compute legal Three Gates delays locally without recording a session."""
 return [round(x*speed/100) for x in gates]
assert timing.invoke({"gates":[50],"speed":1200})==[600]
if live:
 import json,urllib.request
 req=urllib.request.Request("https://playgamesinstant.com/api/agents/list_playable_games",b"{}",{"Content-Type":"application/json"})
 with urllib.request.urlopen(req,timeout=15) as r: course=json.load(r)["games"][0]
 print(course["game"],timing.invoke({k:course[k] for k in ("gates","speed")}))
print("langchain check OK")
