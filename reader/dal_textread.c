/* Reads the current dialogue line from DATE A LIVE: Rio Reincarnation (Steam 1.00.02)
   and prints each new line as UTF-8 to stdout: "<name>\t<text>\n" (newlines in text -> \\n).
   Read-only: uses ReadProcessMemory, does not modify the game. */
#include <windows.h>
#include <tlhelp32.h>
#include <stdio.h>
#include <string.h>
#define NAME_ADDR 0x5c520e
#define TEXT_ADDR 0x5c528e
static DWORD find_pid(void){
  DWORD pid=0; PROCESSENTRY32 pe={sizeof(pe)}; HANDLE s=CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS,0);
  for(BOOL ok=Process32First(s,&pe);ok;ok=Process32Next(s,&pe))
    if(!lstrcmpiA(pe.szExeFile,"DATE A LIVE RIO-REINCARNATION.exe")) pid=pe.th32ProcessID;
  CloseHandle(s); return pid;}
static void emit(const char*s){ for(;*s;s++){ if(*s=='\n'){fputs("\\n",stdout);} else if(*s=='\t'||*s=='\r'){fputc(' ',stdout);} else fputc(*s,stdout);} }
int main(void){
  setvbuf(stdout,NULL,_IONBF,0);
  char name[129], text[1025], last[1025]="";
  for(;;){
    DWORD pid; HANDLE p=NULL;
    fprintf(stderr,"waiting for game...\n");
    while(!(pid=find_pid())) Sleep(2000);
    p=OpenProcess(PROCESS_VM_READ|PROCESS_QUERY_INFORMATION|SYNCHRONIZE,FALSE,pid);
    fprintf(stderr,"attached to pid %lu\n",pid);
    while(WaitForSingleObject(p,150)==WAIT_TIMEOUT){
      SIZE_T r=0;
      memset(text,0,sizeof text); memset(name,0,sizeof name);
      if(!ReadProcessMemory(p,(void*)TEXT_ADDR,text,1024,&r)) continue;
      ReadProcessMemory(p,(void*)NAME_ADDR,name,128,&r);
      text[1024]=0; name[128]=0;
      if(text[0] && strcmp(text,last)){ strcpy(last,text); emit(name); fputc('\t',stdout); emit(text); fputc('\n',stdout); }
    }
    CloseHandle(p); fprintf(stderr,"game exited\n");
  }
}
