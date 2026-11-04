#include "gpu_guard.h"
#include "log.h"
#include "runtime_errors.h"
#include <atomic>
#include <cstdio>
namespace fgvk {
namespace {std::atomic<bool> captureDisabled{false};}
bool IsGpuBlocked() noexcept {return captureDisabled.load(std::memory_order_acquire);}
void DisableFrameGenerationCapture() noexcept {captureDisabled.store(true,std::memory_order_release);}
void ReportUnsupportedGpu(std::uint32_t vendor,const char* name,bool simulated){
    DisableFrameGenerationCapture();
    const auto gpu=FrameGenerationGpu(vendor,name);
    const char* reason=gpu==GpuCompatibility::GTX
        ? "GTX has no DLSS Super Resolution input path for this mod; choosing XeSS FG does not remove that requirement."
        : gpu==GpuCompatibility::AMD || gpu==GpuCompatibility::Intel
        ? "This build requires RDR2's NVIDIA RTX DLSS input path."
        : "This GPU was not recognized as a supported RTX family; frame generation was not started.";
    char detail[256]{};
    std::snprintf(detail,sizeof(detail),"%sGPU %s (vendor=0x%x): %s",simulated?"TEST MODE: ":"",name?name:"unknown",vendor,reason);
    RuntimeErrors::ReportError(RuntimeErrors::Code::UnsupportedGpu,detail);
    Log("FG-207 %s Native Vulkan rendering and the menu remain available; no modal dialog or forced exit.",detail);
}
}
