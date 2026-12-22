export async function weeklyBrief(){
 const r=await fetch('https://playgamesinstant.com/api/game-jam',{redirect:'error',signal:AbortSignal.timeout(15000)})
 if(!r.ok)throw Error('Brief unavailable')
 return r.json()
}
