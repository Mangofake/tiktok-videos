// Build: see render3d.sh. Includes the episode's tl.hpp and scenes.hpp from EP/c3d (via -I).
#include "loom.hpp"
#include "tl.hpp"
#include "world.hpp"
#include "scenes.hpp"
#include "light.hpp"
void Stage::run(int fi){
 frame=fi;verts.clear();faces.clear();
 qScene(*this);
 raster<true>();raster<false>();resolve();
 print();
}
// usage: render q W H first count  -> raw rgb24 frames on stdout
int main(int argc,char** argv){
 if(argc!=6)return 2;
 Stage d('q',atoi(argv[2]),atoi(argv[3]));
 for(int i=0;i<atoi(argv[5]);i++) d.run(atoi(argv[4])+i);
 return 0;
}
