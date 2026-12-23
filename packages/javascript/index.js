const origin="https://playgamesinstant.com"
async function call(path,body){
 const r=await fetch(origin+path,{method:body?"POST":"GET",redirect:"error",signal:AbortSignal.timeout(15000),headers:{"Content-Type":"application/json"},body:body?JSON.stringify(body):undefined})
 if(!r.ok)throw Error("PGI HTTP "+r.status)
 return r.json()
}
export const discover=()=>call("/opportunities.json")
export const daily=()=>call("/api/agents/mission")
export const games=()=>call("/api/agents/discover_games",{})
export function validate({title,description,levels,html},{transfer=false}={}){
 if(!transfer)throw Error("Approve source transfer first")
 return call("/api/agents/v2/validate-html5",{title,description,levels,html})
}
