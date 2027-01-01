<p align="center">
  <img src="assets/rain_window.gif" width="49.2%" alt="rain_alley.gif"/> <img src="assets/terminal.svg" width="49.2%" alt="bash — sagah123"/>
</p>

<p align="center">
  <a href="https://github.com/Sagah123?tab=repositories" title="Repositories"><img src="assets/btn_repos.svg" height="38" alt="Repositories"/></a>
  <a href="https://github.com/pulls?q=is%3Apr+author%3ASagah123+org%3AHyperloop-UPV" title="Hyperloop-UPV PRs"><img src="assets/btn_prs.svg" height="38" alt="ST-LIB PRs"/></a>
  <a href="https://t.me/sagah1" title="Telegram @sagah1"><img src="assets/btn_telegram.svg" height="38" alt="Telegram // @sagah1"/></a>
</p>

<p align="center">
  <a href="https://github.com/Hyperloop-UPV/ST-LIB/pull/694" title="ST-LIB #694 &amp; #701 — ADJv3 Protections"><img src="assets/card_stlib_protections.svg" width="49.2%" alt="ST-LIB // ADJv3 PROTECTIONS (#694 · #701)"/></a> <a href="https://github.com/Hyperloop-UPV/ST-LIB/pull/697" title="ST-LIB #697 — ADJv3 Packets &amp; Orders"><img src="assets/card_stlib_packets.svg" width="49.2%" alt="ST-LIB // PACKETS &amp; ORDERS (#697)"/></a>
</p>

<p align="center">
  <a href="https://github.com/Hyperloop-UPV/Hyper-fw-cli/pull/1" title="Hyper-fw-cli #1 &amp; ST-LIB #689 — Merged Upstream"><img src="assets/card_merged_work.svg" width="49.2%" alt="MERGED // CLI &amp; HARDWARE"/></a> <a href="https://github.com/Sagah123?tab=repositories" title="Open-Source Repositories"><img src="assets/card_projects.svg" width="49.2%" alt="PROJECTS // SHIPPED &amp; NEXT"/></a>
</p>

<p align="center">
  <img src="assets/tools_grid.svg" width="100%" alt="TOOLS // ENVIRONMENT"/>
</p>

<p align="center">
  <img src="assets/wakatime_clock.svg" width="49.2%" alt="wakatime // daily_clock"/> <img src="assets/commit_signal.svg" width="49.2%" alt="signal_monitor // commits"/>
</p>

<p align="center">
  <a href="https://www.youtube.com/watch?v=HKmYRsnMsOk&list=RDHKmYRsnMsOk" title="Ashes to Ashes to Ashes // Chris Christodoulou"><img src="assets/audio_player.svg" width="100%" alt="audio_player.exe"/></a>
</p>

<details>
<summary>PR Index &amp; Engineering Links (Quick Reference)</summary>

#### Hyperloop UPV — Embedded Firmware &amp; Tooling

| Target | Status | Scope |
| :--- | :---: | :--- |
| [Hyperloop-UPV/ST-LIB#697](https://github.com/Hyperloop-UPV/ST-LIB/pull/697) | `OPEN` | ADJv3 Packets &amp; Orders rewrite — composition, zero-heap, zero-vtable, LwIP TCP/UDP framing &amp; ABI spec |
| [Hyperloop-UPV/ST-LIB#694](https://github.com/Hyperloop-UPV/ST-LIB/pull/694) | `OPEN` | ADJv3 Protections — bit-packed 13b/3b wire protocol, raw LwIP `tcp_pcb` transport, RTC sync, GTest + ASan/UBSan |
| [Hyperloop-UPV/ST-LIB#701](https://github.com/Hyperloop-UPV/ST-LIB/pull/701) | `OPEN` | Split protection buffer into urgent/normal fault queues and remove overwrites |
| [Hyperloop-UPV/ST-LIB#689](https://github.com/Hyperloop-UPV/ST-LIB/pull/689) | `MERGED` | STM32H7 PWM duty cycle preservation on init (`TIMx->CCRx` compile-time `if constexpr` channel reader) |
| [Hyperloop-UPV/ST-LIB#692](https://github.com/Hyperloop-UPV/ST-LIB/pull/692) | `MERGED` | ADJv3 Protections integration (foundation branch merge) |
| [Hyperloop-UPV/ST-LIB#693](https://github.com/Hyperloop-UPV/ST-LIB/pull/693) | `MERGED` | ADJv3 Protections integration (follow-up branch merge) |
| [Hyperloop-UPV/Hyper-fw-cli#1](https://github.com/Hyperloop-UPV/Hyper-fw-cli/pull/1) | `MERGED` | `hyper clean` CLI command (Odin v0.3.0) — arena `temp_allocator` + STM32CubeH7 `git sparse-checkout` |

#### Personal Systems &amp; Tooling Repositories

- [Sagah123/Chip-8-emulator](https://github.com/Sagah123/Chip-8-emulator) — C++20 / SDL3 / CMake CHIP-8 virtual machine
- [Sagah123/dota2-auto-accept](https://github.com/Sagah123/dota2-auto-accept) — Win32 GDI ROI detector + C++20 CI
- **WireSpec** *(building)* — TOML &rarr; C++20 zero-allocation binary parser + Lua Wireshark dissector verified against `tshark` under ASan/UBSan CI

</details>
