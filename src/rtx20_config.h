#pragma once
#include "config.h"
namespace fgvk {
enum class Rtx20AutoResult { None, RestartRequired, SaveFailed };
// Save a next-launch setting only after inspecting the owned Vulkan GPU.
// Never mutate the live provider: its instance/device hooks are already chosen.
Rtx20AutoResult SaveAutomaticRtx20(const Config&,uint32_t vendor,const char* name,const char* iniPath);
Rtx20AutoResult AutoEnableRtx20ForDevice(uint32_t vendor,const char* name);
}
