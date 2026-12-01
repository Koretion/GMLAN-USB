#pragma once
#include <stdint.h>
#include <stddef.h>
#include <string.h>

struct Frame { uint32_t seq; uint64_t us; uint32_t id; uint8_t flags, dlc, bus, data[8]; };

// Last known state, not an event journal. Key is (bus, CAN identifier).
// Caller serializes access. No allocation, flash writes or CAN transmissions.
class CanStateCache {
 public:
  static constexpr size_t MAX_STATES = 24;
  static constexpr size_t MAX_CLIMATE_FRAMES = 37; // 6 + 36 * 7 >= 256 payload bytes.
  static constexpr size_t MAX_SNAPSHOT = MAX_STATES + MAX_CLIMATE_FRAMES;

  constexpr bool accept(const Frame &f) {
    if ((f.flags & 3) || f.dlc > 8) return false;
    if (f.bus == 1 && f.id == 0x6C8) return acceptClimate(f);
    if (!knownState(f)) return false;
    for (size_t i=0;i<count_;i++) {
      if (states_[i].bus==f.bus && states_[i].id==f.id) {states_[i]=f;return true;}
    }
    if (count_==MAX_STATES) return false;
    states_[count_++]=f;return true;
  }

  constexpr size_t copyTo(Frame *destination) const {
    for(size_t i=0;i<count_;i++)destination[i]=states_[i];
    for(size_t i=0;i<climateCount_;i++)destination[count_+i]=climate_[i];
    return count_+climateCount_;
  }

 private:
  static constexpr bool knownState(const Frame &f) {
    if (f.bus==2) switch(f.id) {
      case 0x110: return f.dlc>=3;
      case 0x180: return f.dlc>=4;
      case 0x280: return f.dlc==8;
      case 0x380: return f.dlc==8;
      case 0x381: return f.dlc>=6;
      case 0x410: return f.dlc>=3;
      case 0x4A0: return f.dlc>=5;
      case 0x510: return f.dlc>=2;
    }
    if (f.bus==1) switch(f.id) {
      case 0x450: return f.dlc>=4 && f.data[0]==0x46 && f.data[1]==0x07 &&
          (f.data[2]==0x04 || f.data[2]==0x06);
      case 0x4E8: return f.dlc>=7 && f.data[0]==0x46;
    }
    if (f.bus==3) switch(f.id) {
      case 0x230: return f.dlc>=3; // Doors/trunk/central lock state, not lock pulse 0x135.
      case 0x425: return f.dlc==1; // Key, including an unknown/no-key state replacing old data.
      case 0x175: return f.dlc>=2;
      case 0x190: return f.dlc>=5;
      case 0x260: return f.dlc>=3;
      case 0x360: return f.dlc>=3;
      case 0x370: case 0x375: case 0x445: case 0x500: return f.dlc>=2;
    }
    return false; // No button pulses, window commands or unidentified candidates.
  }

  constexpr bool acceptClimate(const Frame &f) {
    if (!f.dlc) return false;
    const uint8_t pci=f.data[0];
    if ((pci>>4)==1) {
      pendingCount_=0;expected_=0;received_=0;
      if(f.dlc<6)return false;
      const size_t length=((pci&15)<<8)|f.data[1];
      if(length<6 || length>256 || f.data[2]!=0xC0 || f.data[3]!=0 || f.data[5]!=0x0A)return false;
      expected_=length;received_=f.dlc-2;next_=1;
    } else if ((pci>>4)==2 && expected_ && f.dlc>=2 && (pci&15)==next_ &&
        pendingCount_ && f.us>=pending_[pendingCount_-1].us && f.us-pending_[pendingCount_-1].us<=500000) {
      received_+=f.dlc-1;next_=(next_+1)&15;
    } else {
      pendingCount_=0;expected_=0;return false;
    }
    if(pendingCount_>=MAX_CLIMATE_FRAMES){pendingCount_=0;expected_=0;return false;}
    pending_[pendingCount_++]=f;
    if(received_<expected_)return false;
    for(size_t i=0;i<pendingCount_;i++)climate_[i]=pending_[i];
    climateCount_=pendingCount_;
    pendingCount_=0;expected_=0;return true;
  }
  Frame states_[MAX_STATES]{}, climate_[MAX_CLIMATE_FRAMES]{}, pending_[MAX_CLIMATE_FRAMES]{};
  size_t count_=0,climateCount_=0,pendingCount_=0,expected_=0,received_=0;
  uint8_t next_=0;
};
