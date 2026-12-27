// Two-dimensional hidden line mask for the architect's sheets.
// Each face has already been projected. Weight is reciprocal depth.
// Test the cutting plane at each covered sample to keep intersecting faces.
#include <cmath>
#include <algorithm>
#include <cstdint>

extern "C" void visible(int n,const float *points,const int *tri,const int *inks,
                        int width,int height,float *at,uint8_t *area) {
    for(int i=0;i<n;++i){
        const float *a=points+4*tri[3*i],*b=points+4*tri[3*i+1],*c=points+4*tri[3*i+2];
        if(a[3]<0 && b[3]<0 && c[3]<0)continue;
        int x0=std::max(0,(int)std::ceil(std::min({a[0],b[0],c[0]})));
        int y0=std::max(0,(int)std::ceil(std::min({a[1],b[1],c[1]})));
        int x1=std::min(width-1,(int)std::floor(std::max({a[0],b[0],c[0]})));
        int y1=std::min(height-1,(int)std::floor(std::max({a[1],b[1],c[1]})));
        if(x1<x0 || y1<y0)continue;
        double ux=b[0]-a[0],uy=b[1]-a[1],vx=c[0]-a[0],vy=c[1]-a[1],d=ux*vy-uy*vx;
        if(std::abs(d)<1.e-7) continue;
        for(int y=y0;y<=y1;++y){
            double yy=y-a[1];
            for(int x=x0;x<=x1;++x){
                double xx=x-a[0],u=(xx*vy-yy*vx)/d,v=(yy*ux-xx*uy)/d;
                if(u< -1.e-5 || v< -1.e-5 || u+v>1.00001)continue;
                if(a[3]+u*(b[3]-a[3])+v*(c[3]-a[3])<0)continue;
                auto p=y*width+x;
                float w=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]);
                if(w<at[p])continue;
                at[p]=w;
                area[p]=inks[i];
            }
        }
    }
}
