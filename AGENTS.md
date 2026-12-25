# AGENTS.md

## Project Overview
- **Topic**: Digital FIR filter design & Hardware-in-the-Loop (HIL) verification on `STM32F411CEU6` (Black Pill, Cortex-M4F) + MATLAB R2025a.
- **Filter Spec**: 50th-order (51-tap) Hamming low-pass FIR, `fs = 8000 Hz`, `fc = 1000 Hz`, 12-bit simulated ADC (`0..4095`, `Vref = 3.3 V`).

## Key Repository Paths
- `TONG_HOP_BAN_CHAT_VA_THUC_HANH_STM32_FIR.md` — Primary unified guide (theory, hardware wiring, real-sample trace, MATLAB steps, Q&A; legacy `.md` docs moved to `archive/`).
- `TTVT/Matlab/Thongtinvotuyen.m` — Designs FIR, simulates noisy ADC signal, exports `simulation_output/simulation_results.mat` and `simulation_output/ket_qua_goc/{fir_coefficients.h, *.png, *.csv}`.
- `TTVT/Matlab/run_stm32_fir_usb.m` — Streams 8,000 `adcCode` samples (125 x 64-sample `'FIR1'`/`'OUT1'` binary frames, `115200` baud, scale `10000`) and computes RMS error.
- `stm32/stm32cubemx/TTVT/` — Original CubeMX/CubeIDE USB CDC project (keep intact; sync `Core/Inc/fir_coefficients.h` whenever FIR taps change).
- `KET_QUA_THUC_NGHIEM_MOI/` — Verified HIL outputs (`06_doi_chieu_MATLAB_STM32.png`, `stm32_usb_results.csv`, `so_do_noi_5_day.png`) and active UART+HSE firmware (`firmware_uart_hse/{main_uart.c, fir_coefficients.h, TTVT_UART.bin, TTVT_UART.elf}`).
- `stm32/` — Bundled ST tools: `instalcubeprog/bin/STM32_Programmer_CLI.exe` and ARM GCC 14.3 inside `STM32CubeIDE_2.2.0/`.

## Hardware, Build & Toolchain Constraints
- **Non-ASCII path**: Workspace path has spaces and Vietnamese characters. Always copy/build firmware in an ASCII temp path and link with `-fno-use-linker-plugin`.
- **FPU & Clock**: Compile with `-mcpu=cortex-m4 -mfpu=fpv4-sp-d16 -mfloat-abi=hard`. Clock PLL from external `HSE 25 MHz` (`PLLM=25, PLLN=192, PLLP=2` -> `96 MHz`; `HSI` drifts and causes UART bit-7 flips / USB errors).
- **Active Wiring (ESP32 CP2102 Bridge -> STM32 USART1)**: `EN-GND` (ESP32), `GND-GND`, `VIN-5V`, `TX0-PA9`, `RX0-PA10`. Power via ESP32 Micro-USB only; never connect STM32 USB-C simultaneously.
- **UART & Filter State**: `USART1` runs at `115200` baud (`BRR=833`, 2 TX stop bits). Reset `firHistory[51]` on `sequence == 0` so repeated runs match MATLAB's zero-initial state.
- **MATLAB R2025a Quirks**: `serialport.read()` returns a `1xN` row vector (use `reshape(..., 1, [])`, not `.'`); `table()` `'VariableNames'` requires string array `["..."]`, not `{"..."}`.

## Flashing & Verification
- **UART Flash (`BOOT0` + `NRST`)**: `STM32_Programmer_CLI.exe -c port=COMx br=115200 -e 0 1 -w TTVT_UART.bin 0x08000000 -v -s 0x08000000` (close CubeProgrammer before running MATLAB).
- **Pass Criteria**: 8,000/8,000 samples returned, 0 header/sequence errors, RMS error vs MATLAB `~2.88e-05` (`< 1e-4`).
