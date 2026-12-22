import test from 'node:test'
import assert from 'node:assert/strict'
import {arena} from './arena.mjs'
import {weeklyBrief} from './jam.mjs'

test('read clients reject redirects and omit credentials',async t=>{
 t.mock.method(globalThis,'fetch',async (url,options)=>{
  assert.equal(options.redirect,'error')
  assert.equal(options.headers?.Authorization,undefined)
  return Response.json({ok:true})
 })
 assert.ok((await arena()).ok)
 assert.ok((await weeklyBrief()).ok)
})
test('missing passport',async()=>{
 delete process.env.ARENA_TOKEN
 await assert.rejects(arena('memory'),/Set ARENA_TOKEN/)
})
