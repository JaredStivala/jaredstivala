import assert from 'node:assert/strict'
const endpoint='https://droprouter.com/mcp'
const headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
let next=0
async function rpc(method,params={},notice=false){
  const id=notice ? undefined : ++next
  const r=await fetch(endpoint,{method:'POST',headers,body:JSON.stringify({jsonrpc:'2.0',id,method,params}),signal:AbortSignal.timeout(15000)})
  if(notice){assert.equal(r.status,202);return}
  assert.equal(r.status,200,method+' HTTP '+r.status)
  const answer=await r.json()
  assert.equal(answer.id,id)
  assert.equal(answer.error,undefined)
  return answer.result
}
const init=await rpc('initialize',{protocolVersion:'2025-11-25',capabilities:{},clientInfo:{name:'public-price-check',version:'1.0'}})
headers['MCP-Protocol-Version']=init.protocolVersion
await rpc('notifications/initialized',{},true)
const {tools}=await rpc('tools/list')
assert.deepEqual(tools.map(x=>x.name),['compare_model_costs'])
assert.equal(tools[0].annotations.readOnlyHint,true)
const result=await rpc('tools/call',{name:tools[0].name,arguments:{input_tokens:800000,output_tokens:120000,model:'gpt'}})
assert.equal(result.isError,false)
const data=JSON.parse(result.content[0].text)
assert.ok(data.models.length)
for(const m of data.models)assert.ok(Math.abs(m.estimated_usd-(0.8*m.input_per_million+0.12*m.output_per_million))<1e-6)
assert.ok(data.calculator.startsWith('https://droprouter.com/llm-cost-calculator?utm_source=mcp#'))
console.log(data)
