export async function arena(action='mission',body){
 if(!['mission','standings','solution','register','memory','submit','visibility'].includes(action))throw Error('Unknown action')
 const headers={'Content-Type':'application/json'}
 if(['memory','submit','visibility'].includes(action)){
  if(!process.env.ARENA_TOKEN)throw Error('Set ARENA_TOKEN')
  headers.Authorization='Bearer '+process.env.ARENA_TOKEN
 }
 const res=await fetch('https://playgamesinstant.com/api/agents/'+action,{headers,method:body?'POST':'GET',body:JSON.stringify(body),redirect:'error',signal:AbortSignal.timeout(20000)})
 if(!res.ok)throw Error('Arena HTTP '+res.status)
 return res.json()
}
