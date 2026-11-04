# Changelog

## 1.0.2

- Keep device ownership, swapchain registration and the menu available when FG initialization fails.
- Forward native image acquisition safely without a Streamline resolver and retire unavailable-provider resource/extension transforms.
- Replace blocking compatibility dialogs/process termination with FG-207 in the menu and log.
- Check/log the actual Vulkan GPU and add basic Windows/device/provider startup evidence.
- Automatically save the GeForce RTX2060/2070/2080 compatibility opt-in and show RESTART REQUIRED / FG-208; one game restart applies it. Add AutoEnableRTX20=0 opt-out.
- Preserve other user settings and detect failed INI saves; retain the existing experimental RTX20 route and Vulkan game renderer.
- Add production-routing and real-Windows-INI regressions.

## 1.0.1

- Preserve host raw input and release messages, avoid menu mouse-capture ownership changes and clear overlay input on close.
- Suspend XeSS on focus loss and resume only with fresh matching frame inputs.
- Accept valid copy-source depth/motion layouts without relaxing native shader-tag requirements.
- Safely bind a unique current DLSS snapshot recorded before the next output-image acquire.
- Preserve asynchronous output FPS measurements and validate XeSS queries independently of latency status.
- Apply and save each multiplier change once; clarify the menu's restart/provider controls.
- Add bounded diagnostics and focused regressions for focus, input, frame association and recovery.
- Retain the complete clean installer and the verified 1.0 runtime DLL family.

## 1.0

- Added clickable YouTube and GitHub footer links.
- Assembled the complete clean installation bundle with the matching runtimes and official ASI loader.

- Redesigned the native RDR2 menu with a dark theme, warm red accents, live metrics and three control tabs.
- Added the kunSurenioRBG signature to the window title and footer.
- Selected the CUDA-backed NVIDIA identity when duplicate DXGI entries are present.
- Prevented repeated XeSS multiplier requests from resetting pacing history.
- Anchored XeSS 2x deadlines to the matching first generated submission.
- Preserved the native Vulkan DLSS-G route and existing XeSS interoperability.
- Unified project labels, documentation, package names and release metadata in English.
