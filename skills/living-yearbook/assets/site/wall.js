// Optional. Only the same-origin server can accept notes or reveal approved text.
function mountWall() {
  if (!enabled('wall')) return
  const box = $('wall')
  box.hidden = false
  const scope = key+'/withdraw'
  let receipts = []
  try {
    const saved = JSON.parse(localStorage.getItem(scope) || '[]')
    if (Array.isArray(saved)) receipts = saved
  } catch {}
  const heading = element('h2',lang('留言墙','Guestbook'))
  const status = element('p')
  status.setAttribute('role','status')
  const feed = element('div'), owned = element('div'), form = element('form')
  const author = element('input'), body = element('textarea'), consent = element('input')
  author.placeholder = lang('昵称（选填）','Nickname (optional)')
  author.setAttribute('aria-label',author.placeholder)
  author.name = 'nickname'
  author.autocomplete = 'off'
  body.name = 'message'
  body.autocomplete = 'off'
  consent.name = 'consent'
  author.maxLength = 32
  body.required = true
  body.maxLength = 600
  body.placeholder = lang('留一句话，别写联系方式。','Leave a note without contact details.')
  body.setAttribute('aria-label',body.placeholder)
  consent.type = 'checkbox'
  consent.required = true
  const label = element('label')
  label.append(consent,lang(' 我同意审核后公开留言和所填昵称。',' I agree to publish this note and optional nickname after review.'))
  const send = button(lang('提交审核','Submit for review'),null)
  send.className = 'action'
  send.disabled = true
  const refresh = button(lang('刷新留言','Refresh'),()=>sync())
  form.append(author,body,label,send)
  box.replaceChildren(heading,form,status,owned,refresh,feed)
  function lang(zh,en) {return locale==='zh'?zh:en}
  const failure = () => {status.textContent=lang('操作未完成，请检查留言服务。','Request failed. Check the guestbook service.')}
  async function request(data) {
    const res = await fetch('/api/notes', data ? {method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(data)} : {cache:'no-store'})
    if (!res.ok) throw Error(res.status)
    return res.json()
  }
  function remember(){
    try { localStorage.setItem(scope,JSON.stringify(receipts)) }
    catch { status.textContent += lang(' 请在关闭本页前撤回，凭证无法保存。',' Withdrawal is available only until you close the page.') }
  }
  function mine(){
    owned.replaceChildren(...receipts.map(r => button(lang('撤回 ','Withdraw ')+r.id.slice(0,6),async()=>{
      if(!confirm(lang('确认撤回这条留言？','Withdraw this note?')))return
      try{
        await request({op:'withdraw',id:r.id,receipt:r.receipt})
        receipts=receipts.filter(x=>x.id!==r.id)
        status.textContent=lang('已撤回','Withdrawn')
        remember()
        mine()
        await sync()
      }catch{failure()}
    })))
  }
  async function sync() {
    try{
      const data = await request()
      feed.replaceChildren(...data.notes.map(n=>{
        const card = element('section')
        card.append(element('small',(n.author||lang('匿名','Anonymous'))+' · '+n.id.slice(0,6)),
          element('p',n.text),button(lang('举报','Report'),async e=>{
            try{ await request({op:'report',id:n.id});e.target.disabled=true;e.target.textContent=lang('已举报','Reported') }
            catch{failure()}
          }))
        return card
      }))
      send.disabled=false
    }catch{send.disabled=true;failure()}
  }
  form.onsubmit=async e=>{
    e.preventDefault()
    if(send.disabled)return
    send.disabled=true
    try{
      const result=await request({op:'submit',author:author.value.trim(),text:body.value.trim(),consent:consent.checked})
      receipts.push({id:result.id,receipt:result.receipt})
      form.reset()
      status.textContent=lang('已提交，审核通过后可见。请在本设备撤回。','Pending review. Withdraw on this device.')+' '+result.id.slice(0,6)
      remember()
      mine()
    }catch{failure()}
    finally{send.disabled=false}
  }
  mine()
  sync()
}
