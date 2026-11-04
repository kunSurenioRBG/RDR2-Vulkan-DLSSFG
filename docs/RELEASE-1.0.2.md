# 1.0.2 — Startup recovery and automatic RTX20 setup

When frame generation cannot initialize, RDR2 can now retain its Vulkan rendering and display the mod menu with the reason. This release also automates the RTX20 setting that users previously edited manually.

## Changes

- Register the game's owned Vulkan device and menu presentation even without an active Streamline provider. Auxiliary devices and reentrant loader calls keep native routing.
- Forward image acquisition safely when the Streamline resolver is absent. Stop applying FG extension/resource transforms after startup rejection and fall back when provider device planning/readiness fails.
- Report incompatible GPUs through **FG-207** in the menu/log, replacing the modal warning and intentional process termination.
- Record the actual Vulkan GPU, driver/API details, Windows version and key startup stages without enabling verbose diagnostics.
- With DLSS-G selected on a detected **GeForce RTX 2060/2070/2080**, save `EnableExperimentalRTX20=1` automatically and display **RESTART REQUIRED / FG-208**. Save progress and restart RDR2 once to apply it from startup. **The game stays on Vulkan.**
- Add `AutoEnableRTX20=1` as the default, including for older INIs missing the key. To opt out, set both `AutoEnableRTX20=0` and `EnableExperimentalRTX20=0` with RDR2 closed.
- Preserve existing manual opt-ins, other INI settings/sections and XeSS/Off selections. Check saved values and report write failures. GTX/other vendors/other RTX generations, RTX2050 and professional RTX2000 Ada are not automatically selected for the Turing route.

## Install or update

Download **RDR2-Vulkan-DLSSFG-v1.0.2-full.zip**, close RDR2 and back up the current mod files. Extract the contents beside `RDR2.exe`, keeping the directory structure. The package includes the loader, ASI, default INI, core, matching Streamline/XeSS runtimes and diagnostics. Keep your existing INI to preserve preferences; the new automatic setting defaults to enabled when absent. Preserve a custom ASI loader used by other mods.

Use **Vulkan** and enable the game's **DLSS**, including when choosing XeSS FG. On eligible RTX20 hardware, FG-208 means the setting is already saved: restart the game once; no manual INI edit is required. If saving the INI fails, the error details explain the manual fallback. The only text document inside the ZIP is the consolidated mandatory `licenses/NOTICES.txt`.

## Validation and limits

Users confirmed that the prior test build restored their missing menu and that the existing manual RTX20 opt-in resolved their provider error after restarting. The new automatic writer passes tests using a real Windows INI, including persistence/readback, repeated attempts, preserved settings/provider, hardware discrimination, opt-out, XeSS/Off and I/O failures. Extracted-production-function tests reproduce the old 1.0.1 routing failure and pass with the correction. Menu startup, error reporting, ownership, presentation, focus/input, XeSS pacing/lifecycle and package checks pass.

**Direct gameplay confirmation of the new automatic RTX20 step is still pending.** RTX20 FG remains experimental; this does not add native Vulkan DLSS-G support to RTX20 or DLSS support to GTX/AMD/Intel. The game renderer remains Vulkan, and the RTX20 compatibility provider uses its existing internal D3D12 interoperability route.

Other black-screen reports lack logs and are not established as fixed. Include `RDR2VulkanFG.log`, `RDR2VulkanFG.previous.log`, GPU, driver and reproduction steps in reports. No universal hardware, clean-machine or physical display-cadence guarantee is claimed. See [validation](https://github.com/kunSurenioRBG/RDR2-Vulkan-DLSSFG/blob/v1.0.2/docs/VALIDATION.md) and [startup details](https://github.com/kunSurenioRBG/RDR2-Vulkan-DLSSFG/blob/v1.0.2/docs/STARTUP-RECOVERY.md).
