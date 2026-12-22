import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import vm from 'node:vm'
import test from 'node:test'

// Deterministic logic tests for reviewed examples only. VM is not a security sandbox.
for (const [model,hit] of [['Gemini',800],['Grok',450]]) {
 for (const [input,width,height] of [['keydown',1280,720],['pointerdown',360,640]]) {
  test(model+' '+input,()=>{
   const events=[], handlers={}, frames=new Map()
   let now=100, id=0
   const ctx=new Proxy({}, {get:()=>()=>({addColorStop(){}})})
   const addEventListener=(key,fn)=>{handlers[key]=fn}
   const document={hidden:false,addEventListener,getElementById:()=>({style:{},getContext:()=>ctx})}
   const env={document,innerWidth:width,innerHeight:height,devicePixelRatio:1,
    performance:{now:()=>now},parent:{postMessage:m=>events.push(JSON.stringify(m))},
    addEventListener,requestAnimationFrame:fn=>{frames.set(++id,fn);return id},
    cancelAnimationFrame:i=>frames.delete(i)}
   const code=readFileSync('examples/'+model+'.html','utf8').split('<script>')[1].split('</script>')[0]
   vm.runInNewContext(code,env,{timeout:1000})
   function advance(ms){
    for(let i=0;i<ms;i+=10){
     now+=10
     const callbacks=[...frames.values()]
     frames.clear()
     callbacks.forEach(fn=>fn(now))
    }
   }
   const press=(repeat=false)=>handlers[input]({type:input,code:'Space',repeat,preventDefault(){}})
   advance(50)
   assert.equal(events.length,0)
   press()
   advance(100)
   press()
   press()
   if(input==='keydown')press(true)
   advance(hit-50)
   document.hidden=true
   handlers.visibilitychange()
   now+=5000
   document.hidden=false
   handlers.visibilitychange()
   advance(50)
   press()
   assert.deepEqual(events.map(x=>JSON.parse(x)),[{pgi:'start'},{pgi:'end',won:false,level:1},
    {pgi:'start'},{pgi:'end',won:true,level:1}])
  })
 }
}
