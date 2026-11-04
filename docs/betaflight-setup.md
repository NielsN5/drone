# Betaflight setup and calibration

Set-up of the GEPRC TAKER G435A AIO in Betaflight Configurator, in three steps: board alignment and accelerometer,
motors, receiver.

> **Safety:** keep the **props off** for every step on this page. A charged LiPo is only needed for the motor step;
> plug it in through a smoke stopper or fuse.

## Before you start

- The battery and the capacitor are soldered, and the continuity check passed (see [wiring](../electronics/wiring.md)).
- You know where the front of the drone is: the side with the `FRONT` engraving on the plates.
- The drone is connected to the laptop with a USB-C cable. A USB isolator is recommended for experimental hardware.

## 1. Board alignment and accelerometer

LiPo **unplugged**: USB power is enough, and it saves the battery.

1. Open the board alignment settings on the sensor page and click **Auto-detect board alignment**.
   Follow the instructions, so Betaflight knows how the board is turned in the frame.
2. Put the drone on a flat surface and click **Calibrate** in the accelerometer section. The calibration runs by
   itself.
3. Pick the drone up and tilt it: the 3D model on screen must move the same way. If it moves the wrong way, run the
   alignment again.

The resulting roll, pitch and yaw values depend on how your board sits in the frame: do not copy them from another
build.

## 2. Motor order and direction

LiPo **plugged in** (through the smoke stopper), USB still connected, props **off**.

1. Open the **Motors** tab. The mixer must read **Quad X**, and the drone must face the same way as the diagram.
2. The ESC protocol should be **DShot600**; it is normally preset.
3. Click **Reorder motors**. One motor twitches at a time: click the position in the diagram where that motor sits.
   This maps the arbitrary pad numbers to the real positions.
4. Click **Motor direction**. Select one motor, spin it very gently and check which way it turns: touch the bell
   **very lightly** or hold a strip of paper against it. Set **Normal** or **Reverse** until every motor turns as
   the arrows in the diagram show.
5. Read the safety notice, tick "I understand the risks" and check each motor once more with the sliders at low
   throttle.

**Props:** fit them only after the whole set-up is done. This frame uses CW props on the front-left and
rear-right motors and CCW props on the other two; check them against the direction arrows in the Motors tab before
the first flight.

## 3. Receiver

LiPo **unplugged** again.

1. **Ports** tab: the EP2 is soldered to UART2, so switch on **Serial RX** for **UART2**. Leave MSP on the USB port
   untouched. Save.
2. **Receiver** tab: receiver mode **Serial (via UART)**, serial receiver provider **CRSF**. Save.
3. Bind the EP2 to your radio. Binding depends on the radio; follow the ExpressLRS documentation for it.
4. With the radio on, the channel bars in the Receiver tab must follow the sticks.

## Checklist before the first flight

- [ ] 3D model follows the drone in every direction
- [ ] All four motors in the right position and turning the right way
- [ ] Receiver channels follow the sticks
- [ ] Props fitted the right way round, CW and CCW in the right places
- [ ] Battery strapped to the top plate, wires clear of the props
