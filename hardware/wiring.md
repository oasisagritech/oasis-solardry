# Wiring (draft, not yet built)
- Two SHT31 sensors share the I2C bus at different addresses; mount them in shade, one in the chamber and one at the exhaust.
- Load cell -> HX711 -> two GPIO pins. Calibrate with known weights and keep the sample tray free of contact with the rack.
- Fan: switched through a MOSFET or driver from the 12 V battery; never run the fan motor directly from a GPIO pin.
- Damper actuator (optional) on its own driver.
Keep electronics out of the hot air stream; check every part's temperature rating.
