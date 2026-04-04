# Custom Board Ports

Custom flight controller board definitions for ArduPilot, featuring innovative designs for autonomous systems and disaster assessment applications.

---

## TITU - STM32F405 Custom Flight Controller

A revolutionary custom STM32F405-based flight controller for autonomous micro-UAV platforms with integrated ESP32-S3 companion computer.

### Key Features
- **MCU:** STM32F405RGT6 @ 16MHz
- **Sensors:** ICM-42688-P IMU, SPL06-001 Baro, QMC5883L Compass
- **Companion:** ESP32-S3-N16-R8 via UART4
- **Communications:** 4x UARTs (ELRS, GPS, Telemetry, ESP32), USB OTG
- **Actuation:** 4x PWM motor outputs (TIM5)
- **Status:** ✅ Firmware compiled, hardware validated, ready for flight testing

### Quick Links
- 📋 **[Complete Documentation](libraries/AP_HAL_ChibiOS/hwdef/titu/README.md)**
- 🔧 **[Hardware Definition](libraries/AP_HAL_ChibiOS/hwdef/titu/hwdef.dat)**
- 🧬 **[Bootloader Definition](libraries/AP_HAL_ChibiOS/hwdef/titu/hwdef-bl.dat)**
- 🖼️ **[PCB Images](libraries/AP_HAL_ChibiOS/hwdef/titu/)**

### Build Instructions

```bash
cd ~/ardupilot

# Configure for TITU board
./waf configure --board titu

# Build bootloader
./Tools/scripts/build_bootloaders.py titu

# Build main firmware
./waf copter
```

### Flashing

```bash
# Combined flash (bootloader + firmware)
openocd -f interface/stlink-v2.cfg -f target/stm32f4x.cfg \
  -c "program build/titu/bin/arducopter_with_bl.hex verify reset exit"
```

### Related Projects
- **[Companion ESP32-S3 Firmware](https://github.com/saadkarim754/drone-version-3-finalized-firmware--)** - AI & Swarm Communications
- **[Disaster Assessment Drone Swarm](https://github.com/saadkarim754)** - Project Repository

### Project Context

Part of the **Disaster Assessment Drone Swarm** initiative—developing cost-effective autonomous aerial systems for disaster zones. The TITU board exemplifies the "Arduino of drones" philosophy: open-source, modular, and accessible to makers worldwide.

**Target Cost:** ~PKR 14,000 per unit (approximately $50 USD)  
**Supervisor:** Dr. Waqas Ahmad (waqas@pieas.edu.pk)

---

## Contributing Custom Boards

To add your own custom board port to this fork:

1. Create a new folder: `libraries/AP_HAL_ChibiOS/hwdef/YOUR_BOARD_NAME/`
2. Add `hwdef.dat` (main definition)
3. Add `hwdef-bl.dat` (bootloader definition)
4. Add `README.md` with build/flash instructions
5. Update this file with a link to your board

---

## Support & Documentation

For detailed information about each board, see the individual README files in their respective folders.

For general ArduPilot documentation, visit [ardupilot.org](https://ardupilot.org)
