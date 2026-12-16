#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <cstdio>
#include <cstring>
#include <map>
#include <chrono>
using namespace std::chrono;
struct Counts { unsigned total, motion, buttons, absolute; };
static std::map<HANDLE,Counts> counts;
static bool focus;
static LRESULT CALLBACK proc(HWND h,UINT msg,WPARAM wp,LPARAM lp) {
    if(focus && msg==WM_INPUT) {
        RAWINPUT r{};
        UINT n=sizeof(r);
        if(GetRawInputData((HRAWINPUT)lp,RID_INPUT,&r,&n,sizeof(RAWINPUTHEADER))!=UINT(-1)
           && r.header.dwType==RIM_TYPEMOUSE) {
            auto &a=counts[r.header.hDevice];
            const auto &m=r.data.mouse;
            a.total++;
            a.motion+=m.lLastX!=0 || m.lLastY!=0;
            a.buttons+=m.usButtonFlags!=0;
            a.absolute+=(m.usFlags&MOUSE_MOVE_ABSOLUTE)!=0;
        }
    }
    return DefWindowProcA(h,msg,wp,lp);
}
int WINAPI WinMain(HINSTANCE inst,HINSTANCE,LPSTR,int) {
    FILE *f=fopen("mouse.csv","w");
    if(!f) return 1;
    fprintf(f,"ms,source,reports,motion,buttons,absolute\n");
    WNDCLASSA wc{}; wc.lpfnWndProc=proc; wc.hInstance=inst; wc.lpszClassName="WF2MouseCounts";
    RegisterClassA(&wc);
    HWND w=CreateWindowA(wc.lpszClassName,"",0,0,0,0,0,HWND_MESSAGE,nullptr,inst,nullptr);
    RAWINPUTDEVICE reg{1,2,RIDEV_INPUTSINK,w};
    if(!w || !RegisterRawInputDevices(&reg,1,sizeof(reg))) return 2;
    auto start=GetTickCount64();
    ULONGLONG next=0;
    DWORD old=0;
    while(GetTickCount64()-start<6600000) {
        MSG m;
        while(PeekMessageA(&m,nullptr,0,0,PM_REMOVE)) DispatchMessageA(&m);
        if(GetTickCount64()>=next) {
            DWORD pid=0;
            GetWindowThreadProcessId(GetForegroundWindow(),&pid);
            if(old!=pid) {
                old=pid;
                char path[MAX_PATH]{};
                DWORD size=MAX_PATH;
                HANDLE p=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION,FALSE,pid);
                if(p) { QueryFullProcessImageNameA(p,0,path,&size); CloseHandle(p); }
                focus=strrchr(path,'\\') && !_stricmp(strrchr(path,'\\')+1,"Wreckfest2.exe");
            }
            for(const auto &[h,c]:counts) {
                char path[512]{};
                UINT len=sizeof(path);
                GetRawInputDeviceInfoA(h,RIDI_DEVICENAME,path,&len);
                auto src=strstr(path,"VID_");
                fprintf(f,"%lld,%.17s,%u,%u,%u,%u\n",duration_cast<milliseconds>(system_clock::now().time_since_epoch()).count(),
                        src?src:(h?"unknown":"noHandle"),c.total,c.motion,c.buttons,c.absolute);
            }
            counts.clear();
            fflush(f);
            if(GetFileAttributesA("stop")!=INVALID_FILE_ATTRIBUTES) break;
            next=GetTickCount64()+100;
        }
        MsgWaitForMultipleObjects(0,nullptr,FALSE,20,QS_ALLINPUT);
    }
    fclose(f);
    return 0;
}
