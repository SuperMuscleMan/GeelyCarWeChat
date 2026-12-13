"""Small independent interpreter for emitted classes3.dex paths; Android and WeChat are mocks.
Not ART or a real device test. Checks actual generated instructions, not just a parallel model."""
import struct,zipfile,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from dex_reader import Dex
class O:
 def __init__(self,t,**kw):self.t=t;self.f=kw
class VM:
 def __init__(self,apk):
  self.d=Dex(zipfile.ZipFile(apk).read('classes3.dex'));self.methods=dict(self.d.methods());self.now=100000;self.main=[];self.work=[];self.sent=[];self.logs=[];self.gear=4;self.speed=0.;self.speed_age=100;self.car_available=True;self.car_status=0;self.overlay=True;self.login=True;self.view=None;self.recording=False;self.recording_sources=None;self.recording_null=False;self.recording_error=False;self.mic_mute=False;self.focus=False;self.mode=0;self.listeners=True;self.native_fault=False;self.ctx=O('Context');self.ui=O('UI');self.dispatcher=O('Native',aAo=[1]);self.b=self.make('Callback',self.ctx);self.b.f['active']=1
 def make(self,n,*a):
  cl='Lorg/l6/v3diag/'+n+';';o=O(cl);m=next(k for k in self.methods if k[0]==cl and k[1]=='<init>');self.call(m,[o,*a]);return o
 def ext(self,m,a):
  c,n,p=m
  if n=='<init>':
   if c=='Ljava/lang/Thread;':a[0].f['task']=a[1]
   return
  if n=='elapsedRealtime':return self.now
  if n=='elapsedRealtimeNanos':return self.now*1000000
  if n=='getMainLooper':return O('Looper')
  if n=='post':self.main.append(a[1]);return 1
  if n=='start':self.work.append(a[0].f['task']);return
  if n=='i' or n=='e':self.logs.append(a[1]);return 0
  if n=='toString':return str(a[0])
  if n=='acd':return self.ui
  if n=='getCurrentView':return self.view
  if n=='createCar':
   if not self.car_available:raise RuntimeError('mock car unavailable')
   return O('Car')
  if n=='isConnected':return 1
  if n=='getCarManager':return O('PropertyManager')
  if n=='getProperty':return O('Property',value=self.gear if a[2]==289408000 else self.speed,status=self.car_status,timestamp=(self.now-self.speed_age)*1000000)
  if n=='getStatus':return a[0].f['status']
  if n=='getValue':return O('Box',value=a[0].f['value'])
  if n=='getTimestamp':return a[0].f['timestamp']
  if n in ['intValue','floatValue']:return a[0].f['value']
  if n=='disconnect':return
  if n=='canDrawOverlays':return int(self.overlay)
  if n=='yt':return int(self.login)
  if n=='getSystemService':return O('Audio')
  if n=='getMode':return self.mode
  if n=='isMicrophoneMute':return int(self.mic_mute)
  if n=='getActiveRecordingConfigurations':
   if self.recording_error:raise RuntimeError('mock recording unavailable')
   if self.recording_null:return None
   sources=self.recording_sources if self.recording_sources is not None else [(7,7)] if self.recording else []
   return [O('Recording',client=a,effective=b) if a is not None else None for a,b in sources]
  if n=='size':return len(a[0])
  if n=='get':return a[0][a[1]]
  if n=='getClientAudioSource':return a[0].f['client']
  if n=='getAudioSource':return a[0].f['effective']
  if n=='toString' and c=='Ljava/lang/Integer;':return str(a[0])
  if n=='concat':return a[0]+a[1]
  if n=='isEmpty':return int(not a[0])
  if n=='getDeclaredField':return O('Field')
  if n=='setAccessible':return
  if n=='getBoolean':return int(self.focus)
  if n=='nG':self.dispatcher.f['aAo']=[1] if self.listeners else [];return self.dispatcher
  if c=='Lcom/tencent/car/sdk/hardware/a;' and n=='a':
   if self.native_fault:raise RuntimeError('mock native error')
   self.sent.append((a[1].f['aAp'],a[1].f['aAq']));return
  raise AssertionError(('unmodeled external',m,a))
 def call(self,m,a):
  if m not in self.methods:return self.ext(m,a)
  d=self.d;c=self.methods[m];r=[0]*d.h(c);ins=d.h(c+2);i=len(r)-ins
  # Arguments are already wide-expanded (for invoke-range and invoke-35c).
  for v in a:r[i]=v;i+=1
  pc=0;result=None;exc=None;steps=0;length=d.u(c+12);tries=d.h(c+6);tryoff=c+16+2*length+(2 if length%2 and tries else 0);handlerbase=tryoff+8*tries
  def sv(v):return v-65536 if v>=32768 else v
  def eq(a,b):return a is b if isinstance(a,O) or isinstance(b,O) else (a==b or a in (None,0) and b in (None,0))
  while pc<length:
   steps+=1;assert steps<10000;m0=pc;p=c+16+pc*2;w=d.h(p);op=w&255;A=w>>8;B=A>>4;A4=A&15;v=d.h(p+2) if pc+1<length else 0;pc+=1
   try:
    if op in [0x01,0x04,0x07]:r[A4]=r[B];pc=m0+1
    elif op in [0x0a,0x0b,0x0c]:r[A]=result
    elif op==0x0d:r[A]=exc
    elif op==0x0e:return
    elif op in [0x0f,0x11]:return r[A]
    elif op==0x14:r[A]=struct.unpack_from('<i',d.b,p+2)[0];pc=m0+3
    elif op==0x18:r[A]=struct.unpack_from('<q',d.b,p+2)[0];pc=m0+5
    elif op==0x1a:r[A]=d.s[v];pc=m0+2
    elif op==0x1c:r[A]=d.t[v];pc=m0+2
    elif op==0x1f:pc=m0+2
    elif op==0x22:r[A]=O(d.t[v]);pc=m0+2
    elif op==0x29:pc=m0+sv(v)
    elif op in (0x2d,0x31):
     a,b=r[v&255],r[v>>8];r[A]=(1 if a>b else 0 if a==b else -1);pc=m0+2
    elif op in (0x32,0x33):pc=m0+sv(v) if eq(r[A4],r[B])==(op==0x32) else m0+2
    elif op in (0x38,0x39,0x3a,0x3c):
     a=r[A];zero=(a is None or (isinstance(a,(int,float)) and a==0));yes=zero if op==0x38 else not zero if op==0x39 else a<0 if op==0x3a else a>0;pc=m0+sv(v) if yes else m0+2
    elif 0x52<=op<=0x55:r[A4]=r[B].f.get(d.f[v][1],0);pc=m0+2
    elif 0x59<=op<=0x5c:r[B].f[d.f[v][1]]=r[A4];pc=m0+2
    elif 0x6e<=op<=0x72:
     w2=d.h(p+4);rr=[(w2>>(j*4))&15 for j in range(4)]+[A4];result=self.call(d.m[v],[r[x] for x in rr[:B]]);pc=m0+3
    elif op==0x76:result=self.call(d.m[v],r[d.h(p+4):d.h(p+4)+A]);pc=m0+3
    elif op==0x9c:r[A]=r[v&255]-r[v>>8];pc=m0+2
    else:raise AssertionError(('unknown opcode',hex(op),m,m0))
   except RuntimeError as e:
    found=False
    for j in range(tries):
     start,count,h=struct.unpack_from('<IHH',d.b,tryoff+8*j)
     if start<=m0<start+count:
      n,q=d.leb(handlerbase+h);assert n==1;typ,q=d.leb(q);target,q=d.leb(q);exc=e;pc=target;found=True;break
    if not found:raise
  raise AssertionError(('fell through',m))
 def run(self,task):self.call((task.t,'run','()V'),[task])
 def event(self,key,action,age=0):self.run(self.make('KeyTask',self.b,key,action,self.now-age,0))
 def press(self,key,ms,run=True):
  self.event(key,1);self.now+=ms;self.event(key,2)
  if run:self.flush()
 def flush(self):
  while self.work:self.run(self.work.pop(0))
  while self.main:self.run(self.main.pop(0))

def tests(apk):
 results=[]
 def check(name,func):func();results.append(name);print('PASS',name)
 def expect(expected,**kw):
  v=VM(apk)
  for k,val in kw.items():setattr(v,k,val)
  v.press(119,2000);assert v.sent==expected,(v.sent,v.logs)
 check('confirm actual DEX event (1,2)',lambda:expect([(1,2)]))
 check('single VOICE_RECOGNITION capture candidate',lambda:expect([(1,2)],recording_sources=[(6,6)]))
 for name,kw in [('unknown source',{'recording_sources':[(0,0)]}),('client source differs',{'recording_sources':[(7,6)]}),('effective source differs',{'recording_sources':[(6,7)]}),('two recognition clients',{'recording_sources':[(6,6),(6,6)]}),('recognition and communication',{'recording_sources':[(6,6),(7,7)]}),('null configuration',{'recording_sources':[(None,None)]}),('null list',{'recording_null':True}),('record query exception',{'recording_error':True}),('microphone muted',{'mic_mute':True}),('phone mode with recognition',{'mode':2,'recording_sources':[(6,6)]}),('focus held with recognition',{'focus':True,'recording_sources':[(6,6)]})]:check('block '+name,lambda kw=kw:expect([],**kw))
 for code,ms in [(200082,4757),(119,2365),(200082,1781),(200082,2134),(119,2452),(200082,1964),(119,1928),(200082,5521),(200082,6427),(200082,6793),(119,5820),(119,6519),(119,7074)]:
  def t(code=code,ms=ms):
   v=VM(apk);v.view=O('view') if code==200082 else None;v.press(code,ms);assert v.sent==[(1,3 if code==200082 else 2)],v.logs
  check(f'real sample {code} {ms}ms',t)
 for ms in [1,749,750,1245,1349,8001,10000]:
  def t(ms=ms):v=VM(apk);v.press(119,ms);assert not v.sent
  check(f'reject hold {ms}',t)
 for ms in [1350,1500,8000]:
  def t(ms=ms):v=VM(apk);v.press(119,ms);assert v.sent==[(1,2)]
  check(f'accept boundary {ms}',t)
 for name,kw in [('moving speed',{'speed':1.}),('reverse speed',{'speed':-1.}),('NaN',{'speed':float('nan')}),('not P',{'gear':8}),('unknown gear',{'gear':0}),('stale speed',{'speed_age':2001}),('future speed',{'speed_age':-1}),('unsupported car',{'car_available':False}),('bad property status',{'car_status':1}),('not logged in',{'login':False}),('overlay denied',{'overlay':False}),('recording busy',{'recording':True}),('focus still held',{'focus':True}),('phone mode',{'mode':2}),('no native listener',{'listeners':False}),('native exception',{'native_fault':True})]:check('block '+name,lambda kw=kw:expect([],**kw))
 def cancel_idle():v=VM(apk);v.press(200082,2000);assert not v.sent
 check('cancel idle blocked',cancel_idle)
 def cancel_active():v=VM(apk);v.view=O('view');v.recording=True;v.press(200082,2000);assert v.sent==[(1,3)]
 check('cancel active recording in normal audio mode',cancel_active)
 def repeat():v=VM(apk);v.press(119,2000);v.now+=400;v.press(119,2000);assert v.sent==[(1,2),(1,2)]
 check('repeat native dispatch without one-shot flag',repeat)
 def changed():v=VM(apk);v.event(119,1);v.now+=2000;v.view=O('new');v.event(119,2);v.flush();assert not v.sent
 check('view changed during hold',changed)
 def guard_changed():v=VM(apk);v.press(119,2000,False);v.view=O('new');v.flush();assert not v.sent
 check('view changed before dispatch',guard_changed)
 def expired():v=VM(apk);v.press(119,2000,False);v.now+=2001;v.flush();assert not v.sent
 check('expired request',expired)
 def cancelled():v=VM(apk);v.press(119,2000,False);v.event(119,3);v.flush();assert not v.sent
 check('CANCEL while guard pending',cancelled)
 def disconnected():v=VM(apk);v.press(119,2000,False);v.b.f['dead']=1;v.flush();assert not v.sent
 check('disconnect while pending',disconnected)
 def duplicate():v=VM(apk);v.event(119,1);v.now+=1000;v.event(119,1);v.now+=1000;v.event(119,2);v.event(119,2);v.flush();assert v.sent==[(1,2)]
 check('duplicate DOWN and UP',duplicate)
 def no_up():v=VM(apk);v.event(119,1);v.now+=9000;v.flush();assert not v.sent
 check('missing UP',no_up)
 def cancel_release():
  v=VM(apk);v.view=O('session');v.press(200082,2000);v.press(119,2000);assert v.sent==[(1,3)];v.view=None;v.focus=True;v.press(119,2000);assert v.sent==[(1,3)];v.focus=False;v.recording=True;v.press(119,2000);assert v.sent==[(1,3)];v.recording=False;v.press(119,2000);assert v.sent==[(1,3),(1,2)]
 check('after cancel wait view change + recording idle + native focus flag',cancel_release)
 def repeat_background():
  v=VM(apk);v.recording_sources=[(6,6)];v.press(119,2000);v.view=O('session');v.press(200082,2000);v.view=None;v.press(119,2000);assert v.sent==[(1,2),(1,3),(1,2)],v.logs
 check('confirm cancel confirm with recognition capture',repeat_background)
 def reason():
  v=VM(apk);v.recording_sources=[(6,7)];v.press(119,2000);assert 'BLOCK: recording client source=6' in v.logs and 'BLOCK: recording effective source=7' in v.logs,v.logs
 check('precise client/effective recording logs',reason)
 for ms in [750,1349,1350,8000,8001]:
  def t(ms=ms):
   v=VM(apk);v.view=O('session');v.press(200082,ms);assert v.sent==([(1,3)] if 1350<=ms<=8000 else []),v.logs
  check(f'cancel hold boundary {ms}',t)
 print(len(results),'actual-Dex mock-path tests passed; no ART / device execution')
if __name__=='__main__':tests(sys.argv[1])
