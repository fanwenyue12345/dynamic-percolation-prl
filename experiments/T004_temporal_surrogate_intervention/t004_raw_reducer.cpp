// T004 reduction of immutable paired temporal-surrogate raw records.
#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

struct Raw {
    std::array<std::vector<uint8_t>, 2> masks;
    std::array<std::vector<int8_t>, 2> velocities;
};

static std::vector<uint8_t> read_bytes(const std::string& path, size_t expected) {
    std::ifstream in(path, std::ios::binary);
    std::vector<uint8_t> data(expected);
    in.read(reinterpret_cast<char*>(data.data()), static_cast<std::streamsize>(expected));
    if (!in || static_cast<size_t>(in.gcount()) != expected) throw std::runtime_error("bad raw file: " + path);
    return data;
}

static std::array<std::array<double, 16>, 16> dot_table() {
    std::array<std::array<double, 16>, 16> out{};
    for (int left=0; left<16; ++left) for (int right=0; right<16; ++right) {
        int dl=0, dr=0, common=0;
        for (int bit=0; bit<4; ++bit) {
            dl += (left >> bit) & 1; dr += (right >> bit) & 1;
            common += ((left >> bit) & 1) * ((right >> bit) & 1);
        }
        out[left][right] = (!dl && !dr) ? 1.0 : ((!dl || !dr) ? 0.0 : double(common) / (dl * dr));
    }
    return out;
}

static size_t edge_index(int row, int column, int direction, int m) {
    return size_t(row) * m * 2 + size_t(column) * 2 + direction;
}

static uint8_t probe_mask(const uint8_t* frame, int row, int column, int m) {
    const int west=(column+m-1)%m, north=(row+m-1)%m;
    return uint8_t(frame[edge_index(row,column,0,m)] |
                   (frame[edge_index(row,column,1,m)] << 1) |
                   (frame[edge_index(row,west,0,m)] << 2) |
                   (frame[edge_index(north,column,1,m)] << 3));
}

int main(int argc, char** argv) {
    if (argc != 9) {
        std::cerr << "usage: reducer RAW_ROOT OUT_CSV N_RUNS RECORD_LENGTH M N_WALKERS PROBE_SPACING MAX_LAG\n";
        return 1;
    }
    try {
        const std::string root=argv[1], out_name=argv[2];
        const int nr=std::stoi(argv[3]), nt=std::stoi(argv[4]), m=std::stoi(argv[5]);
        const int nw=std::stoi(argv[6]), spacing=std::stoi(argv[7]), max_lag=std::stoi(argv[8]);
        if (nr < 2 || nt <= max_lag || m <= 0 || nw <= 0 || spacing <= 0 || m % spacing) throw std::runtime_error("invalid dimensions");
        const int np=(m/spacing)*(m/spacing); const size_t frame_bytes=size_t(m)*m*2;
        std::vector<Raw> data(nr);
        for (int run=0; run<nr; ++run) {
            char tag[32]; std::snprintf(tag,sizeof(tag),"/run%02d/",run+1); const std::string raw=root+tag;
            const auto frames=read_bytes(raw+"frames.bin", size_t(nt)*frame_bytes);
            const auto perm_bytes=read_bytes(raw+"permutation.bin", size_t(nt)*sizeof(int32_t));
            std::vector<int32_t> perm(nt); for (int t=0;t<nt;++t) {
                const uint8_t* p=perm_bytes.data()+size_t(t)*sizeof(int32_t);
                perm[t]=int32_t(uint32_t(p[0]) | (uint32_t(p[1])<<8) | (uint32_t(p[2])<<16) | (uint32_t(p[3])<<24));
            }
            std::vector<int> seen(nt); for (int t=0;t<nt;++t) {
                if (perm[t] < 0 || perm[t] >= nt || perm[t] == t || seen[perm[t]]++) throw std::runtime_error("invalid derangement: "+raw);
            }
            const auto chron=read_bytes(raw+"velocities_chron.bin", size_t(nt)*nw*2);
            const auto surrogate=read_bytes(raw+"velocities_surrogate.bin", size_t(nt)*nw*2);
            data[run].velocities[0].assign(chron.begin(), chron.end());
            data[run].velocities[1].assign(surrogate.begin(), surrogate.end());
            for (int arm=0;arm<2;++arm) data[run].masks[arm].resize(size_t(nt)*np);
            for (int t=0;t<nt;++t) for (int row=0,q=0;row<m;row+=spacing) for (int column=0;column<m;column+=spacing,++q) {
                data[run].masks[0][size_t(t)*np+q]=probe_mask(frames.data()+size_t(t)*frame_bytes,row,column,m);
                data[run].masks[1][size_t(t)*np+q]=probe_mask(frames.data()+size_t(perm[t])*frame_bytes,row,column,m);
            }
        }
        const auto dots=dot_table(); std::ofstream out(out_name); if (!out) throw std::runtime_error("cannot write "+out_name);
        out << "arm,kind,source_run,target_run,lag,value\n" << std::setprecision(17);
        const std::array<std::string,2> names={{"chronological","surrogate"}};
        for (int arm=0;arm<2;++arm) {
            for (int source=0;source<nr;++source) for (int target=0;target<nr;++target) for (int lag=0;lag<=max_lag;++lag) {
                double sum=0.; const int origins=nt-lag;
                for (int t=0;t<origins;++t) for (int probe=0;probe<np;++probe)
                    sum += dots[data[source].masks[arm][size_t(t)*np+probe]][data[target].masks[arm][size_t(t+lag)*np+probe]];
                out << names[arm] << ",struct," << source+1 << ',' << target+1 << ',' << lag << ',' << sum/(origins*np) << '\n';
            }
            for (int source=0;source<nr;++source) for (int lag=0;lag<=max_lag;++lag) {
                double sum=0.; const int origins=nt-lag;
                for (int t=0;t<origins;++t) for (int walker=0;walker<nw;++walker) {
                    const size_t left=(size_t(t)*nw+walker)*2, right=(size_t(t+lag)*nw+walker)*2;
                    sum += int(data[source].velocities[arm][left])*int(data[source].velocities[arm][right]) +
                           int(data[source].velocities[arm][left+1])*int(data[source].velocities[arm][right+1]);
                }
                out << names[arm] << ",velocity," << source+1 << ",0," << lag << ',' << sum/(origins*nw) << '\n';
            }
        }
    } catch (const std::exception& error) {
        std::cerr << "T004 reducer error: " << error.what() << '\n'; return 1;
    }
    return 0;
}
