#include <Arduino.h>
#include <algorithm>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <SPI.h>
#include <driver/twai.h>
#include <esp_timer.h>
#include <mcp_can.h>
#include <Update.h>
#include <mbedtls/sha256.h>
#include "CanStateCache.h"

// Passive three-bus capture for ESP32-C3 SuperMini. USB CDC always has priority and
// carries every frame. BLE is an automatic fallback: it starts RAW and, only when
// its queue proves unable to keep up, switches to the known launcher signals.
// Neither CAN controller ever transmits to the vehicle.
constexpr gpio_num_t SW_TX = GPIO_NUM_4; // Required by TWAI; leave physically disconnected (MIKROE RX/NCV TxD is held high).
constexpr gpio_num_t SW_RX = GPIO_NUM_0; // Connect to MIKROE TX, which is the NCV7356 RxD output.
constexpr uint8_t CAN_SCK = 6, CAN_MISO = 5, CAN_MOSI = 7;
constexpr uint8_t HS_CS = 10, HS_INT = 3;
constexpr uint8_t MS_CS = 1, MS_INT = 20;
constexpr uint8_t MCP_CLOCK = MCP_8MHZ;

constexpr char BLE_NAME[] = "TS10-CAN-C3";
constexpr char SERVICE_UUID[] = "8c7d1000-6a4d-4b32-9f2a-7d4a6e5c1000";
constexpr char CAN_STREAM_UUID[] = "8c7d1001-6a4d-4b32-9f2a-7d4a6e5c1000";
constexpr char CAPTURE_STATS_UUID[] = "8c7d1002-6a4d-4b32-9f2a-7d4a6e5c1000";
constexpr char DEVICE_INFO_UUID[] = "8c7d1003-6a4d-4b32-9f2a-7d4a6e5c1000";
#define GMLAN_FIRMWARE_VERSION "1.0.1"
constexpr char FIRMWARE_VERSION_MARKER[] = "TS10_GMLAN_FW_VERSION=" GMLAN_FIRMWARE_VERSION ";";

constexpr uint8_t VERSION = 3, FRAME_RECORD = 1, STATS_RECORD = 2;
constexpr uint8_t OTA_PROTOCOL = 1, OTA_INFO = 0x20, OTA_BEGIN = 0x21, OTA_DATA = 0x22, OTA_END = 0x23, OTA_RESPONSE = 0x25;
constexpr size_t OTA_MAX_APP_SIZE = 0x140000, OTA_MAX_CHUNK = 192;
constexpr uint8_t CHUNK_MAGIC = 0xCA;
constexpr size_t ATT_SAFE_PAYLOAD = 20, CHUNK_HEADER_SIZE = 6;
constexpr size_t CHUNK_DATA_SIZE = ATT_SAFE_PAYLOAD - CHUNK_HEADER_SIZE;
constexpr size_t QUEUE_SIZE = 512;
constexpr UBaseType_t BLE_RAW_HIGH_WATER = QUEUE_SIZE * 3 / 4;
// Above this backlog the USB host is not reading (launcher restarting): keep only known states.
constexpr UBaseType_t USB_BACKLOG_HIGH_WATER = QUEUE_SIZE / 2;
constexpr uint32_t SW_ERROR_CLEAR_MS = 60000;
enum Bus : uint8_t { MS_CAN = 1, HS_CAN = 2, SW_CAN = 3 };

static CanStateCache stateCache;
static Frame stateSnapshot[CanStateCache::MAX_SNAPSHOT];
static portMUX_TYPE stateMux = portMUX_INITIALIZER_UNLOCKED;
static uint32_t bootId, snapshotGeneration;
static size_t snapshotCount, snapshotIndex;
static uint64_t snapshotUs;
static bool snapshotSending;
static QueueHandle_t queueHandle;
static MCP_CAN hs(HS_CS);
static MCP_CAN ms(MS_CS);
static BLEServer *bleServer;
static BLECharacteristic *streamCharacteristic, *statsCharacteristic;
static portMUX_TYPE countersMux = portMUX_INITIALIZER_UNLOCKED;
static volatile bool usbHostConnected, bleConnected, bleFiltered;
static uint16_t chunkSequence;
static uint32_t sequence, msRx, hsRx, swRx, drops, noClientDrops, filteredFrames;
static uint32_t msErrors, hsErrors, swErrors;
static uint32_t swBusErrorAlerts, swRxQueueFullAlerts, swErrorPassiveAlerts, swBusOffAlerts;
static uint32_t swAboveErrorWarningAlerts, swBelowErrorWarningAlerts;
static uint32_t swRxEdges;
static volatile uint32_t swLastErrorMs;
static bool msStarted, hsStarted, swStarted;
static bool otaActive;
static uint32_t otaSize, otaReceived, otaRestartAt;
static uint8_t otaExpectedSha256[32];
static mbedtls_sha256_context otaSha256;

static void ARDUINO_ISR_ATTR swRxEdge() { __atomic_fetch_add(&swRxEdges,1,__ATOMIC_RELAXED); }

static void le16(uint8_t *p, uint16_t v) { p[0]=v; p[1]=v>>8; }
static void le32(uint8_t *p, uint32_t v) { for(int i=0;i<4;i++) p[i]=v>>(8*i); }
static void le64(uint8_t *p, uint64_t v) { for(int i=0;i<8;i++) p[i]=v>>(8*i); }
static void increment(uint32_t &counter) {
  portENTER_CRITICAL(&countersMux); counter++; portEXIT_CRITICAL(&countersMux);
}
static uint32_t nextSequence() {
  portENTER_CRITICAL(&countersMux); const uint32_t value=sequence++;
  portEXIT_CRITICAL(&countersMux); return value;
}

static bool knownFrameDue(const Frame &f) {
  uint32_t *lastUs=nullptr; uint32_t intervalUs=0;
  static uint32_t hs110,hs180,hs280,hs381,hs410,hs4a0,hs510;
  static uint32_t ms2b0,ms450,ms4e0,ms4e8,ms4ee,ms682,ms683,ms684,ms685,ms68c;
  if(f.bus==HS_CAN) switch(f.id) {
    case 0x110: lastUs=&hs110; intervalUs=50000; break;
    case 0x180: lastUs=&hs180; intervalUs=50000; break;
    case 0x280: lastUs=&hs280; intervalUs=50000; break;
    case 0x381: lastUs=&hs381; intervalUs=25000; break;
    case 0x410: lastUs=&hs410; intervalUs=50000; break;
    case 0x4A0: lastUs=&hs4a0; intervalUs=500000; break;
    case 0x510: lastUs=&hs510; intervalUs=500000; break;
    default: return false;
  } else if(f.bus==MS_CAN) switch(f.id) {
    case 0x201: return true; // Button edges must never be throttled.
    case 0x206: return true; // Steering-wheel button/encoder candidate.
    case 0x208: return true; // Climate-controller input candidate.
    case 0x2B0: lastUs=&ms2b0; intervalUs=250000; break; // GID menu/warnings candidate.
    case 0x450: lastUs=&ms450; intervalUs=100000; break;
    case 0x4E0: lastUs=&ms4e0; intervalUs=20000; break;
    case 0x4E8: lastUs=&ms4e8; intervalUs=100000; break; // RPM, speed and reverse.
    case 0x4EE: lastUs=&ms4ee; intervalUs=500000; break; // Range/low-range candidate.
    case 0x682: lastUs=&ms682; intervalUs=500000; break; // Outside sensor temperature.
    case 0x683: lastUs=&ms683; intervalUs=500000; break; // Displayed outside temperature.
    case 0x684: lastUs=&ms684; intervalUs=500000; break; // TPMS pressures candidate.
    case 0x685: lastUs=&ms685; intervalUs=500000; break; // TPMS batteries candidate.
    case 0x68C: lastUs=&ms68c; intervalUs=500000; break; // Fuel-level candidate.
    case 0x6C8: return true; // Preserve every ISO-TP climate fragment in a burst.
    default: return false;
  } else return false;
  const uint32_t now=static_cast<uint32_t>(f.us);
  portENTER_CRITICAL(&countersMux);
  const bool due=*lastUs==0 || static_cast<uint32_t>(now-*lastUs)>=intervalUs;
  if(due)*lastUs=now;
  portEXIT_CRITICAL(&countersMux);
  return due;
}

static void enqueue(Frame f) {
  portENTER_CRITICAL(&stateMux);const bool knownState=stateCache.accept(f);portEXIT_CRITICAL(&stateMux);
  // Without a reader only known states are buffered (no button pulses or partial ISO-TP), so the
  // launcher receives the recent history once it reconnects.
  const bool noReader=(!usbHostConnected && !bleConnected) ||
    (usbHostConnected && uxQueueMessagesWaiting(queueHandle)>=USB_BACKLOG_HIGH_WATER);
  if(noReader && (!knownState || (f.bus==MS_CAN && f.id==0x6C8))){increment(noClientDrops);return;}
  if(!usbHostConnected && bleConnected && bleFiltered && !knownFrameDue(f)){increment(filteredFrames);return;}
  f.seq=nextSequence();
  // Full queue: overwrite the oldest frame instead of losing the newest one.
  for(int attempt=0;attempt<2 && xQueueSend(queueHandle,&f,0)!=pdTRUE;attempt++) {
    Frame oldest;if(xQueueReceive(queueHandle,&oldest,0)==pdTRUE)increment(drops);
  }
}

static uint16_t crcStep(uint16_t crc,uint8_t value) {
  crc^=uint16_t(value)<<8;
  for(int i=0;i<8;i++)crc=crc&0x8000?(crc<<1)^0x1021:crc<<1;
  return crc;
}
static void usbRecord(uint8_t type,const uint8_t *data,uint16_t length) {
  uint8_t header[5]={0xA5,0x5A,type,0,0},tail[2];le16(header+3,length);
  uint16_t crc=0xffff;for(int i=2;i<5;i++)crc=crcStep(crc,header[i]);
  for(uint16_t i=0;i<length;i++)crc=crcStep(crc,data[i]);le16(tail,crc);
  Serial.write(header,5);Serial.write(data,length);Serial.write(tail,2);
}
static bool bleRecord(uint8_t type,const uint8_t *record,uint8_t length) {
  uint8_t packet[ATT_SAFE_PAYLOAD];
  for(uint8_t offset=0;offset<length;) {
    if(!bleConnected || usbHostConnected)return false;
    const uint8_t part=std::min<uint8_t>(CHUNK_DATA_SIZE,length-offset);
    packet[0]=CHUNK_MAGIC;packet[1]=type;le16(packet+2,chunkSequence++);
    packet[4]=offset;packet[5]=length;memcpy(packet+CHUNK_HEADER_SIZE,record+offset,part);
    streamCharacteristic->setValue(packet,CHUNK_HEADER_SIZE+part);streamCharacteristic->notify();
    offset+=part;delay(1);
  }
  return true;
}

static void swTask(void*) {
  twai_message_t m{};
  for(;;)if(twai_receive(&m,pdMS_TO_TICKS(100))==ESP_OK) {
    Frame f{};f.us=esp_timer_get_time();f.id=m.identifier;
    f.flags=(m.extd?1:0)|(m.rtr?2:0)|(m.dlc_non_comp?0x10:0);
    f.dlc=std::min<uint8_t>(m.data_length_code,8);f.bus=SW_CAN;
    if(!m.rtr)memcpy(f.data,m.data,f.dlc);increment(swRx);enqueue(f);
  }
}
static bool startSw() {
  twai_general_config_t g=TWAI_GENERAL_CONFIG_DEFAULT(SW_TX,SW_RX,TWAI_MODE_LISTEN_ONLY);
  g.tx_queue_len=0;g.rx_queue_len=256;
  g.alerts_enabled=TWAI_ALERT_RX_QUEUE_FULL|TWAI_ALERT_BUS_ERROR|TWAI_ALERT_ERR_PASS|TWAI_ALERT_BUS_OFF|
    TWAI_ALERT_ABOVE_ERR_WARN|TWAI_ALERT_BELOW_ERR_WARN;
  // 80 MHz / (120 * (1 + 15 + 4)) = 33,333.333 bit/s, 80 % sample point.
  twai_timing_config_t t{};t.brp=120;t.tseg_1=15;t.tseg_2=4;t.sjw=3;
  twai_filter_config_t filter=TWAI_FILTER_CONFIG_ACCEPT_ALL();
  return twai_driver_install(&g,&t,&filter)==ESP_OK && twai_start()==ESP_OK;
}
static void mcpWriteRegister(uint8_t cs,uint8_t address,uint8_t value) {
  SPI.beginTransaction(SPISettings(10000000,MSBFIRST,SPI_MODE0));digitalWrite(cs,LOW);
  SPI.transfer(MCP_WRITE);SPI.transfer(address);SPI.transfer(value);
  digitalWrite(cs,HIGH);SPI.endTransaction();
}
static uint8_t mcpReadRegister(uint8_t cs,uint8_t address) {
  SPI.beginTransaction(SPISettings(10000000,MSBFIRST,SPI_MODE0));digitalWrite(cs,LOW);
  SPI.transfer(MCP_READ);SPI.transfer(address);const uint8_t value=SPI.transfer(0);
  digitalWrite(cs,HIGH);SPI.endTransaction();return value;
}
static bool startHs() {
  pinMode(HS_INT,INPUT_PULLUP);
  return hs.begin(MCP_ANY,CAN_500KBPS,MCP_CLOCK)==CAN_OK && hs.setMode(MCP_LISTENONLY)==CAN_OK;
}
static bool startMs() {
  pinMode(MS_INT,INPUT_PULLUP);
  if(ms.begin(MCP_ANY,CAN_100KBPS,MCP_CLOCK)!=CAN_OK || ms.setMode(MODE_CONFIG)!=CAN_OK)return false;
  // 8 MHz / (2 * (1 + 1) * 21 TQ) = 95,238.095 bit/s, 80.95 % sample point.
  mcpWriteRegister(MS_CS,MCP_CNF1,0x81); // SJW=3 TQ, BRP=1.
  mcpWriteRegister(MS_CS,MCP_CNF2,0xBF); // BTLMODE, PropSeg=8, PS1=8.
  mcpWriteRegister(MS_CS,MCP_CNF3,0x03); // PS2=4.
  if(mcpReadRegister(MS_CS,MCP_CNF1)!=0x81 || mcpReadRegister(MS_CS,MCP_CNF2)!=0xBF ||
      mcpReadRegister(MS_CS,MCP_CNF3)!=0x03)return false;
  return ms.setMode(MCP_LISTENONLY)==CAN_OK;
}
static void pollMcp(MCP_CAN &controller,uint8_t intPin,uint8_t bus,uint32_t &rxCounter,uint32_t &errorCounter) {
  unsigned serviced=0;
  while(serviced++<64 && (digitalRead(intPin)==LOW || controller.checkReceive()==CAN_MSGAVAIL)) {
    uint32_t rawId=0;uint8_t len=0,data[8]{};
    if(controller.readMsgBuf(&rawId,&len,data)!=CAN_OK){increment(errorCounter);return;}
    Frame f{};f.us=esp_timer_get_time();f.flags=((rawId&0x80000000UL)?1:0)|((rawId&0x40000000UL)?2:0);
    f.id=rawId&0x1FFFFFFFUL;f.dlc=std::min<uint8_t>(len,8);f.bus=bus;
    if(!(f.flags&2))memcpy(f.data,data,f.dlc);increment(rxCounter);enqueue(f);
  }
}

class ServerCallbacks final:public BLEServerCallbacks {
  void onConnect(BLEServer*)override{
    bleConnected=true;
    if(!usbHostConnected){bleFiltered=false;chunkSequence=0;xQueueReset(queueHandle);}
  }
  void onDisconnect(BLEServer*)override{
    bleConnected=false;bleFiltered=false;
    if(!usbHostConnected)xQueueReset(queueHandle);
  }
};
static void startBle() {
  BLEDevice::init(BLE_NAME);bleServer=BLEDevice::createServer();bleServer->setCallbacks(new ServerCallbacks());
  BLEService *service=bleServer->createService(SERVICE_UUID);
  streamCharacteristic=service->createCharacteristic(CAN_STREAM_UUID,BLECharacteristic::PROPERTY_NOTIFY);
  statsCharacteristic=service->createCharacteristic(CAPTURE_STATS_UUID,BLECharacteristic::PROPERTY_READ|BLECharacteristic::PROPERTY_NOTIFY);
  BLECharacteristic *info=service->createCharacteristic(DEVICE_INFO_UUID,BLECharacteristic::PROPERTY_READ);
  info->setValue("ts10-can-c3;fw=" GMLAN_FIRMWARE_VERSION ";proto=3;buses=hs,ms,sw;usb=priority;ble=adaptive;twai=extended;state=latest;ota=1");
  service->start();BLEAdvertising *advertising=BLEDevice::getAdvertising();
  advertising->addServiceUUID(SERVICE_UUID);advertising->setScanResponse(true);BLEDevice::startAdvertising();
}

static void encodeFrame(const Frame &f,uint8_t *p) {
  p[0]=VERSION;p[1]=f.flags;p[2]=f.dlc;p[3]=f.bus;
  le32(p+4,f.seq);le64(p+8,f.us);le32(p+16,f.id);memcpy(p+20,f.data,8);
}
static void sendFrame(const Frame &f) {
  uint8_t p[28]{};encodeFrame(f,p);
  if(usbHostConnected)usbRecord(FRAME_RECORD,p,sizeof(p));else bleRecord(FRAME_RECORD,p,sizeof(p));
}

static void snapshotMarker(uint8_t phase) {
  uint8_t p[24]{};p[0]=1;p[1]=phase;le32(p+4,bootId);le32(p+8,snapshotGeneration);
  le32(p+12,snapshotCount);le64(p+16,snapshotUs);usbRecord(4,p,sizeof(p));
}
static uint32_t readLe32(const uint8_t *p) {
  return uint32_t(p[0])|(uint32_t(p[1])<<8)|(uint32_t(p[2])<<16)|(uint32_t(p[3])<<24);
}
static void otaReply(uint8_t operation,uint8_t status,const char *message="") {
  uint8_t p[96]{};p[0]=OTA_PROTOCOL;p[1]=operation;p[2]=status;le32(p+3,otaReceived);le32(p+7,otaSize);
  const size_t messageLength=std::min<size_t>(strlen(message),sizeof(p)-11);
  memcpy(p+11,message,messageLength);usbRecord(OTA_RESPONSE,p,11+messageLength);
}
static void abortOta(uint8_t operation,const char *message) {
  if(otaActive){Update.abort();mbedtls_sha256_free(&otaSha256);}
  otaActive=false;otaReply(operation,1,message);
}
static void handleUsbCommand(uint8_t type,uint8_t *payload,uint16_t length) {
  if(type==OTA_INFO) { otaReply(type,0,FIRMWARE_VERSION_MARKER);return; }
  if(type==OTA_BEGIN) {
    if(length!=36)return otaReply(type,1,"cabecera invalida");
    const uint32_t requested=readLe32(payload);
    if(requested==0 || requested>OTA_MAX_APP_SIZE)return otaReply(type,1,"tamano invalido");
    if(otaActive){Update.abort();mbedtls_sha256_free(&otaSha256);}
    if(!Update.begin(requested,U_FLASH))return otaReply(type,1,Update.errorString());
    otaSize=requested;otaReceived=0;memcpy(otaExpectedSha256,payload+4,32);
    mbedtls_sha256_init(&otaSha256);mbedtls_sha256_starts(&otaSha256,false);otaActive=true;
    xQueueReset(queueHandle);snapshotSending=false;otaReply(type,0,"preparado");return;
  }
  if(type==OTA_DATA) {
    if(!otaActive || length<5 || length>4+OTA_MAX_CHUNK)return abortOta(type,"bloque invalido");
    const uint32_t offset=readLe32(payload);const size_t dataLength=length-4;
    if(offset!=otaReceived || otaReceived+dataLength>otaSize)return abortOta(type,"offset invalido");
    if(Update.write(payload+4,dataLength)!=dataLength)return abortOta(type,Update.errorString());
    mbedtls_sha256_update(&otaSha256,payload+4,dataLength);otaReceived+=dataLength;otaReply(type,0);return;
  }
  if(type==OTA_END) {
    if(!otaActive || otaReceived!=otaSize)return abortOta(type,"imagen incompleta");
    uint8_t actual[32];mbedtls_sha256_finish(&otaSha256,actual);mbedtls_sha256_free(&otaSha256);
    if(memcmp(actual,otaExpectedSha256,32)!=0)return abortOta(type,"sha256 incorrecto");
    if(!Update.end(true))return abortOta(type,Update.errorString());
    otaActive=false;otaReply(type,0,"verificado");Serial.flush();otaRestartAt=millis()+500;return;
  }
}
static void requestStateSnapshot() {
  if(!usbHostConnected)return;
  portENTER_CRITICAL(&stateMux);
  snapshotCount=stateCache.copyTo(stateSnapshot);snapshotUs=esp_timer_get_time();
  portEXIT_CRITICAL(&stateMux);
  snapshotGeneration++;snapshotIndex=0;snapshotSending=true;snapshotMarker(1);
}
static void pollUsbInput() {
  static char command[24];static size_t commandLength=0;
  static uint8_t state=0,type=0,payload[256];static uint16_t length=0,index=0,crc=0xffff,receivedCrc=0;
  for(int count=0;count<512 && Serial.available();count++) {
    const uint8_t value=Serial.read();
    if(state==0) {
      if(value==0xA5){state=1;continue;}
      if(value=='\n') { command[commandLength]=0;if(strcmp(command,"TS10_STATE")==0)requestStateSnapshot();commandLength=0; }
      else if(value!='\r') { if(commandLength<sizeof(command)-1)command[commandLength++]=char(value);else commandLength=0; }
    } else if(state==1) {
      state=value==0x5A?2:0;
    } else if(state==2) {
      type=value;crc=crcStep(0xffff,value);state=3;
    } else if(state==3) {
      length=value;crc=crcStep(crc,value);state=4;
    } else if(state==4) {
      length|=uint16_t(value)<<8;crc=crcStep(crc,value);index=0;
      state=length>=1 && length<=sizeof(payload)?5:0;
    } else if(state==5) {
      payload[index++]=value;crc=crcStep(crc,value);if(index==length)state=6;
    } else if(state==6) {
      receivedCrc=value;state=7;
    } else {
      receivedCrc|=uint16_t(value)<<8;if(receivedCrc==crc)handleUsbCommand(type,payload,length);state=0;
    }
  }
}
static void sendSnapshotFrame() {
  if(!usbHostConnected || !snapshotSending)return;
  if(snapshotIndex==snapshotCount){snapshotMarker(2);snapshotSending=false;return;}
  uint8_t p[32]{};le32(p,snapshotIndex);encodeFrame(stateSnapshot[snapshotIndex++],p+4);
  usbRecord(3,p,sizeof(p));
}

static void mcpTask(void*) {
  for(;;) {
    if(hsStarted)pollMcp(hs,HS_INT,HS_CAN,hsRx,hsErrors);
    if(msStarted)pollMcp(ms,MS_INT,MS_CAN,msRx,msErrors);
    vTaskDelay(1);
  }
}
static uint8_t statusFlags() {
  return (swStarted?0x01:0)|(hsStarted?0x02:0)|(msStarted?0x04:0)|(usbHostConnected?0x10:0)|
    ((!usbHostConnected&&bleConnected&&!bleFiltered)?0x20:0)|
    ((!usbHostConnected&&bleConnected&&bleFiltered)?0x40:0);
}
static void sendStats() {
  uint32_t hsCopy,msCopy,swCopy,dropsCopy,noClientCopy,filteredCopy,msErrCopy,hsErrCopy,swErrCopy;
  uint32_t busErrorAlertsCopy,rxQueueFullAlertsCopy,errorPassiveAlertsCopy,busOffAlertsCopy;
  uint32_t aboveErrorWarningAlertsCopy,belowErrorWarningAlertsCopy,rxEdgesCopy;
  portENTER_CRITICAL(&countersMux);
  hsCopy=hsRx;msCopy=msRx;swCopy=swRx;dropsCopy=drops;noClientCopy=noClientDrops;filteredCopy=filteredFrames;
  msErrCopy=msErrors;hsErrCopy=hsErrors;swErrCopy=swErrors;
  busErrorAlertsCopy=swBusErrorAlerts;rxQueueFullAlertsCopy=swRxQueueFullAlerts;
  errorPassiveAlertsCopy=swErrorPassiveAlerts;busOffAlertsCopy=swBusOffAlerts;
  aboveErrorWarningAlertsCopy=swAboveErrorWarningAlerts;belowErrorWarningAlertsCopy=swBelowErrorWarningAlerts;
  rxEdgesCopy=__atomic_load_n(&swRxEdges,__ATOMIC_RELAXED);portEXIT_CRITICAL(&countersMux);
  if(usbHostConnected) {
    twai_status_info_t twaiStatus{};
    const bool hasTwaiStatus=swStarted&&twai_get_status_info(&twaiStatus)==ESP_OK;
    uint8_t p[100]{};p[0]=VERSION;p[1]=statusFlags();le32(p+4,hsCopy);le32(p+8,msCopy);le32(p+12,swCopy);
    le32(p+16,dropsCopy);le32(p+20,swErrCopy);le32(p+24,hsErrCopy);le32(p+28,msErrCopy);
    le32(p+32,filteredCopy);le32(p+36,noClientCopy);
    le32(p+40,busErrorAlertsCopy);le32(p+44,rxQueueFullAlertsCopy);
    le32(p+48,errorPassiveAlertsCopy);le32(p+52,busOffAlertsCopy);
    le32(p+56,aboveErrorWarningAlertsCopy);le32(p+60,belowErrorWarningAlertsCopy);
    le32(p+64,hasTwaiStatus?static_cast<uint32_t>(twaiStatus.state):0xffffffffUL);
    le32(p+68,hasTwaiStatus?twaiStatus.msgs_to_rx:0);le32(p+72,hasTwaiStatus?twaiStatus.tx_error_counter:0);
    le32(p+76,hasTwaiStatus?twaiStatus.rx_error_counter:0);le32(p+80,hasTwaiStatus?twaiStatus.rx_missed_count:0);
    le32(p+84,hasTwaiStatus?twaiStatus.rx_overrun_count:0);le32(p+88,hasTwaiStatus?twaiStatus.bus_error_count:0);
    le32(p+92,rxEdgesCopy);le32(p+96,digitalRead(SW_RX)==HIGH?1:0);
    usbRecord(STATS_RECORD,p,sizeof(p));
  } else if(bleConnected) {
    // Fixed 20-byte payload remains valid with the default 23-byte BLE MTU.
    uint8_t p[20]{};p[0]=VERSION;p[1]=statusFlags();le16(p+2,500);
    le32(p+4,hsCopy+msCopy+swCopy);le32(p+8,dropsCopy);le32(p+12,filteredCopy);le32(p+16,msErrCopy+hsErrCopy+swErrCopy);
    statsCharacteristic->setValue(p,sizeof(p));statsCharacteristic->notify();
  }
}

static void updateUsbState() {
  const bool connected=static_cast<bool>(Serial);
  if(connected==usbHostConnected)return;
  // The queue is kept: it holds the buffered states to deliver on reconnection.
  usbHostConnected=connected;bleFiltered=false;chunkSequence=0;
  if(!connected)snapshotSending=false;
}

// Historical LS alerts are cleared once the bus has been error-free and error-active for a while.
static void clearRecoveredSwErrors() {
  if(!swStarted || millis()-swLastErrorMs<SW_ERROR_CLEAR_MS)return;
  portENTER_CRITICAL(&countersMux);
  const bool pending=swErrors||swBusErrorAlerts||swRxQueueFullAlerts||swErrorPassiveAlerts||swBusOffAlerts||
    swAboveErrorWarningAlerts||swBelowErrorWarningAlerts;
  portEXIT_CRITICAL(&countersMux);
  if(!pending)return;
  twai_status_info_t status{};
  if(twai_get_status_info(&status)!=ESP_OK || status.state!=TWAI_STATE_RUNNING ||
      status.tx_error_counter || status.rx_error_counter)return;
  portENTER_CRITICAL(&countersMux);
  swErrors=0;swBusErrorAlerts=0;swRxQueueFullAlerts=0;swErrorPassiveAlerts=0;swBusOffAlerts=0;
  swAboveErrorWarningAlerts=0;swBelowErrorWarningAlerts=0;
  portEXIT_CRITICAL(&countersMux);
}

void setup() {
  Serial.begin(115200);bootId=esp_random();queueHandle=xQueueCreate(QUEUE_SIZE,sizeof(Frame));if(!queueHandle)return;
  // Body/key reception starts before MCP setup, diagnostic printing or BLE initialization.
  swStarted=startSw();
  if(swStarted) {
    attachInterrupt(static_cast<uint8_t>(SW_RX),swRxEdge,CHANGE);
    if(xTaskCreate(swTask,"sw-can-rx",4096,nullptr,20,nullptr)!=pdPASS)swStarted=false;
  }
  if(!swStarted)increment(swErrors);
  usbHostConnected=static_cast<bool>(Serial);
  pinMode(HS_CS,OUTPUT);digitalWrite(HS_CS,HIGH);pinMode(MS_CS,OUTPUT);digitalWrite(MS_CS,HIGH);
  SPI.begin(CAN_SCK,CAN_MISO,CAN_MOSI,HS_CS);
  hsStarted=startHs();if(!hsStarted)increment(hsErrors);
  msStarted=startMs();if(!msStarted)increment(msErrors);
  if(xTaskCreate(mcpTask,"mcp-can-rx",4096,nullptr,18,nullptr)!=pdPASS){hsStarted=false;msStarted=false;increment(hsErrors);increment(msErrors);}
  Serial.println();
  Serial.println("===== VERSIONES =====");
  #ifdef ESP_ARDUINO_VERSION_STR
    Serial.printf("Arduino-ESP32: %s\n", ESP_ARDUINO_VERSION_STR);
  #else
    Serial.println("Arduino-ESP32: macro no disponible");
  #endif
  Serial.printf("ESP-IDF: %s\n", esp_get_idf_version());
  Serial.printf("Chip: %s\n", ESP.getChipModel());
  Serial.printf("Revision: %d\n", ESP.getChipRevision());
  Serial.println("====================");
  startBle(); // Reception tasks and the last-state cache are already active.
}
void loop() {
  if(!queueHandle){delay(1000);return;}
  updateUsbState();pollUsbInput();
  if(otaRestartAt && static_cast<int32_t>(millis()-otaRestartAt)>=0)ESP.restart();
  if(otaActive){delay(1);return;}
  if(!usbHostConnected&&bleConnected&&!bleFiltered&&uxQueueMessagesWaiting(queueHandle)>=BLE_RAW_HIGH_WATER) {
    bleFiltered=true;xQueueReset(queueHandle);
  }
  Frame f{};int sent=0;while((usbHostConnected||bleConnected)&&sent++<8&&xQueueReceive(queueHandle,&f,0)==pdTRUE) {
    sendFrame(f);if(!usbHostConnected)break;
  }
  sendSnapshotFrame();
  uint32_t alerts=0;
  if(swStarted&&twai_read_alerts(&alerts,0)==ESP_OK) {
    const uint32_t errors=alerts&(TWAI_ALERT_RX_QUEUE_FULL|TWAI_ALERT_BUS_ERROR|TWAI_ALERT_ERR_PASS|TWAI_ALERT_BUS_OFF);
    if(errors){increment(swErrors);swLastErrorMs=millis();}
    if(alerts&TWAI_ALERT_BUS_ERROR)increment(swBusErrorAlerts);
    if(alerts&TWAI_ALERT_RX_QUEUE_FULL)increment(swRxQueueFullAlerts);
    if(alerts&TWAI_ALERT_ERR_PASS)increment(swErrorPassiveAlerts);
    if(alerts&TWAI_ALERT_BUS_OFF)increment(swBusOffAlerts);
    if(alerts&TWAI_ALERT_ABOVE_ERR_WARN)increment(swAboveErrorWarningAlerts);
    if(alerts&TWAI_ALERT_BELOW_ERR_WARN)increment(swBelowErrorWarningAlerts);
  }
  clearRecoveredSwErrors();
  static uint32_t lastStats=0;const uint32_t now=millis();if(now-lastStats>=1000){sendStats();lastStats=now;}
  static bool wasBleConnected=false;
  if(!bleConnected&&wasBleConnected){delay(100);bleServer->startAdvertising();wasBleConnected=false;}
  else if(bleConnected)wasBleConnected=true;
  delay(1);
}
