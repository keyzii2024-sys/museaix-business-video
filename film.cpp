#include <tuple>
// Originals are never modified. Work in the episode directory.
#include "paper.h"
struct Shot{D a,b,delay;int n,total;string mode,title,focus,note,asset;};
vector<Shot> shots;
vector<tuple<D,D,string>> subs;
vector<string> fields(string s){
 stringstream in(s);string z;vector<string> parts;
 while(getline(in,z,'\t'))parts.push_back(z);return parts;
}
void fitImage(string name,D x,D y,D w,D h,D angle=0){
 I img=get(name);D ratio=D(cairo_image_surface_get_width(img))/cairo_image_surface_get_height(img);
 pic(name,x,y,min(w,h*ratio),0,angle);
}
void cover(){
 ifstream in("qa/cover.tsv");string s;getline(in,s);auto v=fields(s);
 bg();rip(216,105,925,554,-4,iv,175,.85);
 line(47,160,144,160);line(396,160,496,160);txt(v.at(0),269,159,34,red,0,235);
 txt(v.at(1),267,245,77,dark,0,482,-3);
 save(267,354,-4);rip(0,0,726,120,0,red,55,.62);marker(143,-3,78,48,0,1,ye);
 txt(v.at(2),4,-3,71,white,0,480);end();
 rip(271,927,990,358,-6,iv,44,1);
 for(int j=0;j<2;j++){
  string n=v.at(3+j);I img=get(n);D ar=D(cairo_image_surface_get_width(img))/cairo_image_surface_get_height(img);
  pasted(n,j?237:326,j?680:540,min(j?446.:340.,ar*(j?260:261)),j?-6:7);
 }
}
void shot(Shot s){
 D z=(T-s.a)/(s.b-s.a),p=ss(s.a+s.delay,.42);
 bg();save(266,422,-2+2*z,.973+.047*z);
 if(s.mode=="end"){
  rip(0,0,602,430,0,0xfaf8f4,127,.76);line(-220,-170,220,-170);line(-220,170,220,170);
  if(!s.asset.empty())fitImage(s.asset,-128,-2,169,257,-5+z*3);
  D x=s.asset.empty()?0:92;
  txt(s.title,x,-74,42,0x133c34);txt(s.focus,x,-24,40,0x133c34);
  line(x-98,6,x+98,6);
  txt(s.note,x,65,15,0x524a44,1,227);end();return;
 }
 rip(0,0,476,506,0,iv,267+int(s.a*30),.69);
 txt(s.title,0,-190,40,red,0,419);line(-202,-145,202,-145);line(-202,-140,202,-140);
 if(s.mode=="proof"){
  fitImage(s.asset,0,-29,427,192);
  if(p>0){save();cairo_set_operator(c,CAIRO_OPERATOR_MULTIPLY);rect(-194,83,388*p,43,ye,.84);end();}
 }else if(s.mode=="object"){
  fitImage(s.asset,0,-32+(1-kick(s.a,.35))*78,373,206,-5+6*z);
 }else if(s.mode=="grid"){
  int cols=s.total<=20?min(9,s.total):10,rows=(s.total+cols-1)/cols;
  D step=min(392./cols,188./rows);
  for(int i=0;i<s.total;i++)rect((i%cols-cols*.5)*step,-37+(i/cols-rows*.5)*step,step*.85,step*.85,
    i<int(s.n*ss(s.a+s.delay,.50)+.001)?red:0xc7bfb1);
 }else if(s.mode=="contrast"){
  draw(-150,-30,301,-3,red,p);if(p>0){line(127,-69,149,-45,red,5);line(127,-18,149,-45,red,5);}
 }
 if(p>0){
  if(s.mode=="proof")txt(s.focus,0,104,41,dark,0,390);
  else papertext(s.focus,0,102+18*(1-p),440,88,-3);
 }
 txt(s.note,0,201,18,0x463f39,1,426);end();
}
int main(int ac,char**av){
 W=1080;H=1920;init();I out=cairo_image_surface_create(CAIRO_FORMAT_ARGB32,W,H);
 if(ac==2){start(out);cover();finish(out,1);return cairo_surface_write_to_png(out,av[1]);}
 string s;ifstream in("qa/shots.tsv");while(getline(in,s)){auto v=fields(s);
 shots.push_back({stod(v.at(0)),stod(v.at(1)),stod(v.at(2)),stoi(v.at(3)),stoi(v.at(4)),v.at(5),v.at(6),v.at(7),v.at(8),v.at(9)});}
 ifstream sub("qa/subs.tsv");while(getline(sub,s)){auto v=fields(s);subs.emplace_back(stod(v[0]),stod(v[1]),v[2]);}
 for(int frame=atoi(av[1]);frame<atoi(av[2]);frame++){
  T=frame/30.;start(out);bool found=false;
  for(auto &s:shots)if(T>=s.a&&T<s.b){shot(s);found=true;break;}
  if(!found)return 7;
  for(auto &[a,b,txt]:subs)if(T>=a&&T<b)cap(txt);
  if(cairo_status(c)!=CAIRO_STATUS_SUCCESS)return 3;
  finish(out,T);
  if(ac>3)return cairo_surface_write_to_png(out,av[3]);
  if(fwrite(cairo_image_surface_get_data(out),1,W*H*4,stdout)!=size_t(W*H*4))return 4;
 }
}
