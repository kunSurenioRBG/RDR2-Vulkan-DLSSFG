#include "rtx20_config.h"
#include "gpu_guard.h"
#include "log.h"
#include <windows.h>
#include <cstring>
namespace fgvk {
namespace {
bool AutomaticTuringTarget(uint32_t vendor,const char* name){
  if(FrameGenerationGpu(vendor,name)!=GpuCompatibility::RTX)return false;
  // RTX 2000 Ada and the Ampere-based RTX 2050 must not opt into the
  // Turing-specific route just because their names contain "RTX 20".
  for(auto model:{"GeForce RTX 2060","GeForce RTX 2070","GeForce RTX 2080"}){
    auto found=std::strstr(name,model);
    if(found && (!found[std::strlen(model)] || found[std::strlen(model)]==' '))return true;
  }
  return false;
}
}
Rtx20AutoResult SaveAutomaticRtx20(const Config& cfg,uint32_t vendor,const char* name,const char* path){
  if(!cfg.enabled || !cfg.autoRTX20 || cfg.experimentalRTX20 ||
     (cfg.provider!=FGProvider::DLSSG && cfg.provider!=FGProvider::DLSSGBridge) ||
     !AutomaticTuringTarget(vendor,name))return Rtx20AutoResult::None;
  if(!path || !path[0])return Rtx20AutoResult::SaveFailed;
  // Repeated device creation attempts must not keep rewriting the user's INI.
  if(GetPrivateProfileIntA("fgvk","EnableExperimentalRTX20",0,path)!=1){
    SetLastError(ERROR_SUCCESS);
    if(!WritePrivateProfileStringA("fgvk","EnableExperimentalRTX20","1",path)){
      Log("RTX 20 automatic setup: could not save EnableExperimentalRTX20=1; Windows error=%lu; current provider preserved",GetLastError());
      return Rtx20AutoResult::SaveFailed;
    }
  }
  if(GetPrivateProfileIntA("fgvk","EnableExperimentalRTX20",0,path)!=1){
    Log("RTX 20 automatic setup: INI readback failed; current provider preserved");return Rtx20AutoResult::SaveFailed;
  }
  Log("RTX 20 automatic setup: active Vulkan GPU=%s vendor=0x%x; EnableExperimentalRTX20=1 saved; restart RDR2 once to apply; game renderer remains Vulkan",name,vendor);
  return Rtx20AutoResult::RestartRequired;
}
}
