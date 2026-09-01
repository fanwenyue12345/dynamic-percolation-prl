// Compute per-run stationary direct-MSD and discrete Green--Kubo evidence.
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <regex>
#include <stdexcept>
#include <string>
#include <vector>

static std::string slurp(const std::string& path) {
    std::ifstream input(path.c_str(), std::ios::binary);
    if (!input) throw std::runtime_error("cannot read " + path);
    return std::string((std::istreambuf_iterator<char>(input)),
                       std::istreambuf_iterator<char>());
}

static std::string json_string(const std::string& text, const std::string& key) {
    const std::regex expression("\\\"" + key + "\\\"\\s*:\\s*\\\"([^\\\"]*)\\\"");
    std::smatch match;
    if (!std::regex_search(text, match, expression)) throw std::runtime_error("missing JSON string " + key);
    return match[1];
}

static long long json_integer(const std::string& text, const std::string& key) {
    const std::regex expression("\\\"" + key + "\\\"\\s*:\\s*([0-9]+)");
    std::smatch match;
    if (!std::regex_search(text, match, expression)) throw std::runtime_error("missing JSON integer " + key);
    return std::stoll(match[1]);
}

static double slope(const std::vector<double>& y, int first, int last) {
    long double sum_x = 0, sum_y = 0, sum_xx = 0, sum_xy = 0;
    const int n = last - first + 1;
    for (int lag = first; lag <= last; ++lag) {
        sum_x += lag; sum_y += y[lag]; sum_xx += (long double)lag * lag; sum_xy += (long double)lag * y[lag];
    }
    return (double)((n * sum_xy - sum_x * sum_y) / (n * sum_xx - sum_x * sum_x));
}

int main(int argc, char* argv[]) {
    if (argc != 8) {
        std::cerr << "usage: t002_stationary_analysis TRAJECTORY_DIR EXPECTED_SOURCE_ID MAX_LAG FIT_FIRST FIT_LAST OUTPUT_CSV RUN_SUMMARY_CSV\\n";
        return 2;
    }
    try {
        const std::string directory = argv[1];
        const std::string expected_source = argv[2];
        const int max_lag = std::atoi(argv[3]);
        const int fit_first = std::atoi(argv[4]);
        const int fit_last = std::atoi(argv[5]);
        const std::string metadata = slurp(directory + "/metadata.json");
        const std::string source_id = json_string(metadata, "source_code_commit_or_hash");
        if (source_id == "unversioned-build" || source_id != expected_source)
            throw std::runtime_error("immutable source ID is absent or mismatched");
        const int steps = (int)json_integer(metadata, "record_length");
        const int walkers = (int)json_integer(metadata, "number_of_walkers_recorded");
        const long long run_id = json_integer(metadata, "run_id");
        if (max_lag < 1 || max_lag > steps || fit_first < 1 || fit_last > max_lag || fit_first > fit_last)
            throw std::runtime_error("invalid analysis lags");
        const std::string raw = slurp(directory + "/velocity.bin");
        if ((long long)raw.size() != 2LL * steps * walkers) throw std::runtime_error("velocity.bin size mismatch");
        std::vector<int> x((steps + 1) * walkers, 0), y((steps + 1) * walkers, 0);
        auto index = [walkers](int time, int walker) { return time * walkers + walker; };
        for (int time = 0; time < steps; ++time) {
            for (int walker = 0; walker < walkers; ++walker) {
                const int byte = 2 * (time * walkers + walker);
                const signed char dx = static_cast<signed char>(raw[byte]);
                const signed char dy = static_cast<signed char>(raw[byte + 1]);
                x[index(time + 1, walker)] = x[index(time, walker)] + dx;
                y[index(time + 1, walker)] = y[index(time, walker)] + dy;
            }
        }
        std::vector<double> correlation(max_lag + 1), direct(max_lag + 1), gk(max_lag + 1);
        for (int lag = 0; lag <= max_lag; ++lag) {
            long double csum = 0, msd_sum = 0;
            for (int time = 0; time < steps - lag; ++time) for (int walker = 0; walker < walkers; ++walker) {
                const int byte0 = 2 * (time * walkers + walker), byte1 = 2 * ((time + lag) * walkers + walker);
                const signed char dx0 = static_cast<signed char>(raw[byte0]), dy0 = static_cast<signed char>(raw[byte0 + 1]);
                const signed char dx1 = static_cast<signed char>(raw[byte1]), dy1 = static_cast<signed char>(raw[byte1 + 1]);
                csum += dx0 * dx1 + dy0 * dy1;
            }
            for (int time = 0; time <= steps - lag; ++time) for (int walker = 0; walker < walkers; ++walker) {
                const long long dx = x[index(time + lag, walker)] - x[index(time, walker)];
                const long long dy = y[index(time + lag, walker)] - y[index(time, walker)];
                msd_sum += dx * dx + dy * dy;
            }
            correlation[lag] = (double)(csum / ((long double)(steps - lag) * walkers));
            direct[lag] = (double)(msd_sum / ((long double)(steps + 1 - lag) * walkers));
        }
        for (int lag = 0; lag <= max_lag; ++lag) {
            long double value = (long double)lag * correlation[0];
            for (int separation = 1; separation < lag; ++separation)
                value += 2.0L * (lag - separation) * correlation[separation];
            gk[lag] = (double)value;
        }
        #if 0
        std::ofstream output(argv[6]);
        output << std::setprecision(17) << "run_id,lag,velocity_correlation,direct_stationary_msd,green_kubo_msd\\n";
        for (int lag = 0; lag <= max_lag; ++lag)
            output << run_id << ',' << lag << ',' << correlation[lag] << ',' << direct[lag] << ',' << gk[lag] << '\\n';
        #endif
        std::ofstream output(argv[6]);
        output << std::setprecision(17) << "run_id,lag,velocity_correlation,direct_stationary_msd,green_kubo_msd" << std::endl;
        for (int lag = 0; lag <= max_lag; ++lag)
            output << run_id << ',' << lag << ',' << correlation[lag] << ',' << direct[lag] << ',' << gk[lag] << std::endl;
        long double integral = correlation[0];
        for (int lag = 1; lag <= max_lag; ++lag) integral += 2.0L * correlation[lag];
        #if 0
        std::ofstream summary(argv[7]);
        summary << std::setprecision(17) << "run_id,D_GK_lag_" << max_lag << ",D_MSD_slope_" << fit_first << "_" << fit_last << "\\n";
        summary << run_id << ',' << (double)(integral / 4.0L) << ',' << slope(direct, fit_first, fit_last) / 4.0 << '\\n';
        #endif
        std::ofstream summary(argv[7]);
        summary << std::setprecision(17) << "run_id,D_GK_lag_" << max_lag << ",D_MSD_slope_" << fit_first << "_" << fit_last << std::endl;
        summary << run_id << ',' << (double)(integral / 4.0L) << ',' << slope(direct, fit_first, fit_last) / 4.0 << std::endl;
    } catch (const std::exception& error) {
        #if 0
        std::cerr << "analysis error: " << error.what() << '\\n';
        return 1;
        #endif
        std::cerr << "analysis error: " << error.what() << std::endl;
        return 1;
    }
}
