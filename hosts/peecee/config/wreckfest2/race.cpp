// Build against the game's own telemetry header. No device acquisition or output.
#define WIN32_LEAN_AND_MEAN
#define DIRECTINPUT_VERSION 0x0800
#include <winsock2.h>
#include <windows.h>
#include <dinput.h>
#include <Xinput.h>
#include <hidsdi.h>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <map>
#include <chrono>
#include "TelemetryDataFormatPino.h"
using namespace romu::GameTelemetry::Pino;
using namespace std::chrono;

static FILE *events, *sample, *game;
static long long now() {
    return duration_cast<milliseconds>(system_clock::now().time_since_epoch()).count();
}
static BOOL CALLBACK describe(const DIDEVICEINSTANCEA *dev, void *) {
    char a[80], b[80];
    auto guid = [](GUID g, char *s) {
        wchar_t w[40]{};
        StringFromGUID2(g, w, 40);
        sprintf_s(s, 80, "%ls", w);
    };
    guid(dev->guidProduct, a);
    guid(dev->guidInstance, b);
    fprintf(events,"%lld DI %s product=%s instance=%s type=%lx ffDriver=%d\n",
            now(), dev->tszProductName, a, b, dev->dwDevType, dev->guidFFDriver != GUID_NULL);
    return DIENUM_CONTINUE;
}

struct Device {
    bool r5 = false;
    std::vector<BYTE> desc;
    std::vector<HIDP_VALUE_CAPS> axes;
    PHIDP_PREPARSED_DATA data() { return (PHIDP_PREPARSED_DATA)desc.data(); }
};
static std::map<HANDLE,Device> devices;
static unsigned long axis[8]{};
static unsigned reports, other, mouse, keys, arrow, xmask;
static long long last;
static bool focus;
static void identify(HANDLE h) {
    RID_DEVICE_INFO info{sizeof(info)};
    UINT len=sizeof(info);
    if (GetRawInputDeviceInfoA(h,RIDI_DEVICEINFO,&info,&len)==UINT(-1)) return;
    auto &d=devices[h];
    if (info.dwType != RIM_TYPEHID) return;
    auto &id=info.hid;
    if (id.usUsagePage!=1 || (id.usUsage!=4 && id.usUsage!=5 && id.usUsage!=8)) return;
    d.r5=id.dwVendorId==0x346e && id.dwProductId==4;
    fprintf(events,"%lld HID %p %04lx:%04lx usage=%u\n",now(),h,id.dwVendorId,id.dwProductId,id.usUsage);
    if (!d.r5) return;
    len=0;
    GetRawInputDeviceInfoA(h,RIDI_PREPARSEDDATA,nullptr,&len);
    if (!len) return;
    d.desc.resize(len);
    if (GetRawInputDeviceInfoA(h,RIDI_PREPARSEDDATA,d.desc.data(),&len)==UINT(-1)) return;
    HIDP_CAPS caps{};
    if (HidP_GetCaps(d.data(),&caps)!=HIDP_STATUS_SUCCESS) return;
    USHORT n=caps.NumberInputValueCaps;
    d.axes.resize(n);
    if (HidP_GetValueCaps(HidP_Input,d.axes.data(),&n,d.data())!=HIDP_STATUS_SUCCESS) {
        d.axes.clear();
        return;
    }
    d.axes.resize(n);
    for (auto &v:d.axes)
        fprintf(events,"  page=%u usage=%x..%x min=%ld max=%ld report=%u\n",v.UsagePage,
                v.Range.UsageMin,v.IsRange?v.Range.UsageMax:v.NotRange.Usage,v.LogicalMin,v.LogicalMax,v.ReportID);
}
static void input(RAWINPUT *r) {
    if (r->header.dwType==RIM_TYPEMOUSE) { if(focus) ++mouse; return; }
    if (r->header.dwType==RIM_TYPEKEYBOARD) {
        if(focus) {
            ++keys;
            if(r->data.keyboard.VKey==VK_LEFT || r->data.keyboard.VKey==VK_RIGHT) ++arrow;
        }
        return;
    }
    HANDLE h=r->header.hDevice;
    if(!devices.count(h)) identify(h);
    auto &d=devices[h];
    if(!d.r5) { ++other; return; }
    auto &hid=r->data.hid;
    for (DWORD i=0;i<hid.dwCount;++i) {
        auto p=(PCHAR)hid.bRawData+i*hid.dwSizeHid;
        bool valid=false;
        for(auto &v:d.axes) {
            if(v.UsagePage!=1) continue;
            int end=v.IsRange?v.Range.UsageMax:v.NotRange.Usage;
            for(int u=v.Range.UsageMin;u<=end && u<=0x37;++u) {
                if(u<0x30) continue;
                ULONG value;
                if(HidP_GetUsageValue(HidP_Input,1,v.LinkCollection,(USAGE)u,&value,d.data(),p,hid.dwSizeHid)==HIDP_STATUS_SUCCESS) {
                    axis[u-0x30]=value;
                    if(u==0x30) valid=true;
                }
            }
        }
        if(valid) { ++reports; last=now(); }
    }
}
static LRESULT CALLBACK window(HWND w,UINT msg,WPARAM wp,LPARAM lp) {
    if(msg==WM_INPUT_DEVICE_CHANGE) {
        auto h=(HANDLE)lp;
        fprintf(events,"%lld %s %p\n",now(),wp==GIDC_ARRIVAL?"arrival":"removal",h);
        devices.erase(h);
        if(wp==GIDC_ARRIVAL) identify(h);
    }
    if(msg==WM_INPUT) {
        alignas(RAWINPUT) BYTE buf[8192];
        UINT n=sizeof(buf);
        if(GetRawInputData((HRAWINPUT)lp,RID_INPUT,buf,&n,sizeof(RAWINPUTHEADER))!=UINT(-1))
            input((RAWINPUT*)buf);
    }
    return DefWindowProcA(w,msg,wp,lp);
}
static void poll() {
    static DWORD oldPid=0;
    DWORD pid=0;
    GetWindowThreadProcessId(GetForegroundWindow(),&pid);
    if(pid!=oldPid) {
        oldPid=pid;
        char path[MAX_PATH]{};
        DWORD n=MAX_PATH;
        HANDLE h=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION,FALSE,pid);
        if(h) { QueryFullProcessImageNameA(h,0,path,&n); CloseHandle(h); }
        bool wf=strrchr(path,'\\') && !_stricmp(strrchr(path,'\\')+1,"Wreckfest2.exe");
        if(wf!=focus) fprintf(events,"%lld focus=%d game_pid=%lu\n",now(),wf,wf?pid:0);
        focus=wf;
    }
    static DWORD packet[4]{};
    static ULONGLONG next[4]{};
    for(int i=0;i<4;++i) {
        if(GetTickCount64()<next[i]) continue;
        XINPUT_STATE s{};
        DWORD rc=XInputGetState(i,&s);
        unsigned bit=1u<<i;
        if(rc==0) {
            if(!(xmask&bit) || (focus && packet[i]!=s.dwPacketNumber))
                fprintf(events,"%lld xinput=%d connected packet=%lu lx=%d ly=%d lt=%d rt=%d\n",
                        now(),i,s.dwPacketNumber,s.Gamepad.sThumbLX,s.Gamepad.sThumbLY,
                        s.Gamepad.bLeftTrigger,s.Gamepad.bRightTrigger);
            packet[i]=s.dwPacketNumber;
            xmask|=bit;
        } else {
            if((xmask&bit)||!next[i]) fprintf(events,"%lld xinput=%d rc=%lu\n",now(),i,rc);
            xmask&=~bit;
            next[i]=GetTickCount64()+500;
        }
    }
}

int WINAPI WinMain(HINSTANCE inst,HINSTANCE,LPSTR,int) {
    events=fopen("events.log","a");
    sample=fopen("windows.csv","a");
    game=fopen("race.csv","a");
    if(!events||!sample||!game) return 1;
    fprintf(events,"%lld start mainBytes=%zu\n",now(),sizeof(Packet::Main));
    if(!ftell(sample)) fprintf(sample,"ms,focus,reports,age,x,y,z,rx,ry,rz,s0,s1,keys,steerKeys,mouse,other,xmask\n");
    if(!ftell(game)) fprintf(game,"ms,session,race,status,player,speed,lock,steer,throttle,brake,ffEnabled,force,gear,rpm,gearbox,assists,clutch,handbrake\n");
    IDirectInput8A *di=nullptr;
    HRESULT hr=DirectInput8Create(inst,DIRECTINPUT_VERSION,IID_IDirectInput8A,(void**)&di,nullptr);
    if(SUCCEEDED(hr)) {
        hr=di->EnumDevices(DI8DEVCLASS_GAMECTRL,describe,nullptr,DIEDFL_ATTACHEDONLY);
        di->Release();
    }
    fprintf(events,"DI enum hr=%lx\n",hr);
    WNDCLASSA wc{}; wc.lpfnWndProc=window; wc.hInstance=inst; wc.lpszClassName="WF2Observer";
    RegisterClassA(&wc);
    HWND w=CreateWindowA(wc.lpszClassName,"",0,0,0,0,0,HWND_MESSAGE,nullptr,inst,nullptr);
    if(!w) return 2;
    RAWINPUTDEVICE regs[5]{};
    USHORT usages[]={2,4,5,6,8};
    for(int i=0;i<5;++i) regs[i]={1,usages[i],RIDEV_INPUTSINK|RIDEV_DEVNOTIFY,w};
    if(!RegisterRawInputDevices(regs,5,sizeof(regs[0]))) return 3;
    WSADATA wd{};
    if(WSAStartup(MAKEWORD(2,2),&wd)) return 4;
    SOCKET sock=socket(AF_INET,SOCK_DGRAM,IPPROTO_UDP);
    sockaddr_in addr{}; addr.sin_family=AF_INET; addr.sin_port=htons(23123);
    addr.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
    u_long nonblock=1;
    if(bind(sock,(sockaddr*)&addr,sizeof(addr)) || ioctlsocket(sock,FIONBIO,&nonblock)) return 5;
    fprintf(events,"%lld listening 127.0.0.1:23123\n",now());
    ULONGLONG start=GetTickCount64(),flush=0,tick=0;
    bool unknown=false;
    while(GetTickCount64()-start<6000000) {
        MSG msg;
        for(int j=0;j<512 && PeekMessageA(&msg,nullptr,0,0,PM_REMOVE);++j) DispatchMessageA(&msg);
        char packet[8192];
        for(int j=0;j<128;++j) {
            int n=recv(sock,packet,sizeof(packet),0);
            if(n==SOCKET_ERROR) break;
            if(n<5 || packet[4]!=PACKET_TYPE_MAIN) continue;
            auto &v=*reinterpret_cast<const Packet::Main*>(packet);
            if(n!=sizeof(v) || v.header.signature!=1869769584u) {
                if(!unknown) fprintf(events,"%lld unrecognized main bytes=%d\n",now(),n);
                unknown=true;
                continue;
            }
            auto &c=v.carPlayer;
            fprintf(game,"%lld,%d,%d,%u,%u,%.3f,%d,%.6f,%.6f,%.6f,%d,%.6f,%u,%d,%u,%u,%.6f,%.6f\n",
                    now(),v.header.sessionTime,v.header.raceTime,v.header.statusFlags,v.playerStatusFlags,
                    c.driveline.speed,c.chassis.steeringWheelLockToLock,c.input.steering,c.input.throttle,
                    c.input.brake,v.inputExtended.flags&1,v.inputExtended.ffbForce,c.driveline.gear,c.engine.rpm,
                    c.assists.assistGearbox,c.assists.flags,c.input.clutch,c.input.handbrake);
        }
        auto t=GetTickCount64();
        if(t>=tick) {
            poll();
            auto stamp=now();
            fprintf(sample,"%lld,%d,%u,%lld",stamp,focus,reports,last?stamp-last:-1);
            for(auto a:axis) fprintf(sample,",%lu",a);
            fprintf(sample,",%u,%u,%u,%u,%u\n",keys,arrow,mouse,other,xmask);
            reports=mouse=keys=arrow=other=0;
            tick=t+15;
        }
        if(t>=flush) {
            fflush(nullptr);
            if(GetFileAttributesA("stop-race")!=INVALID_FILE_ATTRIBUTES) break;
            flush=t+500;
        }
        MsgWaitForMultipleObjects(0,nullptr,FALSE,5,QS_ALLINPUT);
    }
    fprintf(events,"%lld end\n",now());
    fclose(game); fclose(sample); fclose(events);
    closesocket(sock); WSACleanup();
    return 0;
}
