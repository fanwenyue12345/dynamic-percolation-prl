#include "../episode_clock.hpp"

#include <cassert>
#include <cstdint>
#include <vector>

namespace {

int edge_index(int i, int j, int direction, int M) {
    return i * M * 2 + j * 2 + direction;
}

std::vector<uint8_t> edges_with_east_bonds(int M,
                                            const std::vector<std::pair<int, int> >& bonds) {
    std::vector<uint8_t> edges(M * M * 2, 0);
    for (const auto& bond : bonds)
        edges[edge_index(bond.first, bond.second, 0, M)] = 1;
    return edges;
}

void test_opening_and_closing_do_not_end_an_episode() {
    const int M = 4;
    const auto initial = edges_with_east_bonds(M, {{0, 0}}); // (0,0)<->(0,1)
    EpisodeClock clock(M, 1);
    clock.initialize({0}, {0}, {0}, {0}, initial, 0);

    const auto opened = edges_with_east_bonds(M, {{0, 0}, {0, 1}});
    clock.observe_post_walker(1, {0}, {0}, {0}, {0}, opened);
    assert(clock.completed().empty());

    const auto closed = edges_with_east_bonds(M, {});
    clock.observe_post_walker(2, {0}, {0}, {0}, {0}, closed);
    assert(clock.completed().empty());
}

void test_immediate_exit_uses_post_renewal_component_and_duration_one() {
    const int M = 4;
    const auto initial = edges_with_east_bonds(M, {{0, 0}}); // C0={0,0;0,1}
    EpisodeClock clock(M, 1);
    clock.initialize({0}, {0}, {0}, {0}, initial, 0);

    const auto post_renewal = edges_with_east_bonds(M, {{0, 1}}); // new C={0,1;0,2}
    clock.observe_post_walker(1, {0}, {2}, {2}, {0}, post_renewal);
    assert(clock.completed().size() == 1);
    const EpisodeRecord& event = clock.completed().front();
    assert(event.start_time == 0);
    assert(event.end_time == 1);
    assert(event.duration == 1);
    assert(event.dx == 2);
    assert(event.dy == 0);
    assert(!event.right_censored);
    assert(clock.current_episode_index(0) == 1);
    assert(clock.current_start_time(0) == 1);
    assert(clock.current_cluster_size(0) == 2);
}

void test_delayed_exit_and_reentry_are_measured_against_the_current_frozen_set() {
    const int M = 4;
    const auto first = edges_with_east_bonds(M, {{0, 0}}); // {0,0;0,1}
    EpisodeClock clock(M, 1);
    clock.initialize({0}, {0}, {0}, {0}, first, 0);

    clock.observe_post_walker(1, {0}, {1}, {1}, {0}, first); // still inside C0
    const auto second = edges_with_east_bonds(M, {{0, 1}}); // C1={0,1;0,2}
    clock.observe_post_walker(2, {0}, {2}, {2}, {0}, second); // exit C0
    clock.observe_post_walker(3, {0}, {1}, {1}, {0}, second); // re-entry old C0, inside C1
    assert(clock.completed().size() == 1);
    assert(clock.completed().front().duration == 2);
    const auto third = edges_with_east_bonds(M, {});
    clock.observe_post_walker(4, {0}, {0}, {0}, {0}, third); // exit C1
    assert(clock.completed().size() == 2);
    assert(clock.completed()[1].start_time == 2);
    assert(clock.completed()[1].end_time == 4);
    assert(clock.completed()[1].duration == 2);
}

void test_periodic_component_crosses_the_boundary_without_an_escape() {
    const int M = 4;
    const auto periodic = edges_with_east_bonds(M, {{0, 3}}); // (0,3)<->(0,0)
    EpisodeClock clock(M, 1);
    clock.initialize({0}, {3}, {0}, {0}, periodic, 0);
    clock.observe_post_walker(1, {0}, {0}, {1}, {0}, periodic);
    assert(clock.completed().empty());
}

void test_final_open_episode_is_right_censored_without_a_fake_escape() {
    const int M = 4;
    const auto initial = edges_with_east_bonds(M, {{0, 0}});
    EpisodeClock clock(M, 1);
    clock.initialize({0}, {0}, {0}, {0}, initial, 0);
    clock.observe_post_walker(1, {0}, {1}, {1}, {0}, initial);
    const std::vector<EpisodeRecord> censored = clock.finish(5, {1}, {0});
    assert(clock.completed().empty());
    assert(censored.size() == 1);
    assert(censored.front().start_time == 0);
    assert(censored.front().end_time == 5);
    assert(censored.front().duration == 5);
    assert(censored.front().right_censored);
}

} // namespace

int main() {
    test_opening_and_closing_do_not_end_an_episode();
    test_immediate_exit_uses_post_renewal_component_and_duration_one();
    test_delayed_exit_and_reentry_are_measured_against_the_current_frozen_set();
    test_periodic_component_crosses_the_boundary_without_an_escape();
    test_final_open_episode_is_right_censored_without_a_fake_escape();
    return 0;
}
