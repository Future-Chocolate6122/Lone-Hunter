// SPDX-License-Identifier: GPL-2.0-or-later
// Lone Hunter: the event queue's timers (equeue.cpp) without Boost.Asio. Asio's io_context starts Winsock
// (at start-up) on Windows, which put ws2_32.dll into the game's imports although the game opens no socket.
// The same semantics as the asio::steady_timer the queue used: expires_at/expiry, async_wait with a handler that
// learns whether the wait was cancelled, and a destructor (or a new expiry) that cancels pending waits. One
// service thread (bbgpu.cpp's kernel service) runs the handlers in deadline order.
#pragma once
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <functional>
#include <map>
#include <mutex>
#include <stop_token>
#include <utility>
#include <vector>

namespace Libraries::Kernel {

class TimerService {
public:
    using Clock = std::chrono::steady_clock;
    using Handler = std::function<void(bool cancelled)>;

    static TimerService& Instance() {
        static TimerService service;
        return service;
    }

    std::uint64_t Schedule(Clock::time_point when, Handler handler) {
        std::scoped_lock lock{mutex};
        const auto id = ++next_id;
        const auto it = queue.emplace(when, Entry{id, std::move(handler)});
        by_id.emplace(id, it);
        cv.notify_all();
        return id;
    }

    // A pending wait goes away without its handler running (asio called it with operation_aborted, which the
    // queue only logged). One already running finishes.
    void Cancel(std::uint64_t id) {
        std::scoped_lock lock{mutex};
        if (const auto found = by_id.find(id); found != by_id.end()) {
            queue.erase(found->second);
            by_id.erase(found);
        }
    }

    // The service thread: due handlers in deadline order, outside the lock, until stop is requested.
    void Run(std::stop_token stop) {
        std::unique_lock lock{mutex};
        while (!stop.stop_requested()) {
            if (queue.empty()) {
                cv.wait(lock, stop, [this] { return !queue.empty(); });
                continue;
            }
            const auto when = queue.begin()->first;
            if (Clock::now() < when) {
                cv.wait_until(lock, stop, when, [this, when] { return queue.empty() || queue.begin()->first < when; });
                continue;
            }
            auto entry = std::move(queue.begin()->second);
            queue.erase(queue.begin());
            by_id.erase(entry.id);
            lock.unlock();
            entry.handler(false);
            lock.lock();
        }
    }

    void Notify() {
        std::scoped_lock lock{mutex};
        cv.notify_all();
    }

private:
    struct Entry {
        std::uint64_t id;
        Handler handler;
    };
    using Queue = std::multimap<Clock::time_point, Entry>;

    std::mutex mutex;
    std::condition_variable_any cv;
    Queue queue;
    std::map<std::uint64_t, Queue::iterator> by_id;
    std::uint64_t next_id = 0;
};

class SteadyTimer {
public:
    using Clock = TimerService::Clock;

    template <typename Duration>
    explicit SteadyTimer(Duration after) : expiry_time{Clock::now() + after} {}
    ~SteadyTimer() {
        CancelPending();
    }
    SteadyTimer(const SteadyTimer&) = delete;
    SteadyTimer& operator=(const SteadyTimer&) = delete;

    Clock::time_point expiry() const {
        return expiry_time;
    }
    // As asio's: a new expiry cancels the waits pending for the old one.
    void expires_at(Clock::time_point when) {
        CancelPending();
        expiry_time = when;
    }
    void async_wait(TimerService::Handler handler) {
        pending.push_back(TimerService::Instance().Schedule(expiry_time, std::move(handler)));
    }

private:
    void CancelPending() {
        for (const auto id : pending) {
            TimerService::Instance().Cancel(id);
        }
        pending.clear();
    }

    Clock::time_point expiry_time;
    std::vector<std::uint64_t> pending;
};

} // namespace Libraries::Kernel
