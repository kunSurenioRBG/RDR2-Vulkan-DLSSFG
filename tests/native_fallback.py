"""Compile extracted production routing functions with a mock driver; no game/GPU is used.
The optional --baseline v1.0.1 must fail on the reported lost-menu route.
"""
from pathlib import Path
import argparse,subprocess
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--zig',type=Path,required=True)
parser.add_argument('--dependency-root',type=Path,required=True)
parser.add_argument('--build-root',type=Path,required=True)
parser.add_argument('--baseline')
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
if args.baseline:
    source=subprocess.run(['git','-C',str(root),'show',args.baseline+':src/vkhooks.cpp'],check=True,capture_output=True,text=True).stdout
else:source=(root/'src/vkhooks.cpp').read_text()
def function(signature):
    start=source.index(signature);opening=source.index('{',start);depth=1;end=opening+1
    while depth:
        depth+=(source[end]=='{')-(source[end]=='}');end+=1
    return source[start:end]
signatures=['static VKAPI_ATTR VkResult VKAPI_CALL h_CreateDeviceExport(',
            'static PFN_vkVoidFunction GameViewGDPA(VkDevice dev, const char* name){',
            'static VKAPI_ATTR VkResult VKAPI_CALL GameExtensions(',
            'static VKAPI_ATTR VkResult VKAPI_CALL w_AcquireNextImage2KHR(']
helper=function('static bool ProviderExtensionsActive(){') if 'static bool ProviderExtensionsActive(){' in source else ''

prefix=r'''
#define VK_NO_PROTOTYPES
#include <vulkan/vulkan.h>
#include <atomic>
#include <vector>
#include "gpu_guard.h"
using fgvk::FrameGenerationGpu;using fgvk::GpuCompatibility;
#include <cstdio>
#include <cstring>
enum class Provider { Native, Bridge, DLSSG=Native };
using FGProvider=Provider;
struct Config {Provider provider=Provider::Native;};Config config;
Config& Cfg(){return config;}
bool IsDX12Bridge(Provider p){return p==Provider::Bridge;}
bool forceReal=false;bool ForceReal(){return forceReal;}
struct Reentry {};
void Log(const char*,...){}void LogDebug(const char*,...){}
VkInstance gInstance{};VkDevice gDevice{};
std::atomic<VkDevice> g_ownedDevice{};
int g_loaderCreateReentry{},g_reentry{},g_loaderCreateDevice{},bookkeepingCalls{},nativeCalls{};
PFN_vkGetInstanceProcAddr ip_GIPA{};PFN_vkGetDeviceProcAddr ip_GDPA{},o_GDPA_real{};
PFN_vkCreateDevice t_CreateDevice{},o_CreateDevice_export{};
PFN_vkCreateSwapchainKHR t_CreateSwapchainKHR{};PFN_vkQueuePresentKHR t_QueuePresentKHR{};
bool createFailure=false;
VKAPI_ATTR VkResult VKAPI_CALL NativeCreate(VkPhysicalDevice,const VkDeviceCreateInfo*,const VkAllocationCallbacks*,VkDevice* out){
 ++nativeCalls;if(createFailure)return VK_ERROR_INITIALIZATION_FAILED;*out=reinterpret_cast<VkDevice>(0x3000);return VK_SUCCESS;
}
VKAPI_ATTR VkResult VKAPI_CALL NativePresent(VkQueue,const VkPresentInfoKHR*){return VK_SUCCESS;}
VKAPI_ATTR VkResult VKAPI_CALL w_QueuePresentKHR(VkQueue,const VkPresentInfoKHR*){return VK_SUCCESS;}
VKAPI_ATTR VkResult VKAPI_CALL w_CreateSwapchainKHR(VkDevice,const VkSwapchainCreateInfoKHR*,const VkAllocationCallbacks*,VkSwapchainKHR*){return VK_SUCCESS;}
static PFN_vkVoidFunction GameViewGDPA(VkDevice,const char*);
VKAPI_ATTR PFN_vkVoidFunction VKAPI_CALL w_GetDeviceProcAddr(VkDevice device,const char* name){return GameViewGDPA(device,name);}
PFN_vkVoidFunction WrapDeviceFn(const char*,PFN_vkVoidFunction p){return p;}
VKAPI_ATTR PFN_vkVoidFunction VKAPI_CALL NativeGDPA(VkDevice,const char*){return reinterpret_cast<PFN_vkVoidFunction>(NativePresent);}
VKAPI_ATTR PFN_vkVoidFunction VKAPI_CALL ProxyGIPA(VkInstance,const char*){return reinterpret_cast<PFN_vkVoidFunction>(NativeCreate);}
// Replace the real driver and the large creation wrapper with bookkeeping
// stubs; the two routing functions under investigation are extracted verbatim.
static VKAPI_ATTR VkResult VKAPI_CALL w_CreateDevice(VkPhysicalDevice pd,const VkDeviceCreateInfo* ci,const VkAllocationCallbacks* a,VkDevice* out){
 ++bookkeepingCalls;auto result=NativeCreate(pd,ci,a,out);
 if(result==VK_SUCCESS){gDevice=*out;g_ownedDevice.store(*out);}return result;
}

std::atomic<bool> frameGenerationAvailable{true};bool captureDisabled=false;
bool IsGpuBlocked(){return captureDisabled;}
bool CallerIsStreamline(void*){return false;}void* _ReturnAddress(){return nullptr;}
bool XessHiddenExtension(const char*){return false;}
PFN_vkGetInstanceProcAddr o_GIPA{};PFN_vkEnumerateDeviceExtensionProperties o_EnumerateExtensions{};
uint32_t selectedVendor=0x10de;const char* selectedName="NVIDIA GeForce RTX 3080 Ti";
VKAPI_ATTR void VKAPI_CALL Properties(VkPhysicalDevice,VkPhysicalDeviceProperties* out){out->vendorID=selectedVendor;std::snprintf(out->deviceName,sizeof(out->deviceName),"%s",selectedName);}
VKAPI_ATTR PFN_vkVoidFunction VKAPI_CALL PropertiesGIPA(VkInstance,const char*){return reinterpret_cast<PFN_vkVoidFunction>(Properties);}
VKAPI_ATTR VkResult VKAPI_CALL Enumerate(VkPhysicalDevice,const char* layer,uint32_t* count,VkExtensionProperties* out){
 if(layer)return VK_ERROR_LAYER_NOT_PRESENT;if(!count)return VK_ERROR_INITIALIZATION_FAILED;
 VkExtensionProperties all[2]{};std::strcpy(all[0].extensionName,VK_EXT_BUFFER_DEVICE_ADDRESS_EXTENSION_NAME);std::strcpy(all[1].extensionName,VK_KHR_SWAPCHAIN_EXTENSION_NAME);
 if(!out){*count=2;return VK_SUCCESS;}auto n=*count<2?*count:2u;for(uint32_t i=0;i<n;++i)out[i]=all[i];*count=n;return n<2?VK_INCOMPLETE:VK_SUCCESS;
}
struct PosScope{explicit PosScope(int){}};
PFN_vkAcquireNextImageKHR t_AcquireNextImageKHR{};PFN_vkAcquireNextImage2KHR t_AcquireNextImage2KHR{};
int acquired1=0,acquired2=0;const VkAcquireNextImageInfoKHR* seenInfo{};
VKAPI_ATTR VkResult VKAPI_CALL NativeAcquire2(VkDevice,const VkAcquireNextImageInfoKHR* info,uint32_t* index){++acquired2;seenInfo=info;*index=2;return VK_SUBOPTIMAL_KHR;}
VKAPI_ATTR VkResult VKAPI_CALL w_AcquireNextImageKHR(VkDevice,VkSwapchainKHR,uint64_t,VkSemaphore,VkFence,uint32_t*){++acquired1;return VK_SUCCESS;}
'''

suffix=r'''
int main(){
 int failures=0;
 auto check=[&](bool value,const char* name){if(!value){std::printf("FAIL: %s\n",name);++failures;}};
 auto create=[&](Provider provider,bool proxy,bool reentry){
  config.provider=provider;forceReal=reentry;gInstance=reinterpret_cast<VkInstance>(0x1000);gDevice=nullptr;g_ownedDevice.store(nullptr);
  bookkeepingCalls=nativeCalls=0;t_CreateDevice=nullptr;t_CreateSwapchainKHR=nullptr;t_QueuePresentKHR=nullptr;
  o_CreateDevice_export=NativeCreate;o_GDPA_real=NativeGDPA;ip_GIPA=proxy?ProxyGIPA:nullptr;ip_GDPA=proxy?NativeGDPA:nullptr;
  VkDeviceCreateInfo ci{VK_STRUCTURE_TYPE_DEVICE_CREATE_INFO};VkDevice device{};
  auto result=h_CreateDeviceExport(nullptr,&ci,nullptr,&device);
  bool wrapped=GameViewGDPA(device,"vkQueuePresentKHR")==reinterpret_cast<PFN_vkVoidFunction>(w_QueuePresentKHR);
  return result==VK_SUCCESS && nativeCalls==1 && wrapped && device==g_ownedDevice.load() && bookkeepingCalls==1;
 };
 check(create(Provider::Native,false,false),"native provider rejected: exported creation must retain owner and menu presentation");
 if(failures)return 1; // The old version fails here without executing its null-resolver path.
 check(create(Provider::Native,true,false),"working native provider still routes presentation");
 check(create(Provider::Bridge,false,false),"interoperability device routes presentation");
 check(!create(Provider::Native,false,true) && bookkeepingCalls==0 && nativeCalls==1,"reentrant loader creation bypasses wrappers exactly once");
 forceReal=false;createFailure=true;check(!create(Provider::Native,false,false) && g_ownedDevice.load()==nullptr,"failed creation does not claim an owner");createFailure=false;
 check(create(Provider::Native,false,false),"native owner can be created on retry");
 check(GameViewGDPA(reinterpret_cast<VkDevice>(0x9999),"vkQueuePresentKHR")==reinterpret_cast<PFN_vkVoidFunction>(NativePresent),"foreign device stays native");
 o_GIPA=PropertiesGIPA;o_EnumerateExtensions=Enumerate;
 auto extensions=[&](bool available,bool proxy,uint32_t vendor,bool reentry,uint32_t expected){
  frameGenerationAvailable=available;forceReal=reentry;selectedVendor=vendor;config.provider=Provider::Native;
  ip_GIPA=proxy?ProxyGIPA:nullptr;ip_GDPA=proxy?NativeGDPA:nullptr;
  VkExtensionProperties entries[2]{};uint32_t count=2;
  auto result=GameExtensions(nullptr,nullptr,&count,entries);
  check(result==VK_SUCCESS && count==expected,"extension list matches actual provider/GPU availability");
  if(expected==2)check(!std::strcmp(entries[0].extensionName,VK_EXT_BUFFER_DEVICE_ADDRESS_EXTENSION_NAME),"native extension preserved verbatim");
 };
 extensions(false,true,0x10de,false,2);extensions(true,false,0x10de,false,2);
 extensions(true,true,0x1002,false,2);extensions(true,true,0x10de,true,2);extensions(true,true,0x10de,false,1);
 frameGenerationAvailable=false;forceReal=false;uint32_t count=2;
 check(GameExtensions(nullptr,"missing-layer",&count,nullptr)==VK_ERROR_LAYER_NOT_PRESENT && count==2,"native enumeration error and count preserved");
 ip_GDPA=nullptr;t_AcquireNextImage2KHR=NativeAcquire2;
 VkAcquireNextImageInfoKHR info{VK_STRUCTURE_TYPE_ACQUIRE_NEXT_IMAGE_INFO_KHR};info.deviceMask=1;info.timeout=12345;uint32_t index=0;
 auto result=w_AcquireNextImage2KHR(gDevice,&info,&index);
 check(result==VK_SUBOPTIMAL_KHR && index==2 && acquired2==1 && acquired1==0 && seenInfo==&info,"fallback Acquire2 forwards exact arguments/result without dereferencing absent Streamline");
 frameGenerationAvailable=true;info.deviceMask=3;
 result=w_AcquireNextImage2KHR(gDevice,&info,&index);
 check(result==VK_SUBOPTIMAL_KHR && acquired2==2 && acquired1==0,"absent resolver remains safe even before provider state is retired");
 std::printf("Production routing: native fallback, working provider, reentry, failed create/retry, foreign device, native extensions and absent-resolver acquire: %s\n",failures?"FAIL":"PASS");
 return failures?1:0;
}
'''

args.build_root.mkdir(parents=True,exist_ok=True)
fixture=args.build_root/('native-fallback-before.cpp' if args.baseline else 'native-fallback.cpp')
fixture.write_text(prefix+helper+'\n'+'\n'.join(function(signature) for signature in signatures)+suffix)
binary=fixture.with_suffix('.exe')
subprocess.run([str(args.zig.resolve()),'c++','-std=c++17','-O2','-I'+str(args.dependency_root.resolve()/'Vulkan-Headers/include'),'-I'+str(root/'src'),str(fixture),'-o',str(binary)],check=True)
result=subprocess.run([str(binary.resolve())])
if args.baseline:
    assert result.returncode==1,'Baseline did not reproduce the expected lost-owner failure'
    print('Expected baseline failure reproduced: native provider unavailable loses owner/menu routing')
elif result.returncode:raise SystemExit(result.returncode)
