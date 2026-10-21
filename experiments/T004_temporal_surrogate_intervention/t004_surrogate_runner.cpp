// T004: generate one full-frame history and expose cloned walkers to its two orders.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/stat.h>
#include <vector>

#ifndef T004_SOURCE_COMMIT
#define T004_SOURCE_COMMIT "unversioned-build"
#endif
struct C { int m=100,tau=100,run=1,burn=512,n=1024,w=64,seed_base=7; double p=.38,gamma=1.; std::string out; };
static int ei(int i,int j,int d,int m){return i*m*2+j*2+d;}
static bool exists(const std::string&s){struct stat x{};return stat(s.c_str(),&x)==0;}
static void mk(const std::string&s){for(size_t i=1;i<=s.size();++i)if(i==s.size()||s[i]=='/')mkdir(s.substr(0,i).c_str(),0755);}
static uint64_t hseed(const C&c){uint64_t h=c.seed_base;h^=uint64_t(c.m)*0x9e3779b97f4a7c15ULL;h^=uint64_t(std::llround(c.p*1000))*0x6c62272e07bb0142ULL;h^=uint64_t(c.tau)*0xbf58476d1ce4e5b9ULL;h^=uint64_t(c.run)*0x94d049bb133111ebULL;h^=h>>30;h*=0xbf58476d1ce4e5b9ULL;h^=h>>27;h*=0x94d049bb133111ebULL;return h^(h>>31);}
static std::vector<uint8_t> edges(const C&c,std::mt19937_64&r){std::vector<uint8_t>x(c.m*c.m*2);std::uniform_real_distribution<double>u(0,1);for(auto&v:x)v=u(r)<c.p;return x;}
static void renew(std::vector<uint8_t>&x,const C&c,std::mt19937_64&r){std::poisson_distribution<int>q(double(x.size())/c.tau);std::uniform_int_distribution<int>i(0,int(x.size())-1);std::uniform_real_distribution<double>u(0,1);for(int z=q(r);z--;){int k=i(r);double a=u(r);if(x[k]&&a<c.gamma*(1-c.p))x[k]=0;else if(!x[k]&&a<c.gamma*c.p)x[k]=1;}}
static void init(std::vector<int>&a,std::vector<int>&b,const uint8_t*x,const C&c,std::mt19937_64&r){std::vector<int>v;for(int i=0;i<c.m;++i)for(int j=0;j<c.m;++j){int w=(j+c.m-1)%c.m,n=(i+c.m-1)%c.m;if(x[ei(i,j,0,c.m)]||x[ei(i,w,0,c.m)]||x[ei(i,j,1,c.m)]||x[ei(n,j,1,c.m)])v.push_back(i*c.m+j);}std::uniform_int_distribution<int>p(0,int(v.size())-1);for(int k=0;k<c.w;++k){int z=v[p(r)];a[k]=z/c.m;b[k]=z%c.m;}}
static void move(std::vector<int>&a,std::vector<int>&b,const uint8_t*x,const C&c,const std::vector<double>&u,std::vector<int8_t>&v){for(int z=0;z<c.w;++z){int i=a[z],j=b[z],w=(j+c.m-1)%c.m,n=(i+c.m-1)%c.m,e=x[ei(i,j,0,c.m)],l=x[ei(i,w,0,c.m)],s=x[ei(i,j,1,c.m)],nn=x[ei(n,j,1,c.m)],d=e+l+s+nn;int8_t dx=0,dy=0;if(d){double q=u[z]*d;if(q<e){b[z]=(j+1)%c.m;dx=1;}else if(q<e+l){b[z]=w;dx=-1;}else if(q<e+l+s){a[z]=(i+1)%c.m;dy=1;}else{a[z]=n;dy=-1;}}v[2*z]=dx;v[2*z+1]=dy;}}
static C parse(int n,char**x){C c;for(int i=1;i<n;i+=2){if(i+1>=n)throw std::runtime_error("flag missing value");std::string f=x[i],v=x[i+1];if(f=="--output")c.out=v;else if(f=="--run")c.run=std::stoi(v);else if(f=="--seed-base")c.seed_base=std::stoi(v);else throw std::runtime_error("unknown flag "+f);}if(c.out.empty())throw std::runtime_error("--output required");return c;}
int main(int n,char**x){try{C c=parse(n,x);if(exists(c.out))throw std::runtime_error("refusing to overwrite raw directory");mk(c.out);uint64_t fs=hseed(c),ps=fs^0xa55a5aa5ULL,ws=fs^0x5aa5a55aULL;std::mt19937_64 fr(fs),pr(ps),wr(ws);auto e=edges(c,fr);for(int t=0;t<c.burn;++t)renew(e,c,fr);const size_t ne=e.size();std::vector<uint8_t>frames(size_t(c.n)*ne);for(int t=0;t<c.n;++t){renew(e,c,fr);std::copy(e.begin(),e.end(),frames.begin()+size_t(t)*ne);}std::vector<int32_t>perm(c.n);std::iota(perm.begin(),perm.end(),0);bool good=false;while(!good){std::shuffle(perm.begin(),perm.end(),pr);good=true;for(int t=0;t<c.n;++t)if(perm[t]==t)good=false;}
// Recheck derangement without stateful predicate.
for(int t=0;t<c.n;++t)if(perm[t]==t)throw std::runtime_error("permutation fixed point");std::vector<int>a(c.w),b(c.w),aa,bb;init(a,b,frames.data(),c,wr);aa=a;bb=b;std::ofstream vf(c.out+"/frames.bin",std::ios::binary),pp(c.out+"/permutation.bin",std::ios::binary),vc(c.out+"/velocities_chron.bin",std::ios::binary),vs(c.out+"/velocities_surrogate.bin",std::ios::binary);vf.write((char*)frames.data(),frames.size());pp.write((char*)perm.data(),sizeof(int32_t)*perm.size());std::vector<int8_t>v(2*c.w);std::uniform_real_distribution<double>u(0,1);for(int t=0;t<c.n;++t){std::vector<double>d(c.w);for(double&q:d)q=u(wr);move(a,b,frames.data()+size_t(t)*ne,c,d,v);vc.write((char*)v.data(),v.size());move(aa,bb,frames.data()+size_t(perm[t])*ne,c,d,v);vs.write((char*)v.data(),v.size());}if(!vf||!pp||!vc||!vs)throw std::runtime_error("raw write failure");std::ofstream m(c.out+"/metadata.json");m<<"{\n  \"source_commit\": \""<<T004_SOURCE_COMMIT<<"\",\n  \"frame_seed\": "<<fs<<",\n  \"permutation_seed\": "<<ps<<",\n  \"walker_seed\": "<<ws<<",\n  \"run_id\": "<<c.run<<",\n  \"M\":100,\n  \"p\":0.38,\n  \"tau_bond\":100,\n  \"record_length\":1024,\n  \"update_order\": \"renew_then_store_frame_then_one_walker_move\",\n  \"surrogate\": \"fisher_yates_derangement_full_frames\"\n}\n";}catch(const std::exception&e){std::cerr<<"T004 runner error: "<<e.what()<<'\n';return 1;}}
