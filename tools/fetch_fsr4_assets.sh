#!/usr/bin/env bash
# Puts the FSR 4 v07 INT8/DOT4 asset set (SPIR-V passes, model initializers, pre-pass weights) used by the
# FSR-Vulkan provider into fsr4_shaders/ of a source tree, every file checked against its pinned SHA-256
# (packaging/windows/fsr4-v07.json; docs/SECURITY_REVIEW.md). The assets were built by Q2RTX from AMD's
# MIT-licensed FidelityFX SDK FSR 4 source (see LICENSE-FSR4-v07.txt). A development tool: the Lone Hunter
# package always carries them, and the launcher never downloads them.
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
exec python3 packaging/windows/fetch_fsr4_v07.py --dir fsr4_shaders "$@"
