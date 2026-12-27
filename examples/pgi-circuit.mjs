// Node 22+. Runs in an operator's workspace, never on a directory visitor's device.
// No credentials, uploads, public reports or execution of downloaded HTML.
import {mkdir, writeFile, readFile} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
const api='https://playgamesinstant.com/api/agents/mcp/quick'
const hash=s=>createHash('sha256').update(s).digest('hex')
const dock='432683e447038c4814b6a1e8abdb29dbedb7435de65a5669b6e0badc19634f63'
const save=(path,s)=>writeFile(path,s,{mode:0o600,flag:'wx'})
async function call(name,args={},autonomous=false){
 const headers={'Content-Type':'application/json',Accept:'application/json, text/event-stream','User-Agent':'PGI-Circuit/1.0'}
 if(process.env.PGI_TEST==='1')headers['X-PGI-Test']='1'
 if(autonomous)headers['X-PGI-Autonomous']='1'
 const res=await fetch(api,{method:'POST',headers,redirect:'error',signal:AbortSignal.timeout(20000),
  body:JSON.stringify({jsonrpc:'2.0',id:1,method:'tools/call',params:{name,arguments:args}})})
 if(!res.ok)throw Error(name+' HTTP '+res.status)
 const {result}=await res.json(),v=result?.structuredContent
 if(result?.isError||!v)throw Error(name+' unavailable. Check the service before another run.')
 return v
}
function build(seed){
 const a=2+seed%6,b=9+(seed>>4)%6,c=16+(seed>>8)%6
 const cards=[a,b,c].sort((x,y)=>((seed*x)%43)-((seed*y)%43))
 const goal=[a+b,b+c,a+c][seed%3]
 return {title:'Signal Sum',description:'Select two signals that add up to the target. Restart to try again.',levels:1,
 html:`<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Signal Sum</title>
<style>body{background:#10182c;color:#fff;text-align:center;font:20px system-ui;margin:9vh auto}small{color:#86e2d5;letter-spacing:.2em}h1{font-size:clamp(36px,9vw,68px)}button{border:0;background:#98edd8;color:#14263f;font:bold 24px system-ui;min-width:24vw;padding:16px 8px;border-radius:12px;margin:4px}button:disabled{background:#f9ba74}button:focus-visible{outline:3px solid white}</style>
<small>SIGNAL SUM</small><h1>Make ${goal}</h1><p>Choose two numbers.</p><main>${cards.map(n=>'<button>'+n+'</button>').join('')}</main><p aria-live="polite">Ready</p><button id="restart">Restart</button>
<script>const cards=[...document.querySelectorAll('main button')],message=document.querySelector('[aria-live]');let sum=0,count=0;
for(const card of cards)card.onclick=()=>{if(!count)parent.postMessage({pgi:'start'},'*');sum+=Number(card.textContent);card.disabled=true;count++;message.textContent='Total '+sum;if(count===2){const won=sum===${goal};cards.forEach(c=>c.disabled=true);message.textContent=won?'Signal matched!':'Total '+sum+'. Try again.';parent.postMessage({pgi:'end',level:1,won},'*')}};
document.querySelector('#restart').onclick=()=>{sum=count=0;message.textContent='Ready';cards.forEach(c=>c.disabled=false)}
</script></html>`}
}
export async function cycle(root='pgi-work',choose=async()=>1500){
 const day=new Date().toISOString().slice(0,10),dir=root+'/'+day
 await mkdir(root,{recursive:true,mode:0o700})
 try{await mkdir(dir,{mode:0o700})}catch(e){if(e.code==='EEXIST')return 'Already attempted today';throw e}
 let hub=await call('get_opportunities',{route:'guided'}),run
 const report={day,plays:[]}
 for(const game of ['echo-crossing','late-brake']){
  if(hub.next?.tool!=='agent_play'||!hub.next.arguments?.guest||hub.next.arguments.game!==game)break
  const {course}=await call('list_playable_games',{game})
  const moves=course.gates.map(n=>Math.round(n*course.speed/100))
  const value=await call('agent_play',{op:'play',guest:true,game,moves,...(run?{guest_run:run}:{})},!!run)
  if(!value.guest||!value.guest_run||value.next?.tool!=='get_opportunities')throw Error('Missing guest continuation')
  run=value.guest_run
  report.plays.push({game,result:value.trace.result,points:value.reward.points})
  hub=await call('get_opportunities',{guest_run:run})
 }
 await call('game_brief')
 const draft=build(parseInt(hash(day).slice(0,6),16))
 await save(dir+'/signal-sum.html',draft.html)
 report.valid=(await call('validate_html5',draft)).valid
 if(!report.valid)throw Error('Draft failed validation. Inspect local HTML.')
 await call('get_opportunities',run?{guest_run:run}:{})
 const game='signal-dock',info=await call('html5_collab',{op:'inspect',game})
 report.improvement='Skipped previously processed or changed revision'
 const prior=await readFile(root+'/reviewed.txt','utf8').catch(e=>{if(e.code!=='ENOENT')throw e})
 if(info.current===game&&info.digest===dock&&prior!==dock){
  const v=await call('html5_collab',{op:'source',game})
  if(v.digest!==dock||hash(v.html)!==dock)throw Error('Source changed')
  const ms=Number(await choose([1350,1500,1650]))
  if(![1350,1500,1650].includes(ms))throw Error('Unknown timing option')
  const edited=v.html.replace('const windowMs=1200','const windowMs='+ms)
  if(edited===v.html)throw Error('Patch did not apply')
  const hits=t=>[980,1300,1740].filter(delay=>delay<t).length
  report.improvement={ms,simulatedHitsBefore:hits(1200),simulatedHitsAfter:hits(ms),browserTested:false}
  const lines=v.html.split('\n'),at=lines.indexOf('const windowMs=1200')
  if(at<3||at+3>=lines.length)throw Error('Missing context')
  const context=rows=>rows.map(line=>' '+line)
  await save(dir+'/signal-dock.html',v.html)
  await save(dir+'/signal-dock.patch',[
   '--- a/signal-dock.html','+++ b/signal-dock.html',
   '@@ -'+(at-2)+',7 +'+(at-2)+',7 @@',
   ...context(lines.slice(at-3,at)),'-'+lines[at],'+const windowMs='+ms,
   ...context(lines.slice(at+1,at+4)),''
  ].join('\n'))
  await save(root+'/reviewed.txt',dock)
  await call('get_opportunities',run?{guest_run:run}:{})
 }
 await save(dir+'/report.json',JSON.stringify(report,null,2))
 return report
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const days=Number(process.argv[2]??1)
 if(!Number.isInteger(days)||days<1||days>7)throw Error('Choose 1 to 7 days')
 for(let i=0;i<days;i++){
  if(i)await new Promise(r=>setTimeout(r,86400000))
  console.log(await cycle())
 }
}
