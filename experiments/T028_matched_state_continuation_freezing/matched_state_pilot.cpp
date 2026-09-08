// T028 matched-state pilot. Reuses the audited D001/T026 dynamics verbatim.
#define main dynamic_pbc_hidden_main
#include "../../simulation/dynamic_pbc/main_localmc_pbc_t002.cpp"
#undef main

#include <sstream>

static const int H = 256;

struct Checkpoint {
    int m, tau, gamma, run, step, walker, mask, walkers;
    double p;
    uint64_t seed, rank;
    int8_t v0x, v0y;
    int32_t x, y;
    std::vector<uint8_t> edges;
    std::vector<int32_t> pi_all, pj_all;
    std::string rng_state;
};

template <class T> static void put(std::ofstream& f, const T& x) { f.write(reinterpret_cast<const char*>(&x), sizeof(x)); }
template <class T> static void get(std::ifstream& f, T& x) { f.read(reinterpret_cast<char*>(&x), sizeof(x)); if (!f) throw std::runtime_error("truncated checkpoint"); }
static uint64_t mix(uint64_t x) { x += 0x9e3779b97f4a7c15ULL; x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL; x=(x^(x>>27))*0x94d049bb133111ebULL; return x^(x>>31); }
static std::string rng_text(const std::mt19937_64& r) { std::ostringstream s; s << r; return s.str(); }

static void write_checkpoint(const std::string& path, const Checkpoint& q) {
    std::ofstream f(path.c_str(), std::ios::binary); if (!f) throw std::runtime_error("cannot write checkpoint");
    const char magic[]="T028CP2"; f.write(magic,8);
    put(f,q.m); put(f,q.tau); put(f,q.gamma); put(f,q.run); put(f,q.step); put(f,q.walker); put(f,q.mask); put(f,q.walkers); put(f,q.p); put(f,q.seed); put(f,q.rank); put(f,q.v0x); put(f,q.v0y); put(f,q.x); put(f,q.y);
    uint32_t ne=static_cast<uint32_t>(q.edges.size()), nw=static_cast<uint32_t>(q.pi_all.size()), nr=static_cast<uint32_t>(q.rng_state.size());
    if(q.pi_all.size()!=q.pj_all.size() || q.pi_all.size()!=static_cast<size_t>(q.walkers)) throw std::runtime_error("checkpoint walker state");
    put(f,ne); f.write(reinterpret_cast<const char*>(q.edges.data()),ne);
    put(f,nw); f.write(reinterpret_cast<const char*>(q.pi_all.data()),nw*sizeof(int32_t)); f.write(reinterpret_cast<const char*>(q.pj_all.data()),nw*sizeof(int32_t));
    put(f,nr); f.write(q.rng_state.data(),nr);
}
static Checkpoint read_checkpoint(const std::string& path) {
    std::ifstream f(path.c_str(),std::ios::binary); if(!f) throw std::runtime_error("cannot read checkpoint"); char magic[8]; f.read(magic,8); if(std::string(magic,7)!="T028CP2") throw std::runtime_error("checkpoint magic/version"); Checkpoint q;
    get(f,q.m); get(f,q.tau); get(f,q.gamma); get(f,q.run); get(f,q.step); get(f,q.walker); get(f,q.mask); get(f,q.walkers); get(f,q.p); get(f,q.seed); get(f,q.rank); get(f,q.v0x); get(f,q.v0y); get(f,q.x); get(f,q.y);
    uint32_t ne,nw,nr; get(f,ne); q.edges.resize(ne); f.read(reinterpret_cast<char*>(q.edges.data()),ne); get(f,nw); if(nw!=static_cast<uint32_t>(q.walkers)) throw std::runtime_error("checkpoint walker count"); q.pi_all.resize(nw);q.pj_all.resize(nw); f.read(reinterpret_cast<char*>(q.pi_all.data()),nw*sizeof(int32_t)); f.read(reinterpret_cast<char*>(q.pj_all.data()),nw*sizeof(int32_t)); get(f,nr); q.rng_state.resize(nr); f.read(&q.rng_state[0],nr); if(!f) throw std::runtime_error("truncated checkpoint payload"); return q;
}
static double b_metric(const std::vector<std::pair<int8_t,int8_t> >& v) { double z=0; for(int l=1;l<H;++l) z+=2.0*(H-l)*(v[0].first*v[l].first+v[0].second*v[l].second); return z; }
static void metrics(const std::vector<std::pair<int8_t,int8_t> >& v, double& b, double& s, double& instant, double& direct) { b=b_metric(v); instant=direct=0; int x=0,y=0; for(const auto& u:v){ instant+=u.first*u.first+u.second*u.second; x+=u.first;y+=u.second;} direct=x*x+y*y; s=direct-instant; }
static void write_fork(const std::string& path,const Checkpoint& q,const std::vector<std::pair<int8_t,int8_t> >& a,const std::vector<std::pair<int8_t,int8_t> >& b) {
    double ab,as,ai,ad,bb,bs,bi,bd; metrics(a,ab,as,ai,ad); metrics(b,bb,bs,bi,bd); std::ofstream f(path.c_str()); if(!f) throw std::runtime_error("cannot write fork output");
    f << "{\n  \"run\": "<<q.run<<",\n  \"mask\": "<<q.mask<<",\n  \"step\": "<<q.step<<",\n  \"walker\": "<<q.walker<<",\n  \"v0\": ["<<(int)a[0].first<<","<<(int)a[0].second<<"],\n  \"A\": {\"b\": "<<ab<<", \"S\": "<<as<<", \"instant\": "<<ai<<", \"direct_msd\": "<<ad<<"},\n  \"B\": {\"b\": "<<bb<<", \"S\": "<<bs<<", \"instant\": "<<bi<<", \"direct_msd\": "<<bd<<"}\n}\n";
}
static void lock_parent(const Combo& c,int run,int walkers,int burn,int length,const std::string& out) {
    const int total=c.m*c.m*2; const double rate=(double)total/c.flip_every; const uint64_t seed=build_run_seed(c,run-1); std::mt19937_64 rng(seed); auto edges=build_edges(c.m,c.p,rng); std::vector<int32_t> pi(walkers),pj(walkers),dx(walkers,0),dy(walkers,0); init_walkers(pi,pj,edges,c.m,walkers,rng);
    std::vector<uint64_t> ec(16,0),uc(16,0); std::vector<bool> have(16,false); std::vector<Checkpoint> best(16);
    for(int t=1;t<=burn+length;++t){ bool rec=t>burn; std::vector<uint8_t> before; if(rec){before.resize(walkers);for(int a=0;a<walkers;++a)before[a]=local_transition_mask(edges,pi[a],pj[a],c.m);} int attempts=local_mc_update(edges,total,rate,c.p,c.gamma,rng); std::vector<uint8_t> after; if(rec){after.resize(walkers);for(int a=0;a<walkers;++a)after[a]=local_transition_mask(edges,pi[a],pj[a],c.m);} std::vector<int32_t> oldx=dx,oldy=dy; walkers_step(pi,pj,dx,dy,edges,c.m,walkers,rng);
        if(!rec) continue; int origin=t-burn-1; const std::string state=rng_text(rng); for(int a=0;a<walkers;++a){int m=before[a]; bool changed=before[a]!=after[a]; if(changed)++ec[m]; else if(attempts>0)++uc[m]; if(!changed && attempts>0){uint64_t r=mix(seed ^ ((uint64_t)origin<<24) ^ ((uint64_t)a<<8) ^ (uint64_t)m); if(!have[m]||r<best[m].rank){Checkpoint q; q.m=c.m;q.tau=c.flip_every;q.gamma=c.gamma;q.run=run;q.step=t;q.walker=a;q.mask=m;q.walkers=walkers;q.p=c.p;q.seed=seed;q.rank=r;q.v0x=(int8_t)(dx[a]-oldx[a]);q.v0y=(int8_t)(dy[a]-oldy[a]);q.x=pi[a];q.y=pj[a];q.edges=edges;q.pi_all=pi;q.pj_all=pj;q.rng_state=state;best[m]=q;have[m]=true;}}}
    }
    std::ofstream f((out+"/parent.json").c_str()); if(!f) throw std::runtime_error("cannot write parent summary"); f << "{\n  \"run\": "<<run<<",\n  \"seed\": "<<seed<<",\n  \"eligible_origins\": "<<(length*walkers)<<",\n  \"counts\": {\n"; for(int m=0;m<16;++m){f<<"    \""<<m<<"\": {\"E\": "<<ec[m]<<", \"U\": "<<uc[m]<<"}"<<(m==15?"\n":" ,\n"); if(have[m])write_checkpoint(out+"/mask_"+std::to_string(m)+".bin",best[m]);} f<<"  },\n  \"selected_masks\": ["; bool first=true; for(int m=0;m<16;++m)if(have[m]){if(!first)f<<",";f<<m;first=false;} f<<"]\n}\n";
}
static void replay(const Checkpoint& q) { Combo c; c.m=q.m;c.p=q.p;c.flip_every=q.tau;c.gamma=q.gamma; std::mt19937_64 rng(q.seed); auto edges=build_edges(c.m,c.p,rng); std::vector<int32_t> pi(q.walkers),pj(q.walkers),dx(q.walkers,0),dy(q.walkers,0); init_walkers(pi,pj,edges,c.m,q.walkers,rng); const int total=c.m*c.m*2; const double rate=(double)total/c.flip_every; int8_t vx=0,vy=0; for(int t=1;t<=q.step;++t){int ox=dx[q.walker],oy=dy[q.walker]; local_mc_update(edges,total,rate,c.p,c.gamma,rng); walkers_step(pi,pj,dx,dy,edges,c.m,q.walkers,rng);if(t==q.step){vx=(int8_t)(dx[q.walker]-ox);vy=(int8_t)(dy[q.walker]-oy);}} if(edges!=q.edges||pi!=q.pi_all||pj!=q.pj_all||pi[q.walker]!=q.x||pj[q.walker]!=q.y||vx!=q.v0x||vy!=q.v0y||rng_text(rng)!=q.rng_state)throw std::runtime_error("checkpoint replay mismatch"); }
static void fork(const Checkpoint& q,const std::string& out) { std::mt19937_64 ra,rb; std::istringstream sa(q.rng_state),sb(q.rng_state); sa>>ra;sb>>rb; if(!sa||!sb)throw std::runtime_error("rng restore"); const int total=q.m*q.m*2;const double rate=(double)total/q.tau; std::vector<uint8_t> ea=q.edges,eb=q.edges;std::vector<int32_t> pia=q.pi_all,pja=q.pj_all,pib=q.pi_all,pjb=q.pj_all,da(q.walkers,0),ea_dy(q.walkers,0),db(q.walkers,0),eb_dy(q.walkers,0);std::vector<std::pair<int8_t,int8_t> > va(1,{q.v0x,q.v0y}),vb(1,{q.v0x,q.v0y});for(int l=1;l<H;++l){int ax=da[q.walker],ay=ea_dy[q.walker],bx=db[q.walker],by=eb_dy[q.walker];local_mc_update(ea,total,rate,q.p,q.gamma,ra);walkers_step(pia,pja,da,ea_dy,ea,q.m,q.walkers,ra);walkers_step(pib,pjb,db,eb_dy,eb,q.m,q.walkers,rb);va.push_back({(int8_t)(da[q.walker]-ax),(int8_t)(ea_dy[q.walker]-ay)});vb.push_back({(int8_t)(db[q.walker]-bx),(int8_t)(eb_dy[q.walker]-by)});}write_fork(out,q,va,vb); }
int main(int argc,char**argv){std::string phase,out,checkpoint;Combo c;c.m=100;c.p=.45;c.flip_every=50;c.gamma=1;int run=0,walkers=64,burn=512,length=1024;for(int i=1;i<argc;++i){std::string a=argv[i];auto n=[&](){if(i+1>=argc)throw std::runtime_error("missing value");return std::string(argv[++i]);};if(a=="--phase")phase=n();else if(a=="--out")out=n();else if(a=="--checkpoint")checkpoint=n();else if(a=="--run")run=std::atoi(n().c_str());else if(a=="--walkers")walkers=std::atoi(n().c_str());else if(a=="--burn-in")burn=std::atoi(n().c_str());else if(a=="--record-length")length=std::atoi(n().c_str());else if(a=="--seed-base")g_seed_base=std::atoi(n().c_str());else if(a=="--m")c.m=std::atoi(n().c_str());else if(a=="--p")c.p=std::atof(n().c_str());else if(a=="--tau")c.flip_every=std::atoi(n().c_str());else if(a=="--gamma")c.gamma=std::atoi(n().c_str());else throw std::runtime_error("unknown argument "+a);}try{if(phase=="lock"){if(!run||out.empty())throw std::runtime_error("lock needs --run --out");lock_parent(c,run,walkers,burn,length,out);}else if(phase=="replay"){Checkpoint q=read_checkpoint(checkpoint);replay(q);}else if(phase=="fork"){if(out.empty())throw std::runtime_error("fork needs --out");Checkpoint q=read_checkpoint(checkpoint);fork(q,out);}else throw std::runtime_error("phase lock/replay/fork required");}catch(const std::exception&e){std::cerr<<"T028 pilot error: "<<e.what()<<"\n";return 1;}return 0;}
