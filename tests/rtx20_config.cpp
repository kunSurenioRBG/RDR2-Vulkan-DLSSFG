#include "../src/rtx20_config.cpp"
#include <string>
#include <fstream>
#include <iterator>
#include <cstdio>
namespace fgvk {void Log(const char*,...) {}}
int main(){
 using namespace fgvk;int failures=0;
 auto check=[&](bool value,const char* description){if(!value){++failures;std::printf("FAIL: %s\n",description);}};
 char folder[MAX_PATH]{};GetTempPathA(sizeof(folder),folder);
 std::string path=std::string(folder)+"rdr2-rtx20-auto-"+std::to_string(GetCurrentProcessId())+".ini";
 if(GetFileAttributesA(path.c_str())!=INVALID_FILE_ATTRIBUTES)return 2;
 auto read=[&](){std::ifstream file(path,std::ios::binary);return std::string(std::istreambuf_iterator<char>(file),{});};
 auto seed=[&](){WritePrivateProfileStringA("fgvk","EnableExperimentalRTX20","0",path.c_str());WritePrivateProfileStringA("fgvk","CustomSetting","preserve-me",path.c_str());WritePrivateProfileStringA("other","value","untouched",path.c_str());};
 seed();Config cfg;cfg.enabled=true;
 for(auto name:{"NVIDIA GeForce RTX 2060","NVIDIA GeForce RTX 2070 SUPER","NVIDIA GeForce RTX 2080 Ti"}){
   seed();auto initial=cfg;
   check(SaveAutomaticRtx20(cfg,0x10de,name,path.c_str())==Rtx20AutoResult::RestartRequired,"RTX 20 setting saved and restart required");
   check(GetPrivateProfileIntA("fgvk","EnableExperimentalRTX20",0,path.c_str())==1,"persisted flag is 1");
   check(!cfg.experimentalRTX20 && cfg.provider==initial.provider && cfg.nativeDLSSGBackend==initial.nativeDLSSGBackend,"live provider not mutated after hooks are installed");
   char value[64]{};GetPrivateProfileStringA("fgvk","CustomSetting","",value,sizeof(value),path.c_str());check(std::string(value)=="preserve-me","other user settings preserved");
   GetPrivateProfileStringA("other","value","",value,sizeof(value),path.c_str());check(std::string(value)=="untouched","other sections preserved");
   auto bytes=read();check(SaveAutomaticRtx20(cfg,0x10de,name,path.c_str())==Rtx20AutoResult::RestartRequired && read()==bytes,"repeated device attempts are idempotent");
 }
 struct Device{uint32_t vendor;const char* name;};
 for(auto device:{Device{0x10de,"NVIDIA GeForce GTX 1660 SUPER"},Device{0x10de,"NVIDIA GeForce RTX 3080 Ti"},Device{0x10de,"NVIDIA GeForce RTX 4090"},Device{0x10de,"NVIDIA GeForce RTX 5090"},Device{0x1002,"RTX 2080"},Device{0x8086,"Intel Arc"},Device{0,"RTX 2080"},Device{0x10de,nullptr}}){
   seed();auto bytes=read();check(SaveAutomaticRtx20(cfg,device.vendor,device.name,path.c_str())==Rtx20AutoResult::None && read()==bytes,"non-RTX20 and non-NVIDIA devices never change the INI");
 }
 auto unchanged=[&](Config config,const char* label){seed();auto bytes=read();check(SaveAutomaticRtx20(config,0x10de,"NVIDIA GeForce RTX 2080",path.c_str())==Rtx20AutoResult::None && read()==bytes,label);};
 for(auto name:{"NVIDIA RTX 2000 Ada Generation","NVIDIA GeForce RTX 2050","NVIDIA GeForce RTX 20600","NVIDIA RTX A2000"}){
   seed();auto bytes=read();check(SaveAutomaticRtx20(cfg,0x10de,name,path.c_str())==Rtx20AutoResult::None && read()==bytes,"similar model names do not select the Turing route");
 }
 auto selected=cfg;selected.autoRTX20=false;unchanged(selected,"automatic setup opt-out respected");
 selected=cfg;selected.experimentalRTX20=true;unchanged(selected,"existing manual opt-in is not rewritten");
 selected=cfg;selected.enabled=false;unchanged(selected,"disabled mod does not change settings");
 selected=cfg;selected.provider=FGProvider::XeSS;unchanged(selected,"XeSS selection preserved");
 selected=cfg;selected.provider=FGProvider::Off;unchanged(selected,"Off selection preserved");
 auto missing=path+".missing/config.ini";
 check(SaveAutomaticRtx20(cfg,0x10de,"NVIDIA GeForce RTX 2080",missing.c_str())==Rtx20AutoResult::SaveFailed,"I/O failure is reported rather than claiming settings were saved");
 check(SaveAutomaticRtx20(cfg,0x10de,"NVIDIA GeForce RTX 2080",nullptr)==Rtx20AutoResult::SaveFailed,"missing INI path is rejected");
 DeleteFileA(path.c_str());
 std::printf("RTX 20 auto setup: real INI save/readback, idempotence, user settings, live-provider preservation, RTX/GTX/vendor discrimination, opt-out, XeSS/Off and I/O failure: %s\n",failures?"FAIL":"PASS");
 return failures?1:0;
}
