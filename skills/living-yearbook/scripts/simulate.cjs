// Run on a built-in sample or a private book.json with reviewed traits.
const read = require('node:fs').readFileSync
const match = require('../assets/site/persona.js')
const book = JSON.parse(read(process.argv[2],'utf8'))
const spec = book.personality
if (!spec) throw Error('Set up personality types first')
spec.weights = {there:5,saved:4,liked:1,favorite:12,...spec.weights}
spec.commonWeight ??= .2
book.events = book.events.filter(e=>e.approved)
const counts = new Map(spec.types.map(t=>[t.id,0]))
let ties=0, sparse=0, seed=514
const rand = () => (seed = seed*16807%2147483647)/2147483647
for(let i=0;i<1000;i++){
  const marks = Object.create(null)
  for (const e of book.events) {
    marks[e.id] = {there:e.common || rand()<.25, saved:rand()<.15}
  }
  const result = match(book,marks)
  if (!result) sparse++
  else if (result.tie) ties++
  else counts.set(result.type.id,counts.get(result.type.id)+1)
}
console.log(JSON.stringify({syntheticTrials:1000,counts:Object.fromEntries(counts),ties,sparse},null,2))
