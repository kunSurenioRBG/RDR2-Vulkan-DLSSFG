param(
 [string]$ZigPath=(Join-Path $PSScriptRoot '.deps/toolchain/zig.exe'),
 [string]$DependencyRoot=(Join-Path $PSScriptRoot '.deps'),
 [string]$PythonPath='python',
 [string]$BaselineRef=''
)
$ErrorActionPreference='Stop'
$build=Join-Path $DependencyRoot 'rdr2-startup-checks'
New-Item -ItemType Directory -Force $build | Out-Null
$flags=@('c++','-std=c++17','-O2','-UNDEBUG',"-I$(Join-Path $PSScriptRoot 'src')")
foreach($name in @('gpu_guard_flow','rtx20_config','runtime_errors','menu_startup','vulkan_owner','present_route','swapchain_lock')){
 $binary=Join-Path $build "$name.exe"
 & $ZigPath @flags (Join-Path $PSScriptRoot "tests/$name.cpp") -o $binary
 if($LASTEXITCODE){throw "Startup check compilation failed: $name"}
 & $binary
 if($LASTEXITCODE){throw "Startup check failed: $name"}
}
$routing=@((Join-Path $PSScriptRoot 'tests/native_fallback.py'),'--zig',$ZigPath,'--dependency-root',$DependencyRoot,'--build-root',$build)
& $PythonPath @routing
if($LASTEXITCODE){throw 'Production routing check failed'}
if($BaselineRef){
 & $PythonPath @routing '--baseline' $BaselineRef
 if($LASTEXITCODE){throw 'The previous-version regression witness failed'}
}
