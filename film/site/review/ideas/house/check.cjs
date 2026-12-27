// Run with node check.cjs. Pure geometry checks. No browser or renderer required.
const assert=require('node:assert/strict')
const path=require('node:path')
const source=require('node:fs').readFileSync(path.join(__dirname,'plans.js'),'utf8')
const {route,contains,house}=require('node:vm').runInNewContext(source+'\n;({route,contains,house})')
const r=route([[0,0],[3,4],[8,4]])
assert.equal(r.total,10)
assert.equal(r.at(.75)[0],5.5)
const box=[[0,0],[3,0],[3,4],[0,4]]
assert(contains(box,[1,2]))
assert(!contains(box,[5,2]))
for(let i=0;i<3;i++){
  const proposal=house(i)
  let top=Infinity,under=0
  for(let j=0;j<=400;j++){
    const {x,y,a}=proposal.camera(j/400)
    assert([x,y,a].every(Number.isFinite))
    let cover=false
    for(const s of proposal.solids){
      if(contains(s.poly,[x,y])){
        top=Math.min(top,s.z)
        cover=true
      }
      if(s.z<1.9){
        for(const [dx,dy] of [[0,0],[.42,0],[-.42,0],[0,.42],[0,-.42]])
          assert(!contains(s.poly,[x+dx,y+dy]),'Blocked path '+i+' at '+j)
      }
    }
    if(cover)under++
  }
  assert(under>0&&under<401)
  console.log(i+1,proposal.walk.total.toFixed(2),'m, lowest soffit',top,'m, points under cover',under)
}
