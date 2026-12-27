// A software depth buffer for the grey walk. All shadows come from the same parallel sun.
// The sky and shaded faces are constant grey values. There is no artificial lighting.
function model(plan,canvas){
  const c=canvas.getContext('2d',{alpha:false})
  const faces=[],sx=-.76,sy=-.49,light=hypot(sx,sy,1),side=2304
  const shadows=new Float32Array(side*side),sm=side/72
  const eye=1.62
  function face(p,normal){
    const [x,y,z]=normal
    const cosine=Math.max(0,(sx*x+sy*y+z)/light)
    faces.push({p,base:116+z*32,lit:cosine*126})
  }
  for(const {poly,z,h} of plan.solids){
    face(poly.map(([x,y])=>[x,y,h]),[0,0,1])
    if(z>0)face(poly.map(([x,y])=>[x,y,z]),[0,0,-1])
    let a=poly.at(-1)
    for(const b of poly){
      const dx=b[0]-a[0],dy=b[1]-a[1],d=hypot(dx,dy)
      face([[...a,z],[...b,z],[...b,h],[...a,h]],[dy/d,-dx/d,0])
      a=b
    }
  }
  // Clip the near plane first. Interpolate reciprocal depth in screen space.
  function raster(poly,depth,w,h,base,lit,shade,sun){
    const [x0,y0,z0]=poly[0]
    for(let i=1;i+1<poly.length;i++){
      const [x1,y1,z1]=poly[i],[x2,y2,z2]=poly[i+1]
      const xmin=Math.max(0,Math.ceil(Math.min(x0,x1,x2))),xmax=Math.min(w-1,Math.max(x0,x1,x2))
      const ymin=Math.max(0,Math.ceil(Math.min(y0,y1,y2))),ymax=Math.min(h-1,Math.max(y0,y1,y2))
      if(xmax<xmin || ymax<ymin)continue
      const u=x1-x0,v=y1-y0,r=x2-x0,s=y2-y0,det=u*s-v*r
      if(Math.abs(det)<.000001)continue
      const stepA=s/det,stepB=-v/det
      for(let y=ymin;y<=ymax;y++){
        let a=((xmin-x0)*s-(y-y0)*r)/det,b=((y-y0)*u-(xmin-x0)*v)/det,k=y*w+xmin
        for(let x=xmin;x<=xmax;x++,a+=stepA,b+=stepB,k++){
          if(a<-.000001 || b<-.000001 || a+b>1.000001)continue
          const q=z0+a*(z1-z0)+b*(z2-z0)
          if(q<=depth[k])continue
          depth[k]=q
          if(shade){shade[k]=base;sun[k]=lit}
        }
      }
    }
  }
  for(const {p} of faces)
    raster(p.map(([x,y,z])=>[(x-sx*z+26)*sm,(y-sy*z+32)*sm,z]),shadows,side,side)
  let w,h,depth,shade,sun,pic
  function draw(t,playing){
    const width=Math.min(playing?800:1600,Math.round(canvas.clientWidth*(playing?1:1.6)))
    const height=Math.round(width*canvas.clientHeight/canvas.clientWidth)
    if(!width||!height)return
    if(width!==w||height!==h){
      canvas.width=w=width;canvas.height=h=height
      depth=new Float32Array(w*h);shade=new Uint8Array(w*h);sun=new Uint8Array(w*h)
      pic=c.createImageData(w,h)
    }
    const cam=plan.camera(t),ca=cos(cam.a),sa=sin(cam.a),cx=w*.5,cy=h*.55
    const lens=Math.max(w*.695,h*.66),near=.12
    for(let row=0;row<h;row++){
      const k=w*row
      depth.fill(row>cy?(row-cy)/(eye*lens):0,k,k+w)
      shade.fill(124,k,k+w);sun.fill(79,k,k+w)
    }
    for(const {p,base,lit} of faces){
      const points=[]
      let a=p.at(-1),x=a[0]-cam.x,y=a[1]-cam.y
      let A=sa*x-ca*y,B=a[2]-eye,C=ca*x+sa*y
      for(const [u,v,z] of p){
        const dx=u-cam.x,dy=v-cam.y
        const U=sa*dx-ca*dy,V=z-eye,W=ca*dx+sa*dy
        if((C>near)!==(W>near)){
          const f=(near-C)/(W-C)
          points.push([cx+lens*mix(A,U,f)/near,cy-lens*mix(B,V,f)/near,1/near])
        }
        if(W>near)points.push([cx+lens*U/W,cy-lens*V/W,1/W])
        A=U;B=V;C=W
      }
      if(points.length>=3)raster(points,depth,w,h,base,lit,shade,sun)
    }
    const rgba=pic.data
    let k=0
    for(let j=0;j<h;j++){
      const tilt=(cy-j)/lens,sky=194+44*j/cy
      for(let i=0;i<w;i++,k++){
        let grey=sky
        if(depth[k]>0){
          const d=1/depth[k],r=d*(i-cx)/lens,z=eye+d*tilt
          const x=cam.x+d*ca+r*sa,y=cam.y+d*sa-r*ca
          const col=Math.round((x-sx*z+26)*sm),row=Math.round((y-sy*z+32)*sm)
          const a=col+side*row
          let visible=1
          if(row>0&&row<side-1&&col>0&&col<side-1){
            const limit=z+.082+2.4/(sun[k]+1)
            visible=((shadows[a]<limit)*4+(shadows[a-1]<limit)+(shadows[a+1]<limit)+(shadows[a+side]<limit)+(shadows[a-side]<limit))/8
          }
          const ambient=shade[k]-Math.max(0,1-z*1.8)*12
          grey=mix(ambient+sun[k]*visible,236,Math.min(1,d*.005))
        }
        const n=k*4
        rgba[n]=grey;rgba[n+1]=grey;rgba[n+2]=grey;rgba[n+3]=255
      }
    }
    c.putImageData(pic,0,0)
  }
  return draw
}
