#pragma once
#include <cstdint>
#include <cstring>

namespace fgvk {
constexpr bool IsUnsupportedGpuVendor(std::uint32_t vendor) noexcept {
    return vendor != 0x10deu;
}
enum class GpuCompatibility { RTX, GTX, AMD, Intel, Unknown };
inline GpuCompatibility FrameGenerationGpu(std::uint32_t vendor,const char* name) noexcept {
    if(vendor==0x1002u)return GpuCompatibility::AMD;
    if(vendor==0x8086u)return GpuCompatibility::Intel;
    if(vendor!=0x10deu || !name)return GpuCompatibility::Unknown;
    if(std::strstr(name,"GTX"))return GpuCompatibility::GTX;
    if(std::strstr(name,"RTX 20") || std::strstr(name,"RTX 30") ||
       std::strstr(name,"RTX 40") || std::strstr(name,"RTX 50"))return GpuCompatibility::RTX;
    return GpuCompatibility::Unknown;
}

// Legacy name: this disables FG input capture, never the game's Vulkan/menu.
bool IsGpuBlocked() noexcept;
void DisableFrameGenerationCapture() noexcept;
void ReportUnsupportedGpu(std::uint32_t vendor,const char* name,bool simulated=false);
}
