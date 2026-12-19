#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <simd/simd.h>
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <vector>
#include <chrono>
#include <fstream>
using namespace simd;
using namespace std;
struct Pose{float4 eye,r,u,f;};
struct Batch{float l[3],h[3];uint32_t start,count;};
double secondsNow(){return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count();}
id<MTLDevice> device;
id<MTLCommandQueue> cq;
id<MTLLibrary> lib;
id<MTLBuffer> buf(NSString* fn){
 NSData *data=[NSData dataWithContentsOfFile:fn];if(!data)abort();
 return [device newBufferWithBytes:data.bytes length:data.length options:MTLResourceStorageModeShared];
}
void test(NSError*e){if(e){NSLog(@"%@",e);if(e.code!=MTLLibraryErrorCompileWarning)exit(1);}}
auto compute(NSString*s){
 NSError* e=nil;auto l=[device newComputePipelineStateWithFunction:[lib newFunctionWithName:s] error:&e];test(e);return l;
}
auto pipeline(NSString* vs, NSString* fs,int samples=1){
 auto d=[MTLRenderPipelineDescriptor new];d.vertexFunction=[lib newFunctionWithName:vs];d.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float; d.rasterSampleCount=samples;
 if(fs){d.fragmentFunction=[lib newFunctionWithName:fs];d.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;}
 NSError *e=nil;auto l=[device newRenderPipelineStateWithDescriptor:d error:&e];test(e);return l;
}
auto tex(int w,int h,MTLPixelFormat fmt,MTLTextureUsage usage,int samples=1){
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:NO];
 d.storageMode=MTLStorageModePrivate;d.usage=usage;
 if(samples>1){d.textureType=MTLTextureType2DMultisample;d.sampleCount=samples;}
 auto l=[device newTextureWithDescriptor:d];if(!l)abort();return l;
}
void endcmd(id<MTLCommandBuffer> cb){[cb waitUntilCompleted];if(cb.error){NSLog(@"%@",cb.error);abort();}}
Pose look(float3 l){
 float3 f=-simd_normalize(l),r=simd_normalize(simd_cross(f,make_float3(0,0,1))),u=simd_cross(r,f);return {make_float4(0,0,0,0),make_float4(r,0),make_float4(u,0),make_float4(f,0)};
}
bool visible(Batch b,Pose cam){
 float3 l=make_float3(b.l[0],b.l[1],b.l[2]),h=make_float3(b.h[0],b.h[1],b.h[2]),p=(l+h)*.5f-cam.eye.xyz,d=(h-l)*.5f;
 float3 f=cam.f.xyz,r=cam.r.xyz,u=cam.u.xyz;
 float t=18.f/cam.eye.w;
 for(float3 n:{f,f*t+r,f*t-r,f*t*.5625f+u,f*t*.5625f-u})if(simd_dot(p,n)+simd_dot(d,simd_abs(n))<-.025f)return false;
 return true;
}
float jitter(int index,int base){float w=1.f,t=0;while(index){w/=base;t+=(index%base)*w;index/=base;}return t-.5f;}
int main(int argc,char**argv){@autoreleasepool{
 if(argc!=8){fprintf(stderr,"Usage: film width first stop stride samples sky_passes shadow_size\n");return 2;}
 int W=atoi(argv[1]),H=W*9/16,A=atoi(argv[2]),B=atoi(argv[3]),step=atoi(argv[4]),samples=atoi(argv[5]),N=atoi(argv[6]),S=atoi(argv[7]); bool seq=step==1;
 if (W<64 || W>8192 || W%64 || A<0 || B<=A || B>3600 || step<1 || step>3600 || (samples!=1 && samples!=2 && samples!=4) || N<1 || N>512 || S<256 || S>16384) {
  fprintf(stderr,"Invalid render arguments. See README.md.\n");return 2;
 }
 device=MTLCreateSystemDefaultDevice();
 if(!device){fprintf(stderr,"No Metal device available.\n");return 3;}
 cq=[device newCommandQueue];NSError* e=nil;NSString *src=[NSString stringWithContentsOfFile:@"film.metal" encoding:NSUTF8StringEncoding error:&e];test(e);
 lib=[device newLibraryWithSource:src options:nil error:&e];test(e);
 auto shadow=pipeline(@"depthmap",nil);auto render=pipeline(@"geom",@"paint",samples);auto skybackground=pipeline(@"background",@"skycover",samples);auto post=compute(@"finish");auto bake=compute(@"bake");
 auto vert=buf(@"staged.bin"),indices=buf(@"indices.bin"),sizes=buf(@"bounds.bin"),palette=buf(@"colours.bin"),poses=buf(@"flight.bin");
 auto batches=(Batch*)sizes.contents;auto path=(Pose*)poses.contents;
 assert(B<=poses.length/sizeof(Pose));
 auto depth=[MTLDepthStencilDescriptor new];depth.depthCompareFunction=MTLCompareFunctionLess;depth.depthWriteEnabled=YES;
 auto testz=[device newDepthStencilStateWithDescriptor:depth];
 MTLTextureUsage rt=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
 MTLTextureUsage rw=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
 auto solar=tex(S,S,MTLPixelFormatDepth32Float,rt);
 auto amb=tex(1536,1536,MTLPixelFormatDepth32Float,rt);
 auto z=tex(W,H,MTLPixelFormatDepth32Float,MTLTextureUsageRenderTarget,samples);
 auto color=tex(W,H,MTLPixelFormatRGBA16Float,rt);
 auto multi=samples>1?tex(W,H,MTLPixelFormatRGBA16Float,MTLTextureUsageRenderTarget,samples):color;
 auto final=tex(W,H,MTLPixelFormatRGBA8Unorm,rw);
 id<MTLTexture> history[2];id<MTLBuffer> out[4];id<MTLCommandBuffer> works[4];
 for(int i=0;i<2;i++)history[i]=tex(W,H,MTLPixelFormatRGBA16Float,rw);
 for(int i=0;i<4;i++)out[i]=[device newBufferWithLength:W*H*4 options:MTLResourceStorageModeShared];
 auto vdesc=[MTLTextureDescriptor new];vdesc.textureType=MTLTextureType3D;vdesc.width=288;vdesc.height=240;vdesc.depth=144;vdesc.storageMode=MTLStorageModePrivate;vdesc.pixelFormat=MTLPixelFormatRGBA16Float;vdesc.usage=rw;auto volume=[device newTextureWithDescriptor:vdesc];
 auto nd=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:1024 height:1024 mipmapped:YES];nd.usage=MTLTextureUsageShaderRead;
 auto noise=[device newTextureWithDescriptor:nd];auto nbuf=buf(@"noise.bin");[noise replaceRegion:MTLRegionMake2D(0,0,1024,1024) mipmapLevel:0 withBytes:nbuf.contents bytesPerRow:4096];
 auto cb=[cq commandBuffer];auto cp=[cb blitCommandEncoder];[cp generateMipmapsForTexture:noise];[cp endEncoding];[cb commit];
 auto sol=look(make_float3(.665,-.93,1.04));sol.eye.y=1.f/N;
 double start=secondsNow();
 fprintf(stderr,"Precomputing sky visibility in %d directions\n",N);
 for(int a=0;a<=N;a++){@autoreleasepool{
  float az=a*2.39996323f,h=(a+.5f)/N,t=sqrtf(std::max(0.f,1-h*h));
  Pose p=a==N?sol:look(make_float3(t*cosf(az),t*sinf(az),h));p.eye.w=a;
  auto cb=[cq commandBuffer];auto rp=[MTLRenderPassDescriptor renderPassDescriptor];rp.depthAttachment.texture=a==N?solar:amb;rp.depthAttachment.storeAction=MTLStoreActionStore;rp.depthAttachment.clearDepth=1;rp.depthAttachment.loadAction=MTLLoadActionClear;
  auto en=[cb renderCommandEncoderWithDescriptor:rp];[en setRenderPipelineState:shadow];[en setDepthStencilState:testz];[en setVertexBuffer:vert offset:0 atIndex:0];[en setVertexBytes:&p length:sizeof(Pose) atIndex:1];[en drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:indices.length/4 indexType:MTLIndexTypeUInt32 indexBuffer:indices indexBufferOffset:0];[en endEncoding];
  if(a<N){
   auto k=[cb computeCommandEncoder];[k setComputePipelineState:bake];[k setTexture:volume atIndex:0];[k setTexture:amb atIndex:1];[k setBytes:&p length:sizeof(Pose) atIndex:0];[k dispatchThreads:MTLSizeMake(288,240,144) threadsPerThreadgroup:MTLSizeMake(8,4,4)];[k endEncoding];
  }
  [cb commit];if(a==N||a%8==7)endcmd(cb);
 }}
 fprintf(stderr,"Ready %.2fs\n",secondsNow()-start);start=secondsNow();Pose prev=path[A];
 int count=0;auto emit=[&](int i){endcmd(works[i]);if(fwrite(out[i].contents,1,W*H*4,stdout)!=size_t(W*H*4))exit(5);};
 for(int a=A;a<B;a+=step){@autoreleasepool{
  int slot=count%4;if(count>=4)emit(slot);
  auto cb=[cq commandBuffer];auto rp=[MTLRenderPassDescriptor renderPassDescriptor];
  rp.depthAttachment.texture=z;rp.depthAttachment.storeAction=MTLStoreActionDontCare;rp.depthAttachment.clearDepth=1;rp.depthAttachment.loadAction=MTLLoadActionClear;
  rp.colorAttachments[0].texture=multi;rp.colorAttachments[0].loadAction=MTLLoadActionClear;rp.colorAttachments[0].clearColor=MTLClearColorMake(0,0,0,0);
  if(samples>1){rp.colorAttachments[0].resolveTexture=color;rp.colorAttachments[0].storeAction=MTLStoreActionMultisampleResolve;}
  else rp.colorAttachments[0].storeAction=MTLStoreActionStore;
  Pose cam=path[a];cam.f.w=seq&&count>0?1.f:0.f;
  // Fixed sample grid for temporal reprojection.
  auto en=[cb renderCommandEncoderWithDescriptor:rp];[en setRenderPipelineState:skybackground];[en setFragmentBytes:&cam length:sizeof(Pose) atIndex:0];[en drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[en setRenderPipelineState:render];[en setDepthStencilState:testz];[en setVertexBuffer:vert offset:0 atIndex:0];[en setVertexBytes:&cam length:sizeof(Pose) atIndex:1];[en setFragmentBytes:&cam length:sizeof(Pose) atIndex:0];[en setFragmentBytes:&sol length:sizeof(Pose) atIndex:1];[en setFragmentBuffer:palette offset:0 atIndex:2];[en setFragmentTexture:solar atIndex:0];[en setFragmentTexture:volume atIndex:1];[en setFragmentTexture:noise atIndex:2];
  int from=0,num=0;
  auto draw=[&](){if(num)[en drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:num indexType:MTLIndexTypeUInt32 indexBuffer:indices indexBufferOffset:4*from];num=0;};
  for(int j=0;j<sizes.length/sizeof(Batch);j++){
   auto b=batches[j];if(!visible(b,cam)){draw();continue;}if(!num)from=(int)b.start;num+=(int)b.count;
  } draw();[en endEncoding];
  auto k=[cb computeCommandEncoder];[k setComputePipelineState:post];[k setTexture:color atIndex:0];[k setTexture:history[count%2] atIndex:1];[k setTexture:history[1-count%2] atIndex:2];[k setTexture:final atIndex:3];[k setBytes:&cam length:sizeof(Pose) atIndex:0];[k setBytes:&prev length:sizeof(Pose) atIndex:1];[k dispatchThreads:MTLSizeMake(W,H,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[k endEncoding];
  auto cp=[cb blitCommandEncoder];[cp copyFromTexture:final sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0) sourceSize:MTLSizeMake(W,H,1) toBuffer:out[slot] destinationOffset:0 destinationBytesPerRow:4*W destinationBytesPerImage:4*W*H];[cp endEncoding];
  [cb commit];works[slot]=cb;prev=cam;count++;
  if(count%120==0)fprintf(stderr,"Frame %d / %d, %.2f fps, %.1f s elapsed\n",a+1,B,count/(secondsNow()-start),secondsNow()-start);
 }}
 for(int j=std::max(0,count-4);j<count;j++)emit(j%4);
 fprintf(stderr,"%d frames, %.2f fps, %.1f seconds\n",count,count/(secondsNow()-start),secondsNow()-start);
}}
