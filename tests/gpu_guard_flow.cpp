#include "../src/gpu_guard.cpp"
#include <cstdio>
#include <cstring>
namespace fgvk {void Log(const char*,...) {}}
int main(){
 using namespace fgvk;int failures=0;
 auto check=[&](bool value){if(!value)++failures;};
 check(!IsGpuBlocked());
 for(auto name:{"NVIDIA GeForce RTX 2060","NVIDIA GeForce RTX 3080 Ti","NVIDIA GeForce RTX 4090","NVIDIA GeForce RTX 5090"})check(FrameGenerationGpu(0x10de,name)==GpuCompatibility::RTX);
 check(FrameGenerationGpu(0x10de,"NVIDIA GeForce GTX 1660 SUPER")==GpuCompatibility::GTX);
 check(FrameGenerationGpu(0x1002,"AMD Radeon")==GpuCompatibility::AMD);
 check(FrameGenerationGpu(0x8086,"Intel Arc")==GpuCompatibility::Intel);
 check(FrameGenerationGpu(0,"RTX 3080")==GpuCompatibility::Unknown);
 check(FrameGenerationGpu(0x10de,nullptr)==GpuCompatibility::Unknown);
 ReportUnsupportedGpu(0x10de,"NVIDIA GeForce GTX 1660 SUPER");
 check(IsGpuBlocked());
 auto errors=RuntimeErrors::SnapshotErrors();
 check(errors.count==1 && errors.entries[0].code==RuntimeErrors::Code::UnsupportedGpu);
 check(std::strstr(errors.entries[0].detail.data(),"GTX") && std::strstr(errors.entries[0].detail.data(),"DLSS Super Resolution"));
 RuntimeErrors::ClearError(RuntimeErrors::Code::UnsupportedGpu);
 ReportUnsupportedGpu(0x1002,"AMD Radeon",true);
 errors=RuntimeErrors::SnapshotErrors();
 check(errors.count==1 && std::strstr(errors.entries[0].detail.data(),"TEST MODE"));
 std::printf("GPU compatibility: RTX/GTX/AMD/Intel/unknown, capture disabled, error reported and caller returned without blocking/exit: %s\n",failures?"FAIL":"PASS");
 return failures?1:0;
}
