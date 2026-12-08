| SDP810 module | XGZP6899D module | Blank module | Assembled boards |
|:---:|:---:|:---:|:---:|
| <img src="images/render-sdp810.png" /> | <img src="images/render-xgzp6899d.png" /> | <img src="images/render-blank-module.png" /> | <img src="images/photo-assembled.jpg" /> |

# esphome-pressure
Purchase via <a href="https://tinkertown.ca/products/esphome-pressure">my online store</a>.

This is a custom device for reading differential pressure. The most useful example I can think of is monitoring your pressure
drop across your air filter. This is a great way to know when to change your filter.

It is based on an ESP32-C3-MINI, which has native USB-C for flashing.

The pressure sensor sits on a plug-in [sensor module](#sensor-modules), so the main board stays the same whichever sensor you use.
The current module (`hybrid`) takes either sensor below. Fit one, never both: the footprints overlap.

| Sensor | ESPHome platform | I²C address | Notes |
|--------|------------------|-------------|-------|
| XGZP6899D (current, part numbers `XGZP6899DC...`) | [`xgzp68xx`](https://esphome.io/components/sensor/xgzp68xx/) with `variant: xgzp6899dc` | 0x58 | What you get if you buy one now. Range set by part number; I use +/- 0.5kPa (about 2"). Set `pressure_min`/`pressure_max` to the rated range in Pa. Accuracy +/- 2%. Also reports temperature. Needs ESPHome 2026.11.0 or later. |
| XGZP6899D (older) | [`xgzp68xx`](https://esphome.io/components/sensor/xgzp68xx/) | 0x6D | Fitted on earlier boards. Same package and range options, different I²C interface. Set `k_value` to match the range (8192 for +/- 0.5kPa). Also reports temperature. |
| Sensirion SDP810 | [`sdp3x`](https://esphome.io/components/sensor/sdp3x/) | 0x25 | Comes in 125Pa and 500Pa ranges. Use the SDP810 (tube ports), not the SDP811 (address 0x26). Better accuracy and lower offset than the XGZP. Screws down to the main board. Also reports temperature. |

CFSensor sells both XGZP versions under the same XGZP6899D name, so check the part number or the I²C scan in the boot log (`scan: true` is on in the sample config): 0x58 is the current part, 0x6D the older one.

Most HVAC systems are designed to have a pressure drop of 0.1" (0.025kPa), so either range is plenty.

## Temperature Sensors
A pluggable 3-pin terminal (3V3, DATA, GND) on GPIO10 supports Dallas 1-wire temperature sensors. The temperature sensor is optional, and the device will work without it. If you are using a Dallas DS18B20 sensor, I strongly recommend using Digikey, Mouser or Adafruit to avoid obtaining [counterfeit sensors](https://github.com/cpetrich/counterfeit_DS18B20/tree/master). Since these sensors use a 1-wire bus, and each have a unique ID, you can have as many sensors as you want using the single connection.

You will need to find out your sensor ID's as per the [esphome documentation](https://esphome.io/components/one_wire#one-wire).

## Damage
XGZP6899D specifications:

- Up to 5X rated pressure is unlikely to cause issues
- Between 5X-10X rated pressure, the sensor might gain a permanent 'offset'
- Above 10X it is likely to burst and/or be permanently damaged

The SDP810 is rated for 1 bar overpressure and 5 bar burst ([Sensirion datasheet](pcb/Sensirion_Differential_Pressure_Datasheet_SDP8xx_Digital.pdf)), far beyond anything an HVAC system will produce.

## Power Supply
- USB-C
- AC - 24VAC maximum. (common voltage used in HVAC system)
- DC - 9-30VDC. A 12V or 24V DC wall wart should be fine.

The screw terminal input has a polyfuse (140mA hold / 340mA trip) to protect your HVAC system. The USB-C port is unfused and should be protected by the upstream device.

## Flashing / Programming
The USB-C port can be used to program. The first time, the reset button must be held. After this, all subsequent programming does not require access to the button.

## Enclosure
The PCB fits inside a [Hammond 1593V](https://www.hammfg.com/part/1593V) case (any colour), mounted with #4 x 1/4" self-tapping screws (Hammond 1593ATS50). The sensor module plugs into the SFP connector inside the case.
Faceplates for the end panels are in [enclosure/](enclosure/). You can fab them as PCBs, or use the outlines to cut (CNC/laser) or 3D-print them.
The power-end panel is always needed. The sensor-end panel is for the XGZP6899D module, whose barbs come out the end.
The SDP810's barbs point up and are taller than the case, so an SDP810 build needs two ~6mm holes in the lid (printable drill template: [enclosure/lid-sdp810/lid-sdp810.pdf](enclosure/lid-sdp810/lid-sdp810.pdf)) and uses the stock blank panel on the sensor end.
Assembly order: plug in the module, fit both panels onto the board, then lower the whole stack into the base. You can superglue some magnets in the case to have it stick to your HVAC system.

### Setup guide
1. While holding the button, plug in the USB-C cable to your computer. This will put the device into programming mode. Holding the button
is only required the first time you flash the firmware, or if you really mess something up. Future updates can be done over WiFi, or without
needing to push the button.
2. Flash esphome using the sample [esphome.yaml](esphome.yaml) file. Keep the sensor block that matches your sensor (current XGZP6899D, older XGZP6899D, or SDP810) and delete the others.
You will need to change the wifi settings to match your network and set an API encryption key. You can use
a [secrets.yaml](https://esphome.io/guides/faq.html) file to keep these out of the main file, or you can hardcode them into
the main file.
3. Power-cycle the device, and you should be able to see the device shortly in Home Assistant.
4. With both ports **unconnected**, make a note of the value of the sensor.
5. For example, if your sensor is reading -40Pa when the ports are disconnected, you can set the offset to 40 to zero out the sensor in the esphome.yaml file. eg.
```
sensor:
  - platform: xgzp68xx
    variant: xgzp6899dc   # older 0x6D parts: k_value: 8192 instead of these three lines
    pressure_min: -500
    pressure_max: 500
    temperature:
        name: "Temperature"
    pressure:
        name: "Differential Pressure"
        filters:
            - offset: 40
```
The SDP810 is factory calibrated and usually needs little or no offset, but the same `filters:` block works under `platform: sdp3x`.

6. Reprogram the device with the new offset. It should now report 0Pa when the ports are unconnected.
7. Using some tubing, connect the ports to the pressure points you wish to measure. For example, you can connect one port after the air filter, and the other to the return air duct. You can then monitor the pressure drop across the filter.

Note the XGZP6899D accuracy is +/- 2%. Both sensors are quite sensitive to pressure changes, so you may wish to use other [esphome filters](https://esphome.io/components/sensor/index.html#sensor-filters) in order to smooth out the values.

### SDP810
```
sensor:
  - platform: sdp3x
    address: 0x25        # required: the component defaults to 0x21 (SDP3x)
    name: "Differential Pressure"
    update_interval: 5s
```
The SDP810 also reports temperature, but the `sdp3x` component only exposes pressure.
See the [ESPHome sdp3x page](https://esphome.io/components/sensor/sdp3x/) for the other options (eg `measurement_mode`).

## Hose/tubing

### SDP810
Follow Sensirion's guidance: **4mm inner diameter silicone tube**, pushed onto the barbs that come out through the lid.

### XGZP6899D
The following are based on feedback from users, all on the XGZP6899D ports. If you would like to contribute something you've found to work well, please let me know via pull request, GitHub issue, or email.

| Size/Material | Sample Amazon Keywords | Comments |
|------|----------|----------|
|2mm ID, 4mm OD silicone|Pure Silicone Tubing, 2mm ID x 4mm OD High Temp Food Grade Tube Pure Silicone Hose Tube|Works well. Recommended; the sensor-end panel holes are sized for it|
|2.5mm ID, 4mm OD polyurethane|Pneumatic Tubing - Polyurethane Air Compressor Hose Pipe, Apply to Air Line Transfer (4mm OD 2.5mm ID)|Works well, a bit stiff|
|1/16" ID, 1/8" OD silicone|1/16" ID x 1/8" OD Pure Thin Silicone Tubing Food Grade Pure Silicon Tube High Temp Home Brewing Winemaking Silicone Hose Tubing, 26.25ft Length|Very tight fit, suggest other sizes|
|3mm ID, 5mm OD silicone| | Too loose! Do not use|

### Tube placement
For filter monitoring you want **static** pressure on each side of the filter: HIGH port upstream (dirty side), LOW port downstream (clean side).

![Filter tube placement](images/filter-tube-placement.svg)

- **Basic:** drill a small hole, push the tube in until it is flush with the inside of the duct wall, and seal around it with duct seal. Don't let the tube stick into the airflow; that skews the reading.
- **Better:** static pressure tips (also sold as static pressure probes). The nose is closed and points upstream; small side holes sense static pressure. These are not pitot tubes, which read total pressure.
- Keep ports away from bends, transitions and the filter face where you can. Once installed, don't move them: what matters is the change from your clean-filter baseline.

Static pressure tips are mostly sold as manometer accessories. Sample Amazon (.com/.ca) keywords:

| Keywords | Comments |
|----------|----------|
| `Fieldpiece ASP2 static pressure probes` | 2-pack, magnetic. The one linked in [#8](https://github.com/gcormier/esphome-pressure/issues/8) |
| `Dwyer A-303 static pressure tip` | Single tip, magnetic |
| `magnetic static pressure probe HVAC manometer` | Generic 2-packs, often much cheaper |

The tips' barbs are usually sized for manometer hose (around 3/16" to 1/4"), larger than the tubing recommended above, so plan on a short piece of larger tube or a barbed reducer between them.

## I²C access
The I²C bus (SDA GPIO6, SCL GPIO7, 3.3 V logic) runs to the sensor module connector J6 (SDA pin 4, SCL pin 5; see
[interface/INTERFACE.md](interface/INTERFACE.md)).

On the hybrid module, the bus is exposed on J2, a row of five SMD test pads on the bottom side, labelled in silkscreen.
The pads are small (1.8 mm diameter, 2.54 mm pitch) and are meant for pogo pins or a careful fine-tip probe, not a header.

For a real connection, J3 at the far end of the hybrid module takes a 1x4 2.54 mm right-angle pin header (hand-soldered,
not part of the JLCPCB assembly). Its pins point out past the module's far edge, so a Dupont or similar plug fits with the
module installed. Pin order is SCL, SDA, 3V3, GND (the Qwiic/STEMMA QT sequence), labelled on both sides. A cable plugged in
reversed puts 3V3 on the device's SDA and GND on its SCL; nothing is shorted. Trim the pin tails on the bottom to under 2 mm so they
clear the main board.

![Hybrid module, bottom side](images/hybrid-bottom.png)

Left to right as seen from the bottom (as in the render): GND, SDA, +3V3, SCL, GND.

## Absolute pressure
If you want an absolute pressure sensor, the XGZP6887D appears to be footprint compatible with the XGZP6899D site on the hybrid module. The code should also work on the older-style (0x6D) parts, but
you will need to set your K value according to the datasheet. A dedicated module is another option; see [Sensor modules](#sensor-modules).

Please see https://github.com/gcormier/esphome-pressure/discussions/12 for more discussion and leave a comment if you are using it successfully.

## Sensor modules
The sensor plugs in as a module that uses an SFP connector, so one main board can take different sensors.
The interface (pinout, I²C/SPI/UART, +3V3/+5V, module lengths) is specified in [interface/INTERFACE.md](interface/INTERFACE.md).
The GPIOs that used to go to the pin header now go to the module connector.

```
pcb/                  main board (the carrier)
interface/            shared SensorModule symbol, SFP footprints, INTERFACE.md
modules/hybrid/       sensor module: fits an SDP810 or an XGZP6899D on one board
modules/skeleton/     blank L42 module to start new ones from (hole grid, keepouts)
enclosure/            Hammond 1593V end-panel faceplates
```

Every project references `interface/` relatively, so nothing needs configuring in KiCad.
The main board is released with `pcb-v<N>` tags; a module with `<project>-v<N>`, eg `hybrid-v1`.
