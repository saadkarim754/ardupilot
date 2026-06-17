# TITU - Custom STM32F405 ArduPilot Flight Controller

A custom STM32F405-based flight controller for autonomous micro-UAV platforms, featuring dual-architecture design with integrated ESP32-S3 companion computer for edge AI and swarm communications.

**Project Repository:** [Drone Version 3 - Finalized Firmware](https://github.com/saadkarim754/drone-version-3-finalized-firmware--)

---

## Overview

TITU is a revolutionary custom flight controller designed for the **Arduino of drones** initiative—a cost-effective, fully configurable platform that enables makers to build autonomous aerial systems without proprietary lock-in. The system brings together cutting-edge embedded systems engineering with practical AI capabilities, targeting disaster assessment and autonomous swarming applications.

**Target Cost:** ~PKR 14,000 per unit (approximately $50 USD)  
**Current Status:** Hardware validated, firmware compiled, ready for flight testing

---

## Hardware Architecture

### Flight Controller Specifications

| Component | Specification | Purpose |
|-----------|---------------|---------|
| **MCU** | STM32F405RGT6 | Main flight control processor |
| **Clock** | 16 MHz external oscillator | System timing |
| **Flash** | 1 MB | Firmware storage |
| **RAM** | 192 KB | Runtime memory |
| **Board ID** | 1042 | Unique bootloader identifier |

### Sensor Suite

| Sensor | Interface | Address/Pin | Function |
|--------|-----------|-------------|----------|
| **IMU** | ICM-42688-P (SPI1) | PA4 (CS), PA5-7 (SPI) | Accelerometer + Gyroscope |
| **Barometer** | SPL06-001 (I2C1) | 0x76 | Altitude reference |
| **Compass** | QMC5883L (I2C1) | 0x0D | Heading reference |
| **Battery Monitor** | ADC (PC1) | CH11 | Voltage sensing |

### Communication Interfaces

| Port | Type | Protocol | Function |
|------|------|----------|----------|
| **USART1** | UART | SBus/CRSF | ELRS Receiver (PA9/PA10) |
| **USART3** | UART | NMEA | GPS Module (PB10/PB11) |
| **UART4** | UART | Custom | ESP32-S3 Companion (PC10/PC11) |
| **USART6** | UART | MAVLink | Telemetry (PC6/PC7) |
| **OTG1** | USB | MAVLink | Primary console (PA11/PA12) |

### Motor Control

| Channel | Timer | Pins | Max Motors |
|---------|-------|------|-----------|
| **PWM 1-4** | TIM5 | PA0-PA3 | 4x Coreless motors |
| **GPIO** | - | PB0 | Status LED |

---

## Hardware Images

### PCB Design Renditions

<table>
  <tr>
    <td align="center">
      <img src="Front-easy-eda-rendition.png" alt="TITU Front View" width="400"/>
      <br><b>Front View - Component Side</b>
    </td>
    <td align="center">
      <img src="back-easy-eda-rendition.png" alt="TITU Back View" width="400"/>
      <br><b>Back View - Trace Side</b>
    </td>
  </tr>
</table>

### Manufactured PCB

![TITU Manufactured PCB - JLCPCB](PCB-actual.png)  
*Manufactured custom flight controller PCB featuring dual-chip architecture: STM32F405 for flight control and ESP32-S3 for AI/swarming*

---

## Building & Flashing

### Prerequisites

```bash
# Install ARM embedded toolchain
sudo apt-get install gcc-arm-none-eabi binutils-arm-none-eabi

# Install OpenOCD for ST-Link
sudo apt-get install openocd

# ArduPilot environment (venv-ardupilot)
source ~/venv-ardupilot/bin/activate
```

### Build Commands

```bash
cd ~/ardupilot

# Configure for TITU board
./waf configure --board titu

# Build bootloader
./Tools/scripts/build_bootloaders.py titu

# Build main firmware
./waf copter
```

### Output Binaries

After successful build:

```
Tools/bootloaders/
  ├── titu_bl.bin          (14 KB)   - Bootloader binary
  ├── titu_bl.elf          (157 KB)  - Bootloader (debuggable)
  └── titu_bl.hex          (37 KB)   - Bootloader (hex format)

build/titu/bin/
  ├── arducopter           (1.8 MB)  - ELF executable
  ├── arducopter.bin       (964 KB)  - Firmware binary
  ├── arducopter.apj       (868 KB)  - APJ package (wireless flash)
  └── arducopter_with_bl.hex (2.7 MB) - Combined bootloader + firmware
```

### Flashing via ST-Link

#### Option 1: Combined Flash (Recommended)

```bash
openocd -f interface/stlink-v2.cfg -f target/stm32f4x.cfg \
  -c "program build/titu/bin/arducopter_with_bl.hex verify reset exit"
```

#### Option 2: Separate Bootloader + Firmware

```bash
# Flash bootloader @ 0x08000000
openocd -f interface/stlink-v2.cfg -f target/stm32f4x.cfg \
  -c "program Tools/bootloaders/titu_bl.bin 0x08000000 verify"

# Flash firmware @ 0x08010000
openocd -f interface/stlink-v2.cfg -f target/stm32f4x.cfg \
  -c "program build/titu/bin/arducopter.bin 0x08010000 verify reset exit"
```

#### Option 3: STM32CubeProgrammer (GUI)

1. Connect ST-Link to board
2. Open STM32CubeProgrammer
3. Load `build/titu/bin/arducopter_with_bl.hex`
4. Click **Download**

### ST-Link Pinout

```
ST-Link v2              TITU Board
─────────────────────────────────
GND         ────────── GND
3.3V (VCC)  ────────── 3.3V
SWDIO       ────────── PA13 (JTMS-SWDIO)
SWCLK       ────────── PA14 (JTCK-SWCLK)
```

---

## Hardware Definition File

The `hwdef.dat` file defines all hardware mappings:

```
MCU STM32F4xx STM32F405xx
FLASH_SIZE_KB 1024
FLASH_RESERVE_START_KB 64

# Storage Configuration
define HAL_STORAGE_SIZE 15360
STORAGE_FLASH_PAGE 2
include ../include/minimize_fpv_osd.inc

APJ_BOARD_ID 1042
OSCILLATOR_HZ 16000000

# Sensors
SPIDEV icm42688 SPI1 DEVID1 GYRO_CS MODE3 2*MHZ 8*MHZ
IMU Invensensev3 SPI:icm42688 ROTATION_NONE
BARO SPL06 I2C:0:0x76
BARO SPL06 I2C:0:0x77
define AP_BARO_BACKEND_DEFAULT_ENABLED 0
define AP_BARO_SPL06_ENABLED 1
define HAL_BARO_ALLOW_INIT_NO_BARO
COMPASS QMC5883L I2C:0:0x0D false ROTATION_NONE

# Communications
SERIAL_ORDER OTG1
UART_ORDER USART1 USART3 UART4 USART6

# Motor outputs
PA0 TIM5_CH1 TIM5 PWM(1) GPIO(50)
PA1 TIM5_CH2 TIM5 PWM(2) GPIO(51)
PA2 TIM5_CH3 TIM5 PWM(3) GPIO(52)
PA3 TIM5_CH4 TIM5 PWM(4) GPIO(53)
```

---

## Companion Computer: ESP32-S3

The TITU board features a dedicated **ESP32-S3-N16-R8** companion computer connected via UART4:

- **Edge AI:** Runs fire detection and object recognition models onboard
- **Swarm Communications:** Coordinates multi-drone missions
- **Custom Logic:** Full ESP-IDF firmware support for user applications

**Companion Firmware Repository:**  
[saadkarim754/drone-version-3-finalized-firmware](https://github.com/saadkarim754/drone-version-3-finalized-firmware--)

### UART4 Protocol

The STM32F405 and ESP32-S3 communicate via UART4 at configurable baudrate:

```c
// STM32F405 UART4 Configuration
SERIAL3 = ESP32-S3 (UART4)
SERIAL3_PROTOCOL = Custom (or MAVLink pass-through)
SERIAL3_BAUD = 115200
```

Example communication flow:
```
STM32F405 → UART4 → ESP32-S3
  (Mission data, sensor telemetry)
  
ESP32-S3 → UART4 → STM32F405
  (AI decisions, swarm commands)
```

---

## Initial Parameter Configuration

After flashing, configure these essential parameters in **Mission Planner** or **QGroundControl:**

### Vehicle Setup (Brushed Coreless Motors)
```text
FRAME_CLASS = 1 (Quad)
FRAME_TYPE = 1 (X Frame)
MOT_PWM_TYPE = 3 (Brushed Motors - Direct Drive)
RC_SPEED = 16000 (16kHz PWM frequency)
ARMING_CHECK = 0 (Optional: Disable pre-arm checks for bench testing only)
LOG_BACKEND_TYPE = 0 (Disable logging to fix pre-arm error since no SD card exists)
AHRS_ORIENTATION = 8 or 12 (Adjust based on physical IMU orientation, e.g., Roll 180 or Pitch 180)
```

### Communication (ESP32 MAVLink)
```text
SERIAL1_PROTOCOL = 2 (MAVLink v2 for ELRS)
SERIAL1_BAUD = 115
SERIAL3_PROTOCOL = 2 (MAVLink v2 for ESP32 coprocessor)
SERIAL3_BAUD = 115 (115200 bps)
```

### Power (1S LiPo)
```text
BATT_MONITOR = 4 (Analog Voltage and Current)
BATT_VOLT_PIN = 11
BATT_VOLT_MULT = 10.0 (Calibrate to exact 1S voltage)
BATT_ARM_VOLT = 3.5 (Minimum arming voltage for 1S)
BATT_LOW_VOLT = 3.4
BATT_CRT_VOLT = 3.3
```

### Sensors & Calibration
```text
INS_ACCEL_ID = 0x42688000  (ICM-42688 SPI)
BARO_EXT_BUS = 0           (SPL06 I2C:0)
COMPASS_EXTERNAL = 1       (QMC5883L I2C:0)
```
**Note on Compass Calibration:** Set the **Fitness** level to **Relaxed** in the Mission Planner calibration screen, and ensure the drone is rotated across all 3 axes (Pitch, Roll, Yaw) to ensure the calibration completes successfully.

---

## Testing & Validation

### Pre-Flight Checks

1. **Sensor Verification**
   ```bash
   # Connect via USB/MAVLink
   # In QGroundControl: Analyze → MAVLink Inspector
   # Monitor: ACCEL, GYRO, BARO, COMPASS_RAW
   ```

2. **IMU Calibration**
   - Vehicle Setup → Accelerometer Calibration
   - Place board level on flat surface
   - Click "Calibrate"

3. **Compass Calibration**
   - Vehicle Setup → Compass → Calibrate
   - Rotate board through all axes slowly

4. **Motor Testing**
   - Motor Test → select Motor 1, 2, 3, 4
   - Verify correct rotation direction
   - Check for vibration/noise

### Flight Modes

Verified working:
- ✅ Stabilize
- ✅ Acro
- ✅ Alt Hold
- ✅ Loiter
- ✅ RTL
- ✅ Auto

---

## File Structure

```
libraries/AP_HAL_ChibiOS/hwdef/titu/
├── hwdef.dat          Main hardware definition
├── hwdef-bl.dat       Bootloader definition
└── README.md          This file
```

---

## Specifications Summary

| Specification | Value |
|---------------|-------|
| **MCU** | STM32F405RGT6 |
| **Clock** | 16 MHz External |
| **Flash** | 1 MB (1 KB bootloader offset) |
| **RAM** | 192 KB |
| **Bootloader Size** | 64 KB (0x08000000–0x0800FFFF) |
| **Firmware Offset** | 0x08010000 |
| **Firmware Max Size** | 940 KB |
| **UART Ports** | 4 (USART1, USART3, UART4, USART6) |
| **SPI Buses** | 1 (SPI1 for IMU) |
| **I2C Buses** | 1 (I2C1 for Sensors) |
| **PWM Outputs** | 4 (TIM5) |
| **Board ID** | 1042 |
| **USB Interface** | Full-speed USB OTG (OTG1) |
| **Battery Monitor** | ADC (12-bit) |

---

## Development & Contributing

This is part of the **Disaster Assessment Drone Swarm Project**. Contributions are welcome!

### To Build Locally

```bash
git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git
cd ardupilot
./waf configure --board titu
./waf copter
```

### To Flash Your Board

See [Flashing via ST-Link](#flashing-via-st-link) section above.

### Troubleshooting

| Issue | Solution |
|-------|----------|
| Build fails: Missing MAVLink headers | Run `git submodule update --init --recursive` |
| openocd: ST-Link not detected | Check USB cable, verify ST-Link drivers |
| Flash verification fails | Try with `--verify` flag separately |
| Sensors not detected | Verify I2C/SPI bus configuration in QGroundControl |
| Mission Planner won't connect (LED blinks rapidly) | Board is stuck in bootloader; ensure `FLASH_RESERVE_START_KB 64` is set in `hwdef.dat` and firmware is reflashed |
| Mission Planner connects but IMU horizon is frozen and "Config Error: Baro: unable to initialise driver" is printed | The `minimize_fpv_osd.inc` script strips unused barometers, causing the SPL06 to be disabled. Add `define AP_BARO_SPL06_ENABLED 1` and `define HAL_BARO_ALLOW_INIT_NO_BARO` (no trailing `1`) to `hwdef.dat` so ArduPilot can initialize the Baro or bypass it safely without panicking. |
| Pre-arm: Logging Failed | The board has no SD card or flash chip for flight logs. Set parameter `LOG_BACKEND_TYPE` to `0` (None) in Mission Planner to disable blackbox logging. This does NOT affect calibration saves. |
| HUD / Horizon is inverted or moves the wrong way | The IMU's physical orientation on the PCB doesn't match the software default. Change the `AHRS_ORIENTATION` parameter in Mission Planner (e.g., try `8` for Roll 180 or `12` for Pitch 180) until the 3D model moves correctly. |

### 4. ESP32-Camera (OV2640) Integration and Heating Issue
**Symptom:** Camera module gets excessively hot and fails to communicate with the ESP32 coprocessor.

**Diagnostic Steps:**
Before modifying any hardware, perform these multimeter checks to isolate the actual cause of the massive current draw (which is typically a physical short or mis-insertion, not just logic-level leakage):
1. **Identify the Heat Source:** Determine exactly what is getting hot — the camera sensor IC itself, the LDOs (U6/U7), or a nearby capacitor. 
2. **Resistance to GND (Power Off):** Measure resistance from the `2V8C` and `1V5C` nets to ground. A near-0Ω reading indicates a genuine dead short, which is a common cause of unexpected heat.
3. **Voltage Sag (Power On):** Measure the actual voltage on `2V8C` and `1V5C` with the camera connected. If a rail sags significantly under load, it confirms excess current draw on that specific rail.
4. **Current Draw:** Measure the total current from the TPS regulator (`3v6_tps_output`) with the camera connected vs. disconnected. This isolates how much power the camera subsystem is actually sinking.
5. **Verify FPC Insertion & Pinout:** Check if the 24-pin FPC cable might be inserted upside-down. If reversed, the 1.5V rail (Pin 10) shorts to the camera's GND (Pin 15), which will cause severe heating. Also verify that the specific camera module you purchased matches the standard 24-pin FPC pinout (especially the locations of GND, AVDD, and DVDD).

*(Note: While there is a known logic-level mismatch between the ESP32's 3.3V outputs and the OV2640's 2.8V IO, the resulting diode leakage current is typically in the low milliamps. This causes minor power waste, but not the multi-watt dissipation required to make the sensor physically hot to the touch. Do not replace the 2.8V LDO with a 3.3V one, as this would push the OV2640's `DOVDD` and `AVDD` rails above their absolute maximum rated 3.0V.)*

---

## Related Projects

- **[Companion ESP32-S3 Firmware](https://github.com/saadkarim754/drone-version-3-finalized-firmware--)** - AI & Swarm Communications
- **[ArduPilot Main Repository](https://github.com/ArduPilot/ardupilot)** - Core flight control firmware

---

## License

This hardware definition is part of the ArduPilot project and follows the same licensing terms.

---

## Contact & Support

**Project Supervisor:** Dr. Waqas Ahmad (waqas@pieas.edu.pk)  
**Maintainer:** Saad Karim (saadkarim754)

For issues, questions, or contributions:
- Open an issue on GitHub
- Contact the project supervisor

---

## Acknowledgments

- **ArduPilot Foundation** - Flight control framework
- **JLCPCB** - PCB manufacturing
- **Pixhawk Community** - Hardware design standards
- **STMicroelectronics** - STM32F405 MCU

---

*Last Updated: April 4, 2026*  
*Status: Flight-Ready Beta*
