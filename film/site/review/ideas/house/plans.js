// Each scheme is a set of solid footprints, their bottom and top, and one path.
// Plan units are imaginary metres. No dimensions come from the town.
'use strict'
const {sin,cos,PI,hypot,atan2}=Math, tau=2*PI
const polar=(r,a,x=0,y=0)=>[x+r*cos(a),y+r*sin(a)]
const mix=(a,b,t)=>a+(b-a)*t
function route(points){
  const lengths=[0]
  for(let i=1;i<points.length;i++)
    lengths[i]=lengths[i-1]+hypot(points[i][0]-points[i-1][0],points[i][1]-points[i-1][1])
  const total=lengths.at(-1)
  const at=t=>{
    const s=total*t
    let i=1
    while(i<points.length-1 && lengths[i]<s)i++
    const k=(s-lengths[i-1])/(lengths[i]-lengths[i-1])
    return points[i].map((b,j)=>mix(points[i-1][j],b,k))
  }
  return {total,at}
}
function contains(poly,[x,y]){
  let inPoly=false,a=poly.at(-1)
  for(const b of poly){
    if((a[1]>y)!==(b[1]>y) && x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])inPoly=!inPoly
    a=b
  }
  return inPoly
}
function house(index){
  const solids=[],path=[]
  let stops,look
  function solid(poly,z,h){solids.push({poly,z,h})}
  function box(x,y,X,Y,h,z=0){if(X<x)[x,X]=[X,x];solid([[x,y],[X,y],[X,Y],[x,Y]],z,h)}
  function drum(x,y,r,h,base=0,sides=28){
    solid(Array.from({length:sides},(_,i)=>polar(r,i*tau/sides,x,y)),base,h)
  }
  function arc(x,y,r,R,a,b,z,h,n){
    n=n||Math.ceil((b-a)*14)
    for(let i=0;i<n;i++){
      const u=mix(a,b,i/n),v=mix(a,b,(i+1)/n)
      solid([polar(r,u,x,y),polar(R,u,x,y),polar(R,v,x,y),polar(r,v,x,y)],z,h)
    }
  }
  if(index===0){
    // A deep inhabited ring. A radial slot frames the first view from the sea.
    const n=20,d=tau/n
    for(let i=0;i<n;i++){
      const a=-PI/2+(i+.5)*d
      drum(...polar(7.2,a),.23,3.35,0,12)
      if(i!==0 && i!==19 && i!==9 && i!==10){
        arc(0,0,11.4,14.3,a-d*.45,a+d*.45,0,5.7,5)
        arc(0,0,11,11.5,a-d*.45,a+d*.45,2.78,3.38,5)
        arc(0,0,10.96,11.54,a-d*.48,a-d*.3,0,3.2,1)
      }
    }
    arc(0,0,6.4,13.9,0,tau,3.25,3.94,108)
    arc(0,0,6.25,6.53,0,tau,3.81,4.08,108)
    box(-3.1,-18,-2.15,-11,4.2);box(2.15,-18,3.1,-11,4.2)
    box(-2.3,-18.2,2.3,-10.8,2.99,2.42)
    box(-6.6,-16.8,-3,-13,6.7);box(3,-16,6.6,-13,4.85)
    drum(-4.6,12.95,1.85,9.2)
    path.push([0,-25],[0,-11],[0,-6],[0,-1],[.3,1.8],[1,3.3],[2.3,4.36])
    for(let i=0;i<=64;i++)path.push(polar(5.2,1.05-i*2.08/64))
    look=t=>t<=.51?0:Math.min(1,(t-.51)/.31)
    stops=[
      [0,'From the water','Through the slot the arriving boat can already see sky beyond the low roof. Open the chart here.'],
      [.21,'In the short porch','Put the marsh and the first plans in this compressed space. The circle is still hidden.'],
      [.5,'Market square','The ceiling falls away. The central court is the market. Nineteen doors on the outer wall lead to the buildings.'],
      [.71,'At the far side','Pass through the shaded opening for the films. Cross the opening to the left to reach the hospital.'],
      [.96,'Back to the water','A turn brings the way in back into sight. At dusk the tables move out from the shade.']
    ]
  }else if(index===1){
    // The eye is always one bay ahead of the feet. An overhead room compresses the bend.
    const a0=.75,d=.19
    for(let i=0;i<14;i++){
      const a=a0+i*d
      if(i!==2 && i!==11)arc(15,0,19.2,22,a,a+d-.012,0,i%4===0?6.7:5.25,4)
      arc(15,0,17,19.9,a,a+d,3.3,3.76,4)
      drum(...polar(17.52,a,15),.16,3.32,0,10)
      if(i>2 && i<11){
        arc(15,0,8,11.5,a,a+d-.01,0,i===4?7.25:4.65,4)
        arc(15,0,11.45,12.86,a,a+d,2.75,3.14,4)
      }
    }
    arc(15,0,11,19.4,1.73,2.12,2.54,5.1,12)
    arc(15,0,8.8,10.1,2.85,3.7,0,.55,16)
    drum(21.4,9.5,1.4,7.6)
    box(25.8,7.3,35,8,4.35)
    box(31,8,34,13,6)
    for(let i=0;i<=120;i++)path.push(polar(15,3.44-i*2.65/120,15))
    look=()=>0
    stops=[
      [0,'The open bend','Find Leros on the chart. The first thirteen places are along the open edge facing the island.'],
      [.23,'Outside the shops','Follow the curve past the first of nineteen rooms. A glimpse inside one shop keeps the next one just out of sight.'],
      [.44,'Beneath the bridge','War cuts the street in two. Turn into the low room for the films and the voices of people kept on the island.'],
      [.72,'The market turn','The shaded walk turns towards the light. The market square opens beside a round stair.'],
      [.97,'The long end','Give the end of the walk to the next summer. To find the hospital one has to go back.']
    ]
  }else{
    // The entrance lane opens sideways. A drum leads to the sheltered market arm.
    box(-6,-20,-2.1,-7,6);box(2.1,-19.1,6,-7,4.85)
    box(-2.3,-17,2.4,-13,3.05,2.48)
    for(const s of [-1,1]){
      box(6*s,-8,15*s,-5.65,s===1?4.4:6.35)
      box(6*s,-5.65,15*s,-3.7,3.6,3.23)
      for(let i=0;i<4;i++)drum(s*(6.25+i*2.75),-4.15,.19,3.25,0,12)
      box(9*s,4,15*s,7.4,4.9)
    }
    box(-12,4,-5.2,8,6.2)
    drum(-4.85,5.92,2.15,6.2)
    box(2.7,4.8,6.9,9,8.75)
    box(1.87,4,7.5,6,3.67,3.25)
    box(6.9,4.8,8.8,9,3.65)
    box(9.8,-5,13.65,4.85,3.25,2.69)
    box(15.8,-6,21,-4.5,5);box(16,4.8,22,5.4,3.9)
    for(let i=0;i<4;i++)drum(20.9,-4+i*2.7,.2,3.1,0,12)
    box(20.2,-5.1,23.5,5.4,3.55,3.08)
    path.push([0,-23],[0,-10],[0,-4])
    for(let i=1;i<=24;i++)path.push(polar(4,PI-PI*.5*i/24,4,-4))
    path.push([17,0])
    look=()=>0
    stops=[
      [0,'A lane from the boat','One opening on the horizon. Take in the chart on the way from the boat.'],
      [.21,'A ceiling just overhead','The first shadow holds the marsh and the building of the town. Ahead, the lane ends in sky.'],
      [.47,'The crossing','Look past the two unequal corners towards the island. Turn left for the hospital, the war and its aftermath.'],
      [.68,'The right arm','The nineteen buildings open on the long crossing. Follow the shaded edge to the cinema and the market.'],
      [.94,'After the second porch','The last opening belongs to the table under the sky. Across the lane, a way back to the boats.']
    ]
  }
  const walk=route(path)
  const camera=t=>{
    const [x,y]=walk.at(t),[u,v]=walk.at(t+2.7/walk.total)
    // Look through the far opening as the return curves around the court.
    let a=atan2(v-y,u-x)
    if(index===0) a=mix(a,atan2(-16-y,-x),look(t)*.37)
    return {x,y,a}
  }
  return {solids,path,walk,camera,stops}
}
