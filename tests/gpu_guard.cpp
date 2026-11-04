#include "../src/gpu_guard.h"

static_assert(fgvk::IsUnsupportedGpuVendor(0x1002u), "AMD is unavailable for this DLSS-input integration");
static_assert(!fgvk::IsUnsupportedGpuVendor(0x10DEu), "NVIDIA needs a model/capability check");
static_assert(fgvk::IsUnsupportedGpuVendor(0x8086u), "Intel cannot provide the game's DLSS input path");
static_assert(fgvk::IsUnsupportedGpuVendor(0u), "Unknown vendor must not initialize FG");
static_assert(fgvk::IsUnsupportedGpuVendor(0xFFFFu), "Unknown vendor must not initialize FG");
