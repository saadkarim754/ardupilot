# Titu Flight Controller — Setup & Configuration Guide

## 1. Board Overview

| Spec | Value |
|---|---|
| **MCU** | STM32F405RGT6 (1MB Flash, 192KB RAM) |
| **Frame** | Quad X, 75mm props, 8520 brushed motors |
| **AUW** | ~70g |
| **Battery** | 1S LiPo |
| **IMU** | ICM-42688-P (SPI1) |
| **Barometer** | SPL06 (I2C1 @ 0x76) |
| **Compass** | QMC5883L (I2C1 @ 0x0D) |
| **GPS** | Beitian BE-122 GNSS (USART3) |
| **Companion** | ESP32-S3 (UART4, MAVLink v2) |
| **Board ID** | 1042 |

---

## 2. Firmware Build

```sh
cd ardupilot
./waf configure --board titu
./waf copter
```

**Build Summary:**
* Total Flash Used: ~963 KB
* Free Flash: ~44 KB
* Maximum: 1024 KB (STM32F405)

---

## 3. Netlist vs `hwdef.dat` Validation

All pins validated against the EasyEDA schematic:

| Peripheral | STM32 Pins | Net Names | hwdef Mapping | Status |
|---|---|---|---|---|
| **USART1** | PA9 / PA10 | ELRS-TX1 / ELRS-RX1 | SERIAL1 | ✅ |
| **USART3** | PB10 / PB11 | GPS-TX3 / GPS-RX3 | SERIAL2 | ✅ |
| **UART4** | PC10 / PC11 | esp-stm-TX / esp-stm-RX | SERIAL3 | ✅ |
| **USART6** | PC6 / PC7 | OTF-TX6 / OTF-RX6 | SERIAL4 | ✅ |
| **SPI1 (IMU)** | PA4-PA7 | GYRO_CS / SCK / SDO / SDA | ICM42688P | ✅ |
| **IMU INT** | PC4 | GYRO_INIT | GYRO_EXTI | ✅ |
| **I2C1** | PB6 / PB7 | SCL1 / SDA1 | Baro + Compass | ✅ |
| **ADC** | PC1 | ADC_VBAT | BATT_VOLTAGE_SENS | ✅ |
| **LED** | PB0 | Status-LED | LED_STATUS | ✅ |
| **Motors** | PA0-PA3 | Motor PWM | TIM5 CH1-CH4 | ✅ |

---

## 4. Serial Port Mapping

```
SERIAL_ORDER OTG1 USART1 USART3 UART4 USART6
```

| SERIAL# | UART | Function | Protocol | Baud |
|---|---|---|---|---|
| SERIAL0 | OTG1 (USB) | Console/MAVLink | 2 | 115200 |
| SERIAL1 | USART1 | ELRS Receiver | 23 (RCIN) | 420000 |
| SERIAL2 | USART3 | GPS (BE-122) | 5 (GPS) | 115200 |
| SERIAL3 | UART4 | ESP32-S3 MAVLink | 2 (MAVLink2) | 115200 |
| SERIAL4 | USART6 | Telemetry (OTF) | — | — |

---

## 5. GPS Wiring (Beitian BE-122 → J13 Connector)

**Cross-connect TX↔RX** (standard UART):

| BE-122 Pad | Wire Color | PCB Pad (J13) |
|---|---|---|
| **R** (RX) | White (TX) | GPS-TX3 (pin 25) |
| **T** (TX) | Yellow (RX) | GPS-RX3 (pin 23) |
| **V** (VCC) | Red | 3V6_TPS_OUTPUT |
| **G** (GND) | Black | GND |

---

## 6. IMU Orientation

The ICM-42688-P chip faces **right** relative to the drone's forward direction.

| Parameter | Value | Reason |
|---|---|---|
| IMU Rotation (hwdef) | `ROTATION_YAW_270` | Corrects chip-to-vehicle axis mapping |
| `AHRS_ORIENTATION` | `6` (Yaw270) | Matches physical mounting |

**Verified behavior:**
- ✅ Nose up → pitch positive
- ✅ Right side down → roll positive
- ✅ Clockwise rotation (top view) → heading increases

---

## 7. Motor Output Remapping

Due to board orientation, physical output pins are remapped to correct motor positions:

| Parameter | Value | Meaning |
|---|---|---|
| `SERVO1_FUNCTION` | 34 | Physical pin 1 → Motor 2 |
| `SERVO2_FUNCTION` | 36 | Physical pin 2 → Motor 4 |
| `SERVO3_FUNCTION` | 33 | Physical pin 3 → Motor 1 |
| `SERVO4_FUNCTION` | 35 | Physical pin 4 → Motor 3 |

---

## 8. Complete Parameter Reference

All parameters changed from ArduPilot defaults. These are baked into `defaults.parm` in the firmware build.

### 8.1 Frame & Motors (Brushed)

| Parameter | Value | Notes |
|---|---|---|
| `FRAME_CLASS` | 1 | Quad |
| `FRAME_TYPE` | 1 | X |
| `MOT_PWM_TYPE` | 3 | Brushed direct drive (MOSFET) |
| `RC_SPEED` | 16000 | 16kHz PWM for brushed motors |
| `MOT_THST_EXPO` | 0.60 | Brushed motor thrust curve |
| `MOT_SPIN_ARM` | 0.10 | 10% idle when armed |
| `MOT_SPIN_MIN` | 0.15 | 15% minimum flight throttle |

### 8.2 PID Tuning (Conservative for 70g micro)

| Parameter | Default | Titu Value |
|---|---|---|
| `ATC_ANG_PIT_P` | 4.5 | **3.5** |
| `ATC_ANG_RLL_P` | 4.5 | **3.5** |
| `ATC_RAT_PIT_P` | 0.135 | **0.08** |
| `ATC_RAT_PIT_I` | 0.135 | **0.08** |
| `ATC_RAT_PIT_D` | 0.0036 | **0.001** |
| `ATC_RAT_RLL_P` | 0.135 | **0.08** |
| `ATC_RAT_RLL_I` | 0.135 | **0.08** |
| `ATC_RAT_RLL_D` | 0.0036 | **0.001** |
| `ATC_RAT_YAW_P` | 0.18 | **0.12** |
| `ATC_RAT_YAW_I` | 0.018 | **0.012** |
| `INS_GYRO_FILTER` | 20 | **40** |

> These are intentionally conservative (slightly sluggish) to avoid oscillation on first flight. Use AutoTune in a safe area to optimize.

### 8.3 Battery (1S LiPo)

| Parameter | Value | Notes |
|---|---|---|
| `BATT_MONITOR` | 4 | Analog voltage + current |
| `BATT_VOLT_PIN` | 11 | PC1 / ADC CH11 |
| `BATT_VOLT_MULT` | 10.0 | Calibrate with multimeter |
| `BATT_ARM_VOLT` | 3.5 | Won't arm below 3.5V |
| `BATT_LOW_VOLT` | 3.4 | Low battery warning |
| `BATT_CRT_VOLT` | 3.3 | Critical battery failsafe |

### 8.4 Safety & Companion Computer Overrides

| Parameter | Value | Reason |
|---|---|---|
| `LOG_BACKEND_TYPE` | 0 | No SD card — disables "Logging Failed" pre-arm |
| `FS_THR_ENABLE` | 0 | No RC receiver — disables throttle failsafe |
| `ARMING_CHECK` | — | Uncheck "RC" in Mission Planner arming checklist |

### 8.5 Compass Calibration Notes

- Set **Fitness** to **Relaxed** in the calibration GUI
- Rotate on **all 3 axes** (pitch, roll, yaw) until bar reaches 100%
- Do this outdoors, away from metal objects

---

## 9. First Flight Checklist

1. ☐ Flash firmware with correct `hwdef.dat` (includes `ROTATION_YAW_270`)
2. ☐ Connect via Mission Planner, verify `defaults.parm` loaded
3. ☐ Redo **accelerometer calibration** (6-position)
4. ☐ Redo **level calibration** (drone flat on surface)
5. ☐ Redo **compass calibration** (relaxed fitness, all 3 axes)
6. ☐ Verify HUD: nose up = pitch+, right down = roll+, CW = heading+
7. ☐ Motor test: verify correct spin direction and motor mapping
8. ☐ GPS lock: confirm BE-122 gets 3D fix (may take 27s cold start)
9. ☐ Set flight mode to **Stabilize** for first flight
10. ☐ Hover test at ~30cm, check for oscillations
11. ☐ If stable, run **AutoTune** in a safe open area
