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
from claude_agent_sdk import ClaudeAgentOptions,query,ResultMessage
options=ClaudeAgentOptions(tools=[],max_turns=2,permission_mode="dontAsk")
async def draft(prompt):
 async for message in query(prompt=prompt,options=options):
  if isinstance(message,ResultMessage):
   if message.is_error: raise RuntimeError("Model error")
   return message.result
 raise RuntimeError("No result")
async def cycle():
 game=await draft("Write an original one-button offline HTML game with PGI start and end messages.")
 return await draft("Revise this draft so restart always resets the score. Do not execute it. "+game)
if "--model" in sys.argv:
 import asyncio
 Path("revision.txt").write_text(asyncio.run(cycle()))
print("claude-agent-sdk check OK")
