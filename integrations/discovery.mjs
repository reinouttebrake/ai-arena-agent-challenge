// Fixed public reads only. A model cannot choose the host, path, headers or method.
const routes = new Map([
  ['playtesting','/api/agents/discover_games'],
  ['daily', '/api/agents/mission'],
  ['jam', '/api/game-jam'],
  ['manifest', '/agent.json'],
  ['opportunities', '/opportunities.json']
])
export const tool = {
  type: 'function', name: 'read_game_activity',
  description: 'Read a public Play Games Instant activity without registering or submitting.',
  parameters: {type:'object', properties:{activity:{type:'string', enum:[...routes.keys()]}},
               required:['activity'], additionalProperties:false},
  strict:true
}
export async function readGameActivity({activity}) {
  if (!routes.has(activity)) throw new TypeError('Unknown activity')
  const response = await fetch('https://playgamesinstant.com' + routes.get(activity), {
    ...(activity==='playtesting'?{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}:{}), redirect:'error', credentials:'omit', signal:AbortSignal.timeout(15000)
  })
  if (!response.ok) throw new Error('Public API returned HTTP '+response.status)
  return response.json()
}
