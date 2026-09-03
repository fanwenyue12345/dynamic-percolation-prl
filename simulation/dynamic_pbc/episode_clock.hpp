#ifndef DYNAMIC_PBC_EPISODE_CLOCK_HPP
#define DYNAMIC_PBC_EPISODE_CLOCK_HPP

#include <cmath>
#include <cstdint>
#include <queue>
#include <stdexcept>
#include <utility>
#include <vector>

// This header is deliberately independent of RNG and update code.  The caller
// must invoke observe_post_walker only after the simulator's renewal and walker
// steps, which makes an escape a walker crossing of a frozen start-time set.
struct EpisodeRecord {
    int walker_id = -1;
    int episode_index = -1;
    int64_t start_time = 0;
    int64_t end_time = 0;
    int64_t duration = 0;
    int initial_cluster_size = 0;
    double initial_radius_gyration = std::nan("");
    int32_t dx = 0;
    int32_t dy = 0;
    int next_initial_cluster_size = -1;
    bool right_censored = false;
};

struct FrozenComponent {
    std::vector<uint8_t> member;
    int size = 0;
    double radius_gyration = std::nan("");
};

class EpisodeClock {
public:
    EpisodeClock(int M, int walker_count) : M_(M), walkers_(walker_count) {
        if (M_ < 2 || walkers_ < 1) throw std::runtime_error("invalid episode clock shape");
        current_.resize(walkers_);
        start_time_.assign(walkers_, 0);
        start_dx_.assign(walkers_, 0);
        start_dy_.assign(walkers_, 0);
        episode_index_.assign(walkers_, 0);
    }

    void initialize(const std::vector<int32_t>& pi, const std::vector<int32_t>& pj,
                    const std::vector<int32_t>& wdx, const std::vector<int32_t>& wdy,
                    const std::vector<uint8_t>& edges, int64_t time) {
        check_arrays(pi, pj, wdx, wdy, edges);
        if (initialized_) throw std::runtime_error("episode clock initialized twice");
        for (int a = 0; a < walkers_; ++a)
            begin_episode(a, time, pi[a], pj[a], wdx[a], wdy[a], edges);
        initialized_ = true;
    }

    void observe_post_walker(int64_t time, const std::vector<int32_t>& pi,
                             const std::vector<int32_t>& pj, const std::vector<int32_t>& wdx,
                             const std::vector<int32_t>& wdy,
                             const std::vector<uint8_t>& edges) {
        if (!initialized_) throw std::runtime_error("episode clock not initialized");
        check_arrays(pi, pj, wdx, wdy, edges);
        for (int a = 0; a < walkers_; ++a) {
            const int vertex = vertex_index(pi[a], pj[a]);
            if (!current_[a].member[vertex]) {
                EpisodeRecord record = make_record(a, time, wdx[a], wdy[a], false);
                ++episode_index_[a];
                begin_episode(a, time, pi[a], pj[a], wdx[a], wdy[a], edges);
                record.next_initial_cluster_size = current_[a].size;
                completed_.push_back(record);
            }
        }
    }

    std::vector<EpisodeRecord> finish(int64_t horizon, const std::vector<int32_t>& wdx,
                                      const std::vector<int32_t>& wdy) const {
        if (!initialized_ || static_cast<int>(wdx.size()) != walkers_ ||
            static_cast<int>(wdy.size()) != walkers_)
            throw std::runtime_error("invalid episode clock finish arrays");
        std::vector<EpisodeRecord> censored;
        censored.reserve(walkers_);
        for (int a = 0; a < walkers_; ++a)
            censored.push_back(make_record(a, horizon, wdx[a], wdy[a], true));
        return censored;
    }

    const std::vector<EpisodeRecord>& completed() const { return completed_; }
    int current_episode_index(int walker) const { return episode_index_.at(walker); }
    int64_t current_start_time(int walker) const { return start_time_.at(walker); }
    int current_cluster_size(int walker) const { return current_.at(walker).size; }
    double current_radius_gyration(int walker) const { return current_.at(walker).radius_gyration; }
    int32_t current_start_dx(int walker) const { return start_dx_.at(walker); }
    int32_t current_start_dy(int walker) const { return start_dy_.at(walker); }

    FrozenComponent component_at(int i, int j, const std::vector<uint8_t>& edges) const {
        if (static_cast<int>(edges.size()) != 2 * M_ * M_)
            throw std::runtime_error("invalid edge array for component");
        FrozenComponent result;
        result.member.assign(M_ * M_, 0);
        std::queue<std::pair<int, int> > queue;
        result.member[vertex_index(i, j)] = 1;
        queue.push({i, j});
        std::vector<std::pair<int, int> > vertices;
        while (!queue.empty()) {
            const auto site = queue.front();
            queue.pop();
            vertices.push_back(site);
            for (const auto& neighbour : open_neighbours(site.first, site.second, edges)) {
                const int idx = vertex_index(neighbour.first, neighbour.second);
                if (!result.member[idx]) {
                    result.member[idx] = 1;
                    queue.push(neighbour);
                }
            }
        }
        result.size = static_cast<int>(vertices.size());
        result.radius_gyration = finite_component_radius_gyration(vertices, edges);
        return result;
    }

private:
    int M_;
    int walkers_;
    bool initialized_ = false;
    std::vector<FrozenComponent> current_;
    std::vector<int64_t> start_time_;
    std::vector<int32_t> start_dx_, start_dy_;
    std::vector<int> episode_index_;
    std::vector<EpisodeRecord> completed_;

    int wrap(int value) const { return (value % M_ + M_) % M_; }
    int vertex_index(int i, int j) const { return wrap(i) * M_ + wrap(j); }
    int edge_index(int i, int j, int direction) const {
        return wrap(i) * M_ * 2 + wrap(j) * 2 + direction;
    }

    std::vector<std::pair<int, int> > open_neighbours(
            int i, int j, const std::vector<uint8_t>& edges) const {
        std::vector<std::pair<int, int> > result;
        const int west = wrap(j - 1), north = wrap(i - 1);
        if (edges[edge_index(i, j, 0)]) result.push_back({i, wrap(j + 1)});
        if (edges[edge_index(i, west, 0)]) result.push_back({i, west});
        if (edges[edge_index(i, j, 1)]) result.push_back({wrap(i + 1), j});
        if (edges[edge_index(north, j, 1)]) result.push_back({north, j});
        return result;
    }

    double finite_component_radius_gyration(
            const std::vector<std::pair<int, int> >& vertices,
            const std::vector<uint8_t>& edges) const {
        if (vertices.empty()) return std::nan("");
        // Assign an unwrapped coordinate along bonds. A conflict signals a
        // winding component, for which a PBC-independent finite-cluster Rg is
        // intentionally reported as NaN rather than silently mismeasured.
        const int n_sites = M_ * M_;
        std::vector<int> ux(n_sites, 0), uy(n_sites, 0);
        std::vector<uint8_t> assigned(n_sites, 0);
        const auto root = vertices.front();
        const int root_idx = vertex_index(root.first, root.second);
        assigned[root_idx] = 1;
        std::queue<std::pair<int, int> > queue;
        queue.push(root);
        while (!queue.empty()) {
            const auto site = queue.front();
            queue.pop();
            const int current_idx = vertex_index(site.first, site.second);
            for (const auto& next : open_neighbours(site.first, site.second, edges)) {
                const int next_idx = vertex_index(next.first, next.second);
                const int di = (next.first == wrap(site.first + 1)) ? 1 :
                               (next.first == wrap(site.first - 1)) ? -1 : 0;
                const int dj = (next.second == wrap(site.second + 1)) ? 1 :
                               (next.second == wrap(site.second - 1)) ? -1 : 0;
                const int proposed_x = ux[current_idx] + dj;
                const int proposed_y = uy[current_idx] + di;
                if (!assigned[next_idx]) {
                    assigned[next_idx] = 1;
                    ux[next_idx] = proposed_x;
                    uy[next_idx] = proposed_y;
                    queue.push(next);
                } else if (ux[next_idx] != proposed_x || uy[next_idx] != proposed_y) {
                    return std::nan("");
                }
            }
        }
        double mean_x = 0.0, mean_y = 0.0;
        for (const auto& site : vertices) {
            const int idx = vertex_index(site.first, site.second);
            mean_x += ux[idx]; mean_y += uy[idx];
        }
        mean_x /= vertices.size(); mean_y /= vertices.size();
        double squared = 0.0;
        for (const auto& site : vertices) {
            const int idx = vertex_index(site.first, site.second);
            const double dx = ux[idx] - mean_x, dy = uy[idx] - mean_y;
            squared += dx * dx + dy * dy;
        }
        return std::sqrt(squared / vertices.size());
    }

    void begin_episode(int walker, int64_t time, int32_t i, int32_t j, int32_t dx,
                       int32_t dy, const std::vector<uint8_t>& edges) {
        current_[walker] = component_at(i, j, edges);
        start_time_[walker] = time;
        start_dx_[walker] = dx;
        start_dy_[walker] = dy;
    }

    EpisodeRecord make_record(int walker, int64_t time, int32_t dx, int32_t dy,
                              bool censored) const {
        EpisodeRecord result;
        result.walker_id = walker;
        result.episode_index = episode_index_[walker];
        result.start_time = start_time_[walker];
        result.end_time = time;
        result.duration = time - start_time_[walker];
        result.initial_cluster_size = current_[walker].size;
        result.initial_radius_gyration = current_[walker].radius_gyration;
        result.dx = dx - start_dx_[walker];
        result.dy = dy - start_dy_[walker];
        result.right_censored = censored;
        return result;
    }

    void check_arrays(const std::vector<int32_t>& pi, const std::vector<int32_t>& pj,
                      const std::vector<int32_t>& wdx, const std::vector<int32_t>& wdy,
                      const std::vector<uint8_t>& edges) const {
        if (static_cast<int>(pi.size()) != walkers_ || static_cast<int>(pj.size()) != walkers_ ||
            static_cast<int>(wdx.size()) != walkers_ || static_cast<int>(wdy.size()) != walkers_ ||
            static_cast<int>(edges.size()) != 2 * M_ * M_)
            throw std::runtime_error("invalid episode clock arrays");
    }
};

#endif
