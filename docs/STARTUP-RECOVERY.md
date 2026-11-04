# Startup recovery in 1.0.2

This release includes the previous startup-recovery test fixes and automatic RTX20 setup. Users reported that test.1 restored the missing menu and that manually enabling the RTX20 opt-in resolved their provider error after restarting. The new automatic persistence step passes isolated tests; live confirmation of that new step is pending.

## Behavior

- An owned Vulkan device created through the loader export is registered even when FG/Streamline could not initialize. Auxiliary instances/devices and reentrant loader calls retain their native routing.
- The menu's swapchain registration, image queries and presentation remain wrapped independently of FG. Native acquisition forwards directly when the Streamline resolver is absent.
- Provider extension filtering is inactive after startup rejection, without a native interposer, or for an incompatible enumerated physical device. An unused iGPU does not disable the game owner's provider.
- Startup rejection disables FG capture and resource transformations; the original game device settings are used if provider planning or requested feature creation fails. Interoperability-device readiness is reported to the caller instead of silently proceeding with an unusable transport.
- The actual Vulkan GPU vendor/model and raw driver/API versions are logged. Native provider preparation still has to happen before instance creation; its DXGI adapter is explicitly identified as preliminary. If its family differs from the active Vulkan GPU, the provider is not reused across them.
- GTX, AMD, Intel and unrecognized GPUs receive FG-207 in the menu/log. There is no modal compatibility dialog, thread parking or intentional process termination. FG input capture stops while the game's rendering and independent menu path continue.
- Windows version, device creation begin/end, provider preparation and the first fallback presentation are logged without requiring verbose diagnostics.

This correction does not add DLSS input support to GTX, AMD or Intel. It does not enable native DLSS-G on RTX 20. The RTX 20 route remains an experimental interoperability path while RDR2 stays on Vulkan.

## Automatic RTX 20 setup

With DLSS-G selected, the release checks the actual owned Vulkan GPU. On a detected NVIDIA RTX 20, it saves `EnableExperimentalRTX20=1`, reports FG-208 and displays **RESTART REQUIRED**. Save and restart RDR2 once; the next launch applies the existing compatibility route from the beginning, including its instance/device hooks. There is no manual INI edit. The running provider is never switched after those hooks have already been chosen.

`AutoEnableRTX20=1` is the default, including when this new key is absent in an older INI. The automatic target is GeForce RTX 2060/2070/2080, including their Ti/SUPER/mobile variants. To keep the automatic opt-in disabled, set both `AutoEnableRTX20=0` and `EnableExperimentalRTX20=0` with the game closed. Existing manual opt-ins, XeSS/Off selections and other GPUs are not rewritten. GTX 16 is not treated as RTX 20 despite sharing the Turing architecture. Professional RTX 2000 Ada and the Ampere-based RTX 2050 are excluded from this Turing-specific automatic route.

Only the target opt-in key is written; other settings/sections are retained. The value is read back before claiming success. If the INI cannot be written, the menu reports the failed save and the manual fallback instead of claiming the change was applied. If the actual provider initialization subsequently fails, the independent menu and native rendering remain available.

The configuration test uses a real temporary Windows INI to check persistence, idempotence, existing preferences, hardware discrimination, automatic opt-out and write failures. Gameplay confirmation of this new automatic step is pending.

## Reproduce the checks

After obtaining the normal pinned build dependencies:

```powershell
.\Build.ps1 -ZigPath 'C:\tools\zig\zig.exe'
.\Test-Startup.ps1 -ZigPath 'C:\tools\zig\zig.exe' -PythonPath python
.\Test-AltTab.ps1 -ZigPath 'C:\tools\zig\zig.exe'
.\Test-Fixes.ps1 -ZigPath 'C:\tools\zig\zig.exe'
```

If the Git checkout includes the original release tag, append `-BaselineRef v1.0.1` to Test-Startup. That version must reproduce the missing-owner/menu route and return its expected failure without exercising its unsafe null-resolver acquisition.

The routing harness extracts the production export/device-proc/extension/acquisition functions and compiles them with a mock driver. It tests native fallback, the working native provider, reentrancy, failed creation/retry, foreign-device lookup, unmodified native extensions and exact Acquire2 argument/result forwarding without Streamline. The GPU flow test calls the production compatibility reporter and verifies that it returns with capture disabled and an error present. Menu-startup, runtime errors, owner reservations, presentation routing and swapchain locking also run.

These are isolated regressions, not gameplay on the reporting user's RTX 20 or GTX 1660 Super. Before declaring the menu fixed on that computer, install the release with the game closed, load a save, press Insert, and retain the log showing GPU detection, device ownership, swapchain registration and menu initialization. On incompatible hardware, the expected result is a usable game/menu with FG unavailable. Working RTX hardware also needs a gameplay regression check with FG active.

The other users' black-screen reports still lack logs. This release addresses verified startup defects and improves evidence collection; it does not establish a universal black-screen fix.
