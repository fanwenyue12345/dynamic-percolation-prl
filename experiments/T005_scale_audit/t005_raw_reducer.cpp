// C++ reduction of immutable T005 raw records using preregistered origins.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

struct Raw { std::vector<uint8_t> mask; std::vector<int8_t> velocity; };
static std::array<std::array<double, 16>, 16> dot_table() {
    std::array<std::array<double, 16>, 16> out{};
    for (int a=0;a<16;++a) for (int b=0;b<16;++b) {
        int da=0, db=0; for(int d=0;d<4;++d){ da += (a>>d)&1; db += (b>>d)&1; }
        if (!da && !db) out[a][b]=1.; else if (!da || !db) out[a][b]=0.;
        else { int common=0; for(int d=0;d<4;++d) common += ((a>>d)&1) * ((b>>d)&1); out[a][b]=double(common)/(da*db); }
    } return out;
}
static std::vector<uint8_t> read_bytes(const std::string& path, size_t expected) {
    std::ifstream in(path, std::ios::binary); std::vector<uint8_t> data(expected);
    in.read(reinterpret_cast<char*>(data.data()), static_cast<std::streamsize>(expected));
    if (!in || static_cast<size_t>(in.gcount()) != expected) throw std::runtime_error("bad raw file: " + path);
    return data;
}
int main(int argc, char** argv) {
    if (argc != 9) { std::cerr << "usage: reducer RAW_CONDITION OUT_CSV N_RUNS RECORD_LENGTH N_PROBES N_WALKERS MAX_LAG ORIGINS_PER_LAG\n"; return 1; }
    try {
        const std::string root=argv[1], out_name=argv[2]; const int nr=std::stoi(argv[3]), nt=std::stoi(argv[4]), np=std::stoi(argv[5]), nw=std::stoi(argv[6]), ml=std::stoi(argv[7]), origins_per_lag=std::stoi(argv[8]);
        std::vector<Raw> data(nr);
        for(int run=0;run<nr;++run) {
            char tag[32]; std::snprintf(tag,sizeof(tag),"/run%02d/",run+1);
            data[run].mask=read_bytes(root+tag+"probe_masks.bin", size_t(nt)*np);
            auto bytes=read_bytes(root+tag+"velocities.bin", size_t(nt)*nw*2); data[run].velocity.assign(bytes.begin(),bytes.end());
        }
        auto dots=dot_table(); std::ofstream out(out_name); if(!out) throw std::runtime_error("cannot write "+out_name);
        out << "kind,source_run,target_run,lag,value\n" << std::setprecision(17);
        for(int a=0;a<nr;++a) for(int b=0;b<nr;++b) for(int lag=0;lag<=ml;++lag) {
            double sum=0.; const int available=nt-lag, origins=std::min(available,origins_per_lag);
            for(int origin=0;origin<origins;++origin) { const int t=origins==1 ? 0 : origin*(available-1)/(origins-1); for(int q=0;q<np;++q) sum += dots[data[a].mask[(size_t)t*np+q]][data[b].mask[(size_t)(t+lag)*np+q]]; }
            out << "struct," << a+1 << ',' << b+1 << ',' << lag << ',' << sum/(origins*np) << '\n';
        }
        for(int a=0;a<nr;++a) for(int lag=0;lag<=ml;++lag) {
            double sum=0.; const int available=nt-lag, origins=std::min(available,origins_per_lag);
            for(int origin=0;origin<origins;++origin) { const int t=origins==1 ? 0 : origin*(available-1)/(origins-1); for(int walker=0;walker<nw;++walker) {
                const size_t left=((size_t)t*nw+walker)*2, right=((size_t)(t+lag)*nw+walker)*2;
                sum += int(data[a].velocity[left])*int(data[a].velocity[right]) + int(data[a].velocity[left+1])*int(data[a].velocity[right+1]);
            }}
            out << "velocity," << a+1 << ",0," << lag << ',' << sum/(origins*nw) << '\n';
        }
    } catch(const std::exception& error) { std::cerr << "T005 reducer error: " << error.what() << '\n'; return 1; }
    return 0;
}
