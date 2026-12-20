#!/usr/bin/env python3
"""Kompiluje faktyczny fragment serializacji z kandydata jako kod hostowy."""
import pathlib,re,subprocess,tempfile,json
root=pathlib.Path(__file__).resolve().parents[1];text=(root/'src/main_centrala.cpp').read_text()
start=text.index('      if (zp.flagi & 16) {',text.index('static bool telemetryAppendPathForSample'))
end=text.index('      if (zp.flagi & 2)',start)
fragment=text[start:end]
harness=r'''
#include <cstdint>
#include <cstddef>
#include <cstdarg>
#include <cstdio>
#include <climits>
#include <cstring>
#include "CienTrend.h"
using namespace cien_trend;
struct Z{int flagi;int16_t cienPredX10[6];uint8_t cienU[6];};
static void telemetryJsonAppend(char*buf,size_t cap,size_t&used,const char*fmt,...){
 if(!buf||used>=cap)return;
 va_list ap;va_start(ap,fmt);int n=vsnprintf(buf+used,cap-used,fmt,ap);va_end(ap);
 if(n<0||(size_t)n>=cap-used){used=cap;return;}used+=(size_t)n;
}
int main(){
 Z zp{48,{INT16_MIN,-1,0,512,1999,-1999},{255,0,1,50,99,100}};
 char out[512]="{";char*buf=out;size_t cap=sizeof out,used=1;
 // ACTUAL_CODE
 if(used>1&&out[used-1]==',')--used;out[used++]='}';out[used]=0;
 puts(out);
}
'''
harness=harness.replace('// ACTUAL_CODE',fragment)
with tempfile.TemporaryDirectory() as d:
 f=pathlib.Path(d)/'test.cpp'; f.write_text(harness)
 exe=pathlib.Path(d)/'test'; subprocess.run(['g++','-std=c++11','-Wall','-Wextra','-Werror','-Wno-misleading-indentation','-fsanitize=undefined','-I',str(root/'src'),str(f),'-o',str(exe)],check=True)
 o=subprocess.check_output([str(exe)],text=True); x=json.loads(o)
 assert x['cn_pred']==[None,-.1,0,51.2,199.9,-199.9],x
 assert x['cn_u']==[None,0,1,50,99,100],x
 print('Serializacja prawdziwego fragmentu: OK',len(o.strip()),'bajtow')
