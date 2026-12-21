// Private bring-up candidate for July 2025 and revised pin-compatible board.
// No radio transmission, ranging or wireless network initialization.
#include <Arduino.h>
#include <SPI.h>
#include <SparkFun_BNO08x_Arduino_Library.h>

namespace Pins {
constexpr uint8_t UWB_CS=2, UWB_SCK=7, UWB_MISO=8, UWB_MOSI=9;
constexpr uint8_t UWB_EXTON=38, UWB_WAKE=39, UWB_RST=40, UWB_IRQ=41;
constexpr uint8_t IMU_CS=3, IMU_SCK=11, IMU_MISO=12, IMU_MOSI=13;
constexpr uint8_t IMU_PS0=4, IMU_PS1=5, IMU_RST=6, IMU_INT=42;
}
SPIClass uwb(FSPI), imuSpi(HSPI);
BNO08x imu;
bool imuReady=false;
uint32_t seq=0;
void highOutput(uint8_t pin) { pinMode(pin, OUTPUT); digitalWrite(pin, HIGH); }
void resetUwb() {
  // RSTn is also a module output; never drive it high push-pull.
  digitalWrite(Pins::UWB_RST, LOW);
  pinMode(Pins::UWB_RST, OUTPUT_OPEN_DRAIN); delay(10);
  pinMode(Pins::UWB_RST, INPUT); delay(40);
}
uint32_t readDevId() {
  // DW3000 DEV_ID register, register file 0, offset 0; short read header 0x00.
  // Read-only: no radio config or TX/RX commands.
  uwb.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(Pins::UWB_CS, LOW);
  uwb.transfer(0x00);
  uint32_t id=0;
  for(unsigned i=0;i<4;++i) id |= uint32_t(uwb.transfer(0x00)) << (8*i);
  digitalWrite(Pins::UWB_CS, HIGH); uwb.endTransaction();
  return id;
}
void setup() {
  Serial.begin(115200);
  // Select SPI before IMU reset, keep both PS pins high through first interrupt.
  highOutput(Pins::IMU_PS0); highOutput(Pins::IMU_PS1); highOutput(Pins::IMU_CS);
  highOutput(Pins::UWB_CS);
  pinMode(Pins::UWB_EXTON, INPUT); pinMode(Pins::UWB_IRQ, INPUT);
  pinMode(Pins::UWB_WAKE, OUTPUT); digitalWrite(Pins::UWB_WAKE, LOW);
  pinMode(Pins::UWB_RST, INPUT);
  const unsigned long start=millis(); while(!Serial && millis()-start<3000) delay(5);
  Serial.println("DIAGNOSTIC_ONLY,no_RF,historical_pinmap");
  uwb.begin(Pins::UWB_SCK,Pins::UWB_MISO,Pins::UWB_MOSI,Pins::UWB_CS);
  resetUwb();
  for(int i=0;i<5;++i) {
    uint32_t id=readDevId();
    Serial.printf("UWB_DEV_ID,attempt=%d,0x%08lX,%s\n",i+1,(unsigned long)id,id==0xDECA0302UL?"EXPECTED_DW3110":"CHECK_DEVICE");
    delay(20);
  }
  imuSpi.begin(Pins::IMU_SCK,Pins::IMU_MISO,Pins::IMU_MOSI,Pins::IMU_CS);
  imuReady=imu.beginSPI(Pins::IMU_CS,Pins::IMU_INT,Pins::IMU_RST,1000000,imuSpi);
  Serial.printf("BNO_INIT,%s\n",imuReady?"OK":"FAIL");
  if(imuReady) {
    const bool q=imu.enableRotationVector(20), a=imu.enableAccelerometer(20);
    Serial.printf("BNO_REPORT_SETUP,rotation=%d,accel=%d\n",q,a);
    Serial.println("event,seq,host_us,report_id,x,y,z,w_or_nan,accuracy");
  }
}
void loop() {
  if(!imuReady) { delay(1000); return; }
  // Library timestamp is not a common hardware clock; log host read time only.
  if(imu.wasReset()) {
    Serial.println("BNO_RESET_DETECTED"); imu.enableRotationVector(20); imu.enableAccelerometer(20);
  }
  if(!imu.getSensorEvent()) { delay(1); return; }
  uint8_t id=imu.getSensorEventID(); uint32_t ts=micros();
  if(id==SH2_ROTATION_VECTOR) {
    float x,y,z,w,radAccuracy; uint8_t accuracy;
    imu.getQuat(x,y,z,w,radAccuracy,accuracy);
    Serial.printf("IMU,%lu,%lu,%u,%.7f,%.7f,%.7f,%.7f,%u\n",(unsigned long)seq++,(unsigned long)ts,id,x,y,z,w,accuracy);
  } else if(id==SH2_ACCELEROMETER) {
    float x,y,z; uint8_t accuracy; imu.getAccel(x,y,z,accuracy);
    Serial.printf("IMU,%lu,%lu,%u,%.6f,%.6f,%.6f,nan,%u\n",(unsigned long)seq++,(unsigned long)ts,id,x,y,z,accuracy);
  }
}
