# Board-specific firmware

The public UMotion ranging repository is for Makerfabs ESP32 modules; do not flash it directly to this board. Diagnostic code and pin maps will be versioned here. No on-hardware result has been verified yet.

A separate [USB bring-up diagnostic](bringup/) is prepared for the legacy pin mapping and the pin-compatible revised board; it reads the UWB device ID without ranging and logs IMU reports. Build/on-device results are tracked separately.
