// Draw two original paper cut-outs for the offline exercise.
#include "paper.h"
void disk(double x,double y,double r,int color){
 ink(color);cairo_arc(c,x,y,r,0,6.28318531);cairo_fill(c);
}
int main(){
 init();
 for(int card=0;card<2;++card){
  I canvas=cairo_image_surface_create(CAIRO_FORMAT_ARGB32,840,560);
  c=cairo_create(canvas);cairo_scale(c,2,2);
  if(card){
   save(210,140,-4);rip(0,0,346,212,0,0x123c35,61,.24);
   rect(-173,-82,346,33,0x152321);
   for(int i=0;i<4;i++)line(-152,46+5*i,150,46+5*i,0xdcb777,1);
   disk(-120,-4,25,0xdec497);disk(-120,-4,13,0x123c35);
   rect(-98,-9,48,10,0xdec497);rect(-66,-5,7,17,0xdec497);rect(-54,-5,6,12,0xdec497);
   txt("ROOM  208",62,-3,26,white,1,174);end();
  }else{
   disk(161,140,133,0x82432c);disk(159,135,131,white);disk(159,135,116,0x254840);
   disk(159,135,111,0xf3e6cc);disk(159,135,95,0xe6d4af);
   save(155,138,13);rip(0,0,154,141,0,0xa8572b,3,.34);rip(0,0,137,126,0,0xeda64a,15,.28);
   for(int i=-2;i<=2;i++)line(-51,i*20,52,i*20,0xaf5724,5,.5);
   shape(103,96,22,1.0);ink(white);cairo_fill(c);disk(2,-5,32,0xf29c1e);disk(-6,-14,12,0xffcc3c);end();
   disk(386,98,29,white);disk(386,98,17,dark);
   disk(323,104,78,0x63301f);disk(320,98,76,white);disk(320,98,64,0xab6037);
   disk(320,98,59,0x482617);disk(322,100,54,0x311812);
   ink(0xb87a50);cairo_arc(c,320,98,50,3.5,5.1);cairo_set_line_width(c,3);cairo_stroke(c);
  }
  cairo_destroy(c);
  if(cairo_surface_write_to_png(canvas,card?"art/key.png":"art/meal.png"))return 1;
  cairo_surface_destroy(canvas);
 }
}
