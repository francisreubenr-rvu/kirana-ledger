# Building the box

The firmware has not been compiled or run on real hardware yet, so treat this as a plan to test.

## BOM (rough INR, Nov 2026, incl. GST, before shipping)

| Part | Price | Source checked |
|---|---|---|
| ESP32-S3 DevKitC-1 **N16R8** (8 MB PSRAM) | ₹620 | Robosap listing ₹619.50; other shops ₹699–839 |
| INMP441 I2S MEMS mic module | ₹150–180 | techiesms ₹150, Robokits ₹182 |
| MAX98357A I2S 3 W class-D amp | ₹134 | Hubtronics ₹134 |
| 3 W 4 Ω speaker (40–50 mm) | ~₹50 | estimate |
| Tactile push button (or ₹40 arcade button) | ₹10–40 | estimate |
| Jumper wires / perfboard | ~₹30 | estimate |
| **Total** | **≈₹995–1,055** | |

Getting it reliably under ₹1,000: take the cheaper mic listing and a tactile button (≈₹995), or use a
no-PSRAM ESP32-S3 board. Without PSRAM the firmware caps recording at ~4 s (it detects this at boot).
Power from any USB phone charger. A cardboard or 3D-printed box is enough for the demo.

## Wiring (defaults in `firmware/kirana_box/config.h.example`)

```
INMP441   VDD→3V3  GND→GND  L/R→GND  SCK→GPIO4   WS→GPIO5   SD→GPIO6
MAX98357A VIN→5V   GND→GND           BCLK→GPIO15 LRC→GPIO16 DIN→GPIO7    (+/− → speaker)
Button    GPIO1 ↔ GND   (internal pull-up; pressed = LOW)
```

## Flashing

1. Arduino IDE 2.x → Boards Manager → **esp32 by Espressif ≥ 3.0** (the firmware uses `ESP_I2S.h`).
2. Board: *ESP32S3 Dev Module*; **PSRAM: OPI PSRAM**; USB CDC On Boot: Enabled.
3. `cp firmware/kirana_box/config.h.example firmware/kirana_box/config.h`, then set Wi-Fi, `SERVER_URL`
   (`http://<laptop-LAN-IP>:8000/voice`) and pins.
4. Upload, open Serial Monitor at 115200, hold the button and speak. LED colours: blue idle · red listening ·
   amber thinking · green speaking · purple error (plus a low beep).

Tuning: if the server hears clipping or near-silence, change `MIC_SHIFT` (12 = louder, 16 = quieter).
