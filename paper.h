#pragma once
#include <cairo.h>
#include <cmath>
#include <cstdio>
#include <string>
#include <vector>
#include <map>
#include <algorithm>
using namespace std;
using D=double;using I=cairo_surface_t*;
cairo_t* c;
int W,H;
D T;
map<string,I> imgs;
D sat(D a){return clamp(a,0.,1.);}
D ss(D t,D d){D x=sat((T-t)/d);return x*x*(3-2*x);}
D e(D t,D d){return 1-pow(1-sat((T-t)/d),3);}
D kick(D t,D d){D x=sat((T-t)/d);return e(t,d)+sin(x*3.14159)*x*.155;}
D randn(int i){unsigned x=i;x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x/2147483648.-1;}
D noise(D x,int seed){int i=floor(x);D u=x-i;return randn(seed+i)*(1-u)+randn(seed+i+1)*u;}
D val(D x,D y){int j=floor(y);D f=y-j;return noise(x,j*739)*(1-f)+noise(x,(j+1)*739)*f;}
void save(D x=0,D y=0,D a=0,D s=1,D v=0){cairo_save(c);cairo_translate(c,x,y);cairo_rotate(c,a*.017453293);cairo_scale(c,max(.0001,s),v?v:max(.0001,s));}
void end(){cairo_restore(c);}
void ink(int rgb,D alpha=1){cairo_set_source_rgba(c,(rgb>>16)/255.,((rgb>>8)&255)/255.,(rgb&255)/255.,sat(alpha));}
void rect(D x,D y,D w,D h,int col,D a=1){ink(col,a);cairo_rectangle(c,x,y,w,h);cairo_fill(c);}
void line(D x,D y,D X,D Y,int col=0x292325,D w=1,D op=1){ink(col,op);cairo_move_to(c,x,y);cairo_line_to(c,X,Y);cairo_set_line_width(c,w);cairo_stroke(c);}
void cut(D x,D y,D w,D h){cairo_rectangle(c,x,y,w,h);cairo_clip(c);}
I get(string n){if(!imgs.count(n)){I s=cairo_image_surface_create_from_png(("art/"+n+".png").c_str());if(cairo_surface_status(s)) {fprintf(stderr,"%s not found\n",n.c_str());exit(2);} imgs[n]=s;}return imgs[n];}

void pic(string n,D x,D y,D w,D h=0,D a=0,D op=1,int tint=-1){
 if(w<.02||op<.001)return;I s=get(n);D sw=cairo_image_surface_get_width(s),sh=cairo_image_surface_get_height(s);if(!h)h=w*sh/sw;
 save(x,y,a,w/sw,h/sh);
 if(tint!=-1){ink(tint,op);cairo_mask_surface(c,s,-sw/2,-sh/2);}
 else {cairo_set_source_surface(c,s,-sw/2,-sh/2);cairo_pattern_set_filter(cairo_get_source(c),CAIRO_FILTER_BILINEAR);if(op>=1)cairo_paint(c);else cairo_paint_with_alpha(c,op);}
 end();
}
void pasted(string n,D x,D y,D w,D a=0,D border=1.5){
 pic(n,x+6,y+10,w,0,a,.52,0x140e0d);
 if(border)pic(n,x-border,y-border,w+border*2,0,a,.85,0xf2ead7);
 pic(n,x,y,w,0,a);
}
const int iv=0xe8e2d8,dark=0x1d1d20,red=0x792725,charcoal=0x15161a;
D tear(D x,int k,D r){
 return r*(noise(x*.009,k)*14+noise(x*.033,k+87)*6+noise(x*.094,k+181)*3.4+noise(x*.27,k+230)*2.2+noise(x*.81,k+277)*1.6+noise(x*2,k+380));
}
void shape(D w,D h,int k,D r){
 cairo_new_path(c);
 for(int i=0;i<4;i++){
 D l=i%2?h:w;for(D j=0;j<l;j+=1.35){
 D n=tear(j,k+i*91,r*(i%2?.41:1));
 D x=i==0?j:i==1?w+n:i==2?w-j:n;
 D y=i==0?n:i==1?j:i==2?h+n:h-j;
 cairo_line_to(c,x-w/2,y-h/2);
 }}cairo_close_path(c);
}
void rip(D x,D y,D w,D h,D angle,int col,int k,D amt=1){
 save(x,y,angle);
 save(3,9);shape(w+8,h+8,k,amt);ink(0x080605,.35);cairo_fill(c);end();
 save(-.6,1);shape(w+4,h+7,k,amt*1.13);ink(0xe7ded0,.76);cairo_fill(c);end();
 shape(w,h,k,amt);ink(col);cairo_fill(c);end();
}
void marker(D x,D y,D rx,D ry,D angle,D p,int col=0x9d2422){
 if(!p)return;save(x,y,angle);
 for(int j=0;j<18;j++){
 D d=randn(j*9)*5;D X=0,Y=0;
 for(int i=0;i<=145*p;i++){
 D a=-1.66-i*.052;
 D u=(rx+d+i*.035)*cos(a)+sin(a*3)*3+noise(i*.34,41+j)*1.8;
 D v=(ry+d*.75-i*.035)*sin(a)+noise(i*.41,52+j)*1.5;
 if(i)line(X,Y,u,v,col,1.6+randn(i+j),.09+.23*sin(i*.022));
 X=u;Y=v;
 }}end();
}
void draw(D x,D y,D len,D a,int col,D p){
 if(p<.001)return;save(x,y,a);
 for(int j=0;j<15;j++){D offset=randn(92*j)*3.8;
 for(int i=0;i<int(len*p);i+=5){
 D Y=offset+randn(i+j)+3*sin(i*.017);
 line(i,Y,i+5,Y+randn(i+j*4),col,1.6,.11+.13*randn(j*7+i));
 }}end();
}
void fiber(D x,D y,D a,D size,int seed=8){
 save(x,y,a,size);
 shape(1150,490,seed,1.5);ink(0xc8bdb0);cairo_fill_preserve(c);cairo_set_line_width(c,8);cairo_stroke_preserve(c);cairo_clip(c);
 rect(-600,-280,1200,540,0x343337);
 for(int i=-28;i<29;i++){int co=42+randn(i)*5;
 for(int j=0;j<12;j++){int l=co+17*cos(j*.54)+4*randn(i*83+j);line(i*22+2*j,-280,i*22+2*j,280,l*65793+0x020204,2.2);}
 }
 end();
}
const int N=1024;
float tex[N*N];
void texture(){
 for(int j=0;j<N;j++)for(int i=0;i<N;i++){
 D x=i*.74,y=j*.74;
 D paper=val(x/4,y/4)*3+val(x/12,y/12)*3+val(x/28,y/28)*4+val(x/63,y/63)*6+val(x/124,y/124)*4;
 D fold=0;for(int t=0;t<4;t++){
 D s=104/pow(2,t*.72);
 D u=val(x/s+55*t+val(x/16,y/16)*.029,y/s+6*t);
 fold+=u/(.005+u*u)*1.42;
 }
 tex[j*N+i]=paper+fold*.72+randn(j*N+i)*10+val(x/1.7,y/1.7)*5;
 }}

#include <cairo-ft.h>
#include <ft2build.h>
#include FT_FREETYPE_H
#include FT_MULTIPLE_MASTERS_H
#include <fstream>
#include <sstream>
const int white=0xfff9ea,ye=0xffda4d,green=0x33645b,verm=0x942e22;
FT_Library lib;FT_Face face[3];cairo_font_face_t *ft[3];
void init(){
 FT_Init_FreeType(&lib);for(int i=0;i<2;i++){
 if(FT_New_Face(lib,i?"art/sans.otf":"art/song.ttf",0,&face[i]))exit(12);
 if(!i){FT_Fixed weight=810*65536;FT_Set_Var_Design_Coordinates(face[i],1,&weight);}
 ft[i]=cairo_ft_font_face_create_for_ft_face(face[i],FT_LOAD_NO_HINTING|FT_LOAD_NO_BITMAP);}
 texture();
}
void txt(string s,D x,D y,D sz,int color=dark,int font=0,D maxw=500,D angle=0,D edge=0){
 if(!s.size()||sz<.1)return;
 save(x,y,angle);cairo_set_font_face(c,ft[font]);cairo_set_font_size(c,sz);cairo_text_extents_t z;cairo_text_extents(c,s.c_str(),&z);
 D sc=min(1.,maxw/max(z.width,1.));cairo_scale(c,sc,sc);
 cairo_move_to(c,-z.width*.5-z.x_bearing,-z.height*.5-z.y_bearing);
 if(edge){cairo_text_path(c,s.c_str());cairo_set_line_join(c,CAIRO_LINE_JOIN_ROUND);cairo_set_line_width(c,edge);ink(0x101012,.98);cairo_stroke_preserve(c);ink(color);cairo_fill_preserve(c);cairo_set_line_width(c,.62);cairo_stroke(c);}
 else {ink(color);cairo_show_text(c,s.c_str());}end();
}
void cap(string s){txt(s,259,730,30,0xffffff,1,394,0,4.1);}
void bg(int shade=0){
 rect(-800,-1000,2100,3100,shade?iv:dark);
 if(!shade){for(int i=0;i<7;i++)for(int j=0;j<2;j++)draw(-255,240+i*99+j*3,1390,-29,0x527d74,.91);
 rip(145,957,1428,230,-13,0x484646,52,1.3);rip(174,1022,1445,245,-12,0x262527,37,1.2);}
 else {line(-35,92,594,92,dark,1.3);line(-35,97,594,97,dark,.6);rip(120,961,1525,310,-9,0x232326,415,1.25);}
}
void papertext(string s,D x,D y,D w,D h,D angle,int col=red,int fg=white,int f=0,D scale=.68){
 save(x,y,angle);rip(0,0,w,h,0,col,int(w+h)+12,.42);txt(s,0,0,h*scale,fg,f,w*.89);end();
}
void finish(I out,D t=0){
 cairo_destroy(c);cairo_surface_flush(out);auto data=(uint8_t*)cairo_image_surface_get_data(out);
 for(int y=0;y<H;y++){auto r=data+y*W*4;D dy=2.*y/H-1;auto g=&tex[((y+int(t*6))%N)*N];
 for(int x=0;x<W;x++){D dx=2.*x/W-1,b=(dx*dx+dy*dy)*.5;D gr=g[(x+int(t*4))%N]*.64+randn(y*W+x+int(t*30)*776)*1.85;for(int k=0;k<3;k++){int v=r[4*x+k];r[4*x+k]=clamp(int(v*(1.-b*b*.193)+gr),0,255);}}}cairo_surface_mark_dirty(out);
}
void start(I out){c=cairo_create(out);cairo_scale(c,W/540.,W/540.);rect(0,0,540,960,dark);}
