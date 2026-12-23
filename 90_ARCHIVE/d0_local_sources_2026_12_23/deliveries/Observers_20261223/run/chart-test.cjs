const fs = require('node:fs')
const assert = require('node:assert/strict')
const vm = require('node:vm')
const filename = process.argv[2]
const src = fs.readFileSync(filename, 'utf8')
const ids = Array.from(src.matchAll(/id="([^"]+)"/g), x=>x[1])
assert.equal(new Set(ids).size, ids.length)
const elements = Object.fromEntries(ids.map(id=>[id,{setAttribute(k,v){this[k]=v}}]))
const code=src.split('<script>')[1].split('</script>')[0]
vm.runInNewContext(code, {document:{getElementById(id){assert.ok(elements[id]);return elements[id]}}})
const tap=id=>elements[id].onclick()
assert.equal(elements.m.textContent,1)
let checked=0
for(let k=0;k<=8;k++) {
 for(let mask=0;mask<2**k;mask++) {
  tap('reset')
  let u=0,v=0
  for(let j=0;j<k;j++) {
   if(mask & (1<<j)){tap('left');u++}
   else {tap('right');v++}
  }
  for (const [id,m] of [['o',v+1],['a',u+1],['diff',k+2],['either',1+Math.max(u,v)]]) {
   tap(id)
   assert.equal(elements.m.textContent,m)
   assert.equal(elements.k.textContent,k)
   assert.equal(elements.verdict['data-proof'],id==='diff'?'yes':'no')
   assert.equal(elements.i.textContent,id==='diff'?'равны':'различны')
   assert.equal(elements.i.textContent,elements.ii.textContent)
   assert.equal((elements.after.innerHTML.match(/class="new"/g)||[]).length,m)
   assert.equal((elements.before.innerHTML.match(/<i>/g)||[]).length,k+2)
   assert.equal((elements.rows.innerHTML.match(/data-active="yes"/g)||[]).length,1)
   assert.ok(elements.rows.innerHTML.includes('data-active="yes"><td>'+Math.min(m,4)+'</td>'))
   assert.equal(elements.result.textContent.includes('во всех'),m>=3)
   assert.equal(elements.left.disabled,k===8)
   assert.equal(elements.back.disabled,k===0)
   const before=["m","k","tol","after","alt","rows","result"].map(id=>[elements[id].innerHTML,elements[id].textContent])
   tap("rename")
   assert.equal(elements.o.textContent,"Знак A")
   assert.equal(elements.rHead.textContent,"Плечо O")
   assert.deepEqual(["m","k","tol","after","alt","rows","result"].map(id=>[elements[id].innerHTML,elements[id].textContent]),before)
   tap("rename")
   assert.equal(elements.o.textContent,"Знак O")
   checked++
  }
  tap('back')
  assert.equal(elements.k.textContent,Math.max(k-1,0))
 }
}
console.log('Verified '+checked+' pairs of growth history and early delivery up to k=8 including each swap of observer names')
