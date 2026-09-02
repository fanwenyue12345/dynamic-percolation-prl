// Exact frozen-network recorder for the preregistered T006 geometry input.
// It reuses the audited T005 lattice/walker implementation but suppresses every renewal.

#define main t005_embedded_main
#include "../T005_scale_audit/t005_probe_runner.cpp"
#undef main

int main(int argc, char** argv) {
    try {
        const Config c = parse(argc, argv);
        if (exists(c.output)) throw std::runtime_error("refusing to overwrite raw directory: " + c.output);
        mkdir_p(c.output);
        const uint64_t seed = build_seed(c);
        std::mt19937_64 rng(seed);
        const std::vector<uint8_t> edges = build_edges(c, rng);
        std::vector<int> pi(c.n_walkers), pj(c.n_walkers);
        init_walkers(pi, pj, edges, c, rng);
        const int probes_per_side = c.m / c.probe_spacing, n_probes = probes_per_side * probes_per_side;
        std::ofstream masks(c.output + "/probe_masks.bin", std::ios::binary);
        std::ofstream velocities(c.output + "/velocities.bin", std::ios::binary);
        std::vector<uint8_t> frame(n_probes); std::vector<int8_t> velocity(2 * c.n_walkers);
        for (int t = 1; t <= c.burn_in + c.record_length; ++t) {
            if (t > c.burn_in) {
                int index = 0;
                for (int i = 0; i < c.m; i += c.probe_spacing) for (int j = 0; j < c.m; j += c.probe_spacing)
                    frame[index++] = probe_mask(edges, i, j, c.m);
                masks.write(reinterpret_cast<const char*>(frame.data()), static_cast<std::streamsize>(frame.size()));
            }
            walkers_step(pi, pj, edges, c, rng, velocity);
            if (t > c.burn_in) velocities.write(reinterpret_cast<const char*>(velocity.data()), static_cast<std::streamsize>(velocity.size()));
        }
        if (!masks || !velocities) throw std::runtime_error("raw write failure");
        std::ofstream metadata(c.output + "/metadata.json");
        metadata << "{\n  \"source_commit\": \"" << T005_SOURCE_COMMIT << "\",\n"
                 << "  \"seed\": " << seed << ",\n  \"M\": " << c.m << ",\n  \"p\": " << c.p
                 << ",\n  \"static_mode\": true,\n  \"run_id\": " << c.run
                 << ",\n  \"burn_in_steps\": " << c.burn_in << ",\n  \"record_length\": " << c.record_length
                 << ",\n  \"n_walkers\": " << c.n_walkers << ",\n  \"n_probes\": " << n_probes
                 << ",\n  \"probe_spacing\": " << c.probe_spacing
                 << ",\n  \"update_order\": \"static_probe_then_walker\"\n}\n";
        if (!metadata) throw std::runtime_error("metadata write failure");
    } catch (const std::exception& error) {
        std::cerr << "T006 static runner error: " << error.what() << "\n";
        return 1;
    }
    return 0;
}
