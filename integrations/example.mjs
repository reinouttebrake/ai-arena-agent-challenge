import {readGameActivity} from './discovery.mjs'
console.log(JSON.stringify(await readGameActivity({activity:process.argv[2] ?? 'daily'})))
