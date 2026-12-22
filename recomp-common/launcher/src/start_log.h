// SPDX-License-Identifier: GPL-3.0-only
// Part of recomp-common.
#pragma once
// The launcher's own log of its start: launcher.log in the logs folder, each step of the start with the time it began
// and how long it took (reading the settings, the caches, the games' checks, the look for their files), so that a
// start that takes long says where the time went. The last start's log is kept as launcher.1.log.
//
// Written a line at a time and flushed, so that what was reached is there even if the computer stops. Any thread may
// write to it.

#include <chrono>
#include <cstdio>
#include <filesystem>
#include <mutex>
#include <string>
#include <system_error>

namespace launcher {

class StartLog {
public:
    // Starts the log in `folder` (made if it is not there); the previous start's is kept as launcher.1.log
    void open(const std::filesystem::path& folder) {
        std::lock_guard<std::mutex> lock(mutex_);
        if (file_) {
            return;
        }
        std::error_code error;
        std::filesystem::create_directories(folder, error);
        const std::filesystem::path log = folder / "launcher.log";
        std::filesystem::rename(log, folder / "launcher.1.log", error);
        file_ = std::fopen(log.u8string().c_str(), "w");
        start_ = std::chrono::steady_clock::now();
        write_locked("start");
    }

    // A step of the start: the one before it ends here, with how long it took
    void step(const std::string& what) {
        std::lock_guard<std::mutex> lock(mutex_);
        end_step_locked();
        step_ = what;
        step_at_ = std::chrono::steady_clock::now();
        write_locked("begin: " + what);
    }

    // The step that is going on ends here
    void end_step() {
        std::lock_guard<std::mutex> lock(mutex_);
        end_step_locked();
    }

    // A line of its own (a thread's work: a game checked, and how long it took)
    void note(const std::string& line) {
        std::lock_guard<std::mutex> lock(mutex_);
        write_locked(line);
    }

    // Seconds since `since`, as text with three decimals ("1.234 s")
    static std::string took(std::chrono::steady_clock::time_point since) {
        char text[32];
        std::snprintf(text, sizeof text, "%.3f s", seconds(since));
        return text;
    }

    ~StartLog() {
        if (file_) {
            std::fclose(file_);
        }
    }

private:
    static double seconds(std::chrono::steady_clock::time_point since) {
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - since).count();
    }
    void end_step_locked() {
        if (!step_.empty()) {
            write_locked("end:   " + step_ + " (" + took(step_at_) + ")");
            step_.clear();
        }
    }
    void write_locked(const std::string& line) {
        if (!file_) {
            return;
        }
        std::fprintf(file_, "[%9.3f] %s\n", seconds(start_), line.c_str());
        std::fflush(file_);
    }

    std::mutex mutex_;
    std::FILE* file_ = nullptr;
    std::chrono::steady_clock::time_point start_ = std::chrono::steady_clock::now();
    std::string step_;
    std::chrono::steady_clock::time_point step_at_;
};

// The launcher's one log of its start
inline StartLog& start_log() {
    static StartLog log;
    return log;
}

}  // namespace launcher
