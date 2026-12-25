'use strict'
// Every story contributes once. Common gatherings carry less evidence.
function matchPersona(book, marks) {
  const spec = book.personality
  if (!spec) return null
  const scores = new Map(spec.types.map(t => [t.id, {type:t, score:0, reasons:[]}]))
  for (const e of book.events) {
    const m = marks[e.id]
    if (!m || !e.traits?.length) continue
    const base = Object.entries(spec.weights).reduce((n,[k,w])=>n+(m[k]===true?w:0),0)
    if (base <= 0) continue
    for (const id of e.traits) {
      const points = base * (e.common ? spec.commonWeight : 1) / e.traits.length
      const result = scores.get(id)
      result.score += points
      if (points > 0) result.reasons.push({event:e,points})
    }
  }
  const ranked = Array.from(scores.values()).sort((a,b) => b.score-a.score)
  const first = ranked[0]
  if (!first.score) return null
  if (ranked[1] && Math.abs(first.score-ranked[1].score)<1e-7) return {tie:true}
  first.reasons.sort((a,b)=>b.points-a.points)
  return first
}
if (typeof module!=='undefined') module.exports = matchPersona
