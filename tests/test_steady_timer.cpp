// SPDX-License-Identifier: GPL-2.0-or-later
// The equeue timer that replaced Boost.Asio (gpu/shim/core/libraries/kernel/steady_timer.h).
#include "core/libraries/kernel/steady_timer.h"
#include <atomic>
#include <cassert>
#include <cstdio>
#include <thread>
using namespace Libraries::Kernel;
using namespace std::chrono;
int main() {
    std::jthread service([](std::stop_token s) { TimerService::Instance().Run(s); });
    std::vector<int> order; std::mutex m; std::atomic<int> fired{0};
    auto add = [&](int v) { std::scoped_lock l{m}; order.push_back(v); ++fired; };
    SteadyTimer late(milliseconds(120)), early(milliseconds(40)), mid(milliseconds(80));
    late.async_wait([&](bool c) { assert(!c); add(3); });
    early.async_wait([&](bool c) { assert(!c); add(1); });
    mid.async_wait([&](bool c) { assert(!c); add(2); });
    { SteadyTimer cancelled(milliseconds(60)); cancelled.async_wait([&](bool) { add(99); }); }  // destroyed: never runs
    std::this_thread::sleep_for(milliseconds(250));
    assert(fired == 3 && order == std::vector<int>({1, 2, 3}));
    // a periodic timer as equeue does it: expires_at(expiry() + period) then async_wait again
    SteadyTimer periodic(milliseconds(20)); std::atomic<int> ticks{0};
    std::function<void(bool)> tick = [&](bool c) { if (c) return; if (++ticks < 5) { periodic.expires_at(periodic.expiry() + milliseconds(20)); periodic.async_wait(tick); } };
    auto start = steady_clock::now(); periodic.async_wait(tick);
    while (ticks < 5 && steady_clock::now() - start < seconds(2)) std::this_thread::sleep_for(milliseconds(5));
    auto took = duration_cast<milliseconds>(steady_clock::now() - start).count();
    assert(ticks == 5 && took >= 95 && took < 400);
    // expires_at cancels the pending wait
    SteadyTimer moved(milliseconds(30)); std::atomic<int> runs{0};
    moved.async_wait([&](bool) { runs += 100; }); moved.expires_at(steady_clock::now() + milliseconds(10)); moved.async_wait([&](bool) { runs += 1; });
    std::this_thread::sleep_for(milliseconds(100)); assert(runs == 1);
    std::printf("PASS: steady_timer order, cancel on destroy, periodic re-arm (%lld ms for 5 ticks), expiry change\n", (long long)took);
}
