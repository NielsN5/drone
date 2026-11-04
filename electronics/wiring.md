# Wiring

The electronics are deliberately minimal: one AIO board (flight controller and 4-in-1 ESC), one receiver, four
motors and a battery lead. Optional extras such as a buzzer, LEDs, GPS or an analog FPV video transmitter are left out.

```mermaid
flowchart LR
  LIPO["LiPo 2–4S<br/>8.4–17.4 V"] -- "XT30 lead" --> PWR
  CAP["470 µF capacitor"] --- PWR
  subgraph AIO["GEPRC TAKER G435A AIO (25.5 × 25.5 mm)"]
    PWR["BAT+ / GND pads"] --> ESC["4-in-1 ESC<br/>BB21F16G + MOSFETs"]
    PWR --> V5["5V pad"]
    FC["Flight controller<br/>STM32G473 + ICM42688P IMU"] -- "DShot600" --> ESC
  end
  ESC -- "3 phase wires each" --> MOT["Motors 1–4"]
  V5 -- "5V / GND" --> RX["Happymodel ELRS EP2"]
  FC -- "TX2 → RX" --> RX
  RX -- "TX → RX2" --> FC
  RADIO["Radio transmitter"] -. "ExpressLRS link" .-> RX
  FC -- "USB-C" --> PC["Betaflight Configurator"]
```

## The board

The AIO combines two processors on one board:

- **Flight controller:** an STM32G473 microcontroller with an ICM42688P IMU (accelerometer for linear acceleration,
  gyroscope for rotation rate), an external crystal for precise timing, USB-C and many SMD capacitors to smooth the
  supply and signal lines. It has no reset button; it resets through software.
- **ESC:** a second MCU (BB21F16G) that switches the MOSFETs carrying the heavy motor current.

It mounts on the 25.5 × 25.5 mm stack holes of the bottom plate with soft-mount grommets.

## Connections

| From | To (AIO pad) | Notes |
|---|---|---|
| Battery lead, red | BAT+ (2–4S) | XT30 lead supplied with the AIO |
| Battery lead, black | GND | |
| 470 µF capacitor | across the battery lead: + to red, − to black | filters voltage spikes from the motors; mind the polarity |
| Motor 1–4, three wires each | Motor 1–4 pads | order of the three wires does not matter; solder each motor to the closest pad group, then fix the numbering and direction in Betaflight |
| EP2 `GND` | GND | |
| EP2 `5V` | 5V | the receiver runs on 5 V, **not** on battery voltage |
| EP2 `TX` | RX2 | UART2. RX and TX are always crossed |
| EP2 `RX` | TX2 | |

The motor pads are numbered arbitrarily. Instead of crossing wires over the board, solder the nearest motor to the
nearest pads; the [Betaflight setup](../docs/betaflight-setup.md#2-motor-order-and-direction) maps every motor to its
position afterwards. Swapping any two of a motor's three wires would reverse it; in Betaflight this is done in
software instead.

## Soldering

Order: battery lead and capacitor first, then the motors, then the receiver.

1. **Pads:** heat the pad, add flux, heat again, and tin it with a little solder. Flux is what makes the solder flow;
   use fume extraction, because flux fumes increase.
2. **Iron:** 330 °C or more, tip cleaned and lightly tinned.
3. **Joint:** hold the iron on the pad, touch the solder to the pad (not the iron), and place the wire with tweezers.
   Motor wires get hot.
4. **Capacitor:** solder its legs to the battery lead, positive to red. This is fiddly: use tweezers.
5. **Motors:** the board is small (typical of a 3.5-inch AIO), so route the motor wires around it carefully and keep
   them short, so they do not stick out of the frame.
6. **Receiver:** GND, then 5V, then RX and TX crossed.
7. **Check:** no exposed wire anywhere, and a continuity test with a multimeter: **no continuity between BAT+ and
   GND**.

## First power-up

- Props **off**.
- Plug the battery in through a **smoke stopper or fuse**. Without a short, the board powers up and the motors beep:
  three beeps, a pause, three beeps and two long beeps.
- For USB connections to experimental hardware, a USB isolator protects the laptop.

Continue with the [Betaflight setup](../docs/betaflight-setup.md).
