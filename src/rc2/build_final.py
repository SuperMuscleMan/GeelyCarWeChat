#!/usr/bin/env python3
"""V3 RC2 parked-test candidate. Builds from the actual V3-RC1 APK.
Only modifies classes3.dex (apart from signatures). No OEM control, permission grants or auth bypass."""
from base_emitter import *
import base_emitter as base
# Keep validated nonexported provider; replace its four diagnostic classes with functional bridge.
TAG='L6V3'
base.TAG=TAG
base.S.clear();base.T.clear();base.M.clear();base.F.clear();base.PR.clear();base.classes.clear()
THR='Ljava/lang/Throwable;';base.EX=THR
HAND='Landroid/os/Handler;';LOOP='Landroid/os/Looper;';CLOCK='Landroid/os/SystemClock;';LIST='Ljava/util/List;';VIEW='Landroid/view/View;';AUDIO='Landroid/media/AudioManager;';CAR='Landroid/car/Car;';PROP='Landroid/car/hardware/property/CarPropertyManager;';VALUE='Landroid/car/hardware/CarPropertyValue;';CLASS='Ljava/lang/Class;';INTEGER='Ljava/lang/Integer;';FLOAT='Ljava/lang/Float;';SET='Landroid/provider/Settings;';ACCOUNT='Lcom/tencent/mm/libwxclient/logic/account/a;';UI='Lcom/tencent/mm/voicereco/ui/b;';DISPATCH='Lcom/tencent/car/sdk/hardware/a;';EVENT='Lcom/tencent/car/sdk/hardware/b;';FOCUS='Lcom/tencent/mm/voicereco/a/a;';FIELD='Ljava/lang/reflect/Field;'
E='Lorg/l6/v3diag/KeyTask;';G='Lorg/l6/v3diag/GuardTask;';D='Lorg/l6/v3diag/DispatchTask;';V='Lorg/l6/v3diag/VehicleReader;';AG='Lorg/l6/v3diag/AudioGuard;';REC='Landroid/media/AudioRecordingConfiguration;'
# DEX emitter extensions, fields of int/boolean/long types; all other fields objects.
def get(self,a,b,q):return self.op({'I':0x52,'J':0x53,'Z':0x55}.get(q[2],0x54)|(a<<8)|(b<<12),('f',q))
def put(self,a,b,q):return self.op({'I':0x59,'J':0x5a,'Z':0x5c}.get(q[2],0x5b)|(a<<8)|(b<<12),('f',q))
def catch(self,a,b,c):self.tries.append((a,b,c));t(THR);return self
def ifnz(self,a,l):return self.op(0x39|(a<<8),('branch',l,len(self.ops)))
def cmpbranch(self,op,a,b,l):return self.op(op|(a<<8)|(b<<12),('branch',l,len(self.ops)))
def clsconst(self,a,c):return self.op(0x1c|(a<<8),('t',t(c)))
def cast(self,a,c):return self.op(0x1f|(a<<8),('t',t(c)))
def wide(self,a,v):return self.op(0x18|(a<<8),*[((v>>(16*i))&65535) for i in range(4)])
def sublong(self,a,b,c):return self.op(0x9c|(a<<8),b|(c<<8))
def cmplong(self,a,b,c):return self.op(0x31|(a<<8),b|(c<<8))
def move(self,a,b,obj=False):return self.op((7 if obj else 1)|(a<<8)|(b<<12))
def now(self,a):return self.static(CLOCK,'elapsedRealtime','J',[],[],a)
for n,fn in [('get',get),('put',put),('catch',catch),('ifnz',ifnz),('cmpbranch',cmpbranch),('clsconst',clsconst),('cast',cast),('wide',wide),('sublong',sublong),('cmplong',cmplong),('move',move),('now',now)]:setattr(Code,n,fn)
cls(P,CP);cls(C,OBJ,[CON]);cls(W,OBJ,[RUN]);cls(B,BN);cls(E,OBJ,[RUN]);cls(G,OBJ,[RUN]);cls(D,OBJ,[RUN]);cls(V,OBJ);cls(AG,OBJ)
conn=field(P,'connection',C);cc=field(C,'context',CTX);cb=field(C,'callback',B);remote=field(W,'remote',BI);worker_cb=field(W,'callback',B)
bctx=field(B,'context',CTX);bh=field(B,'handler',HAND);active=field(B,'active','Z');dead=field(B,'dead','Z');pressed=field(B,'pressed','I');down=field(B,'down','J');last=field(B,'last','J');pending=field(B,'pending',G);view=field(B,'pressView',VIEW);cancelPending=field(B,'cancelPending','Z');cancelView=field(B,'cancelView',VIEW)
eb=field(E,'owner',B);ek=field(E,'key','I');ea=field(E,'action','I');et=field(E,'at','J')
gb=field(G,'owner',B);gk=field(G,'key','I');gt=field(G,'at','J');gv=field(G,'view',VIEW);gc=field(G,'cancelled','Z')
dg=field(D,'request',G);dok=field(D,'ok','Z');dt=field(D,'checkedAt','J')
# Set volatile cross-thread activation fields. Other mutable fields owned by the main Handler.
orig_make=base.make_dex
# Use original emitter with an explicit field flag hook by patching the function source.
import inspect
_src=inspect.getsource(orig_make).replace('out+=leb(idx-prev)+leb(1);prev=idx','out+=leb(idx-prev)+leb(0x41 if q in VOLATILE else 1);prev=idx')
base.VOLATILE={active,dead};exec(_src,base.__dict__)
def ct(c,sup,fields=()):
 n=sum(2 if q[2]=='J' else 1 for q in fields);x=Code(c,'<init>','V',[q[2] for q in fields],n+1,0x10001);x.d(sup,'<init>','V',[],[0]);r=1
 for q in fields:x.put(r,0,q);r+=2 if q[2]=='J' else 1
 x.ret()
ct(P,CP);ct(C,OBJ,[cc]);ct(W,OBJ,[remote,worker_cb]);ct(E,OBJ,[eb,ek,ea,et]);ct(G,OBJ,[gb,gk,gt,gv]);ct(D,OBJ,[dg,dok,dt]);ct(V,OBJ)
def log(x,a,b,msg):return x.string(a,TAG).string(b,msg).static(LOG,'i','I',[STR,STR],[a,b])
def err(x,a,b):return x.v(OBJ,'toString',STR,[],[a],b).string(a,TAG).static(LOG,'e','I',[STR,STR],[a,b])
x=Code(B,'<init>','V',[CTX],4,0x10001);x.d(BN,'<init>','V',[],[2]).put(3,2,bctx).static(LOOP,'getMainLooper',LOOP,[],[],0).new(1,HAND).d(HAND,'<init>','V',[LOOP],[1,0]).put(1,2,bh).ret()
# Provider: same lifecycle as the device-verified DIAG, only constructs connection.
x=Code(P,'onCreate','Z',[],8);log(x,0,1,'V3 RC2 START: parked-only native dual-key; recording-source guard');x.label('try').v(CP,'getContext',CTX,[],[7],0).ifz(0,'end').new(2,C).d(C,'<init>','V',[CTX],[2,0]).put(2,7,conn).new(3,I).d(I,'<init>','V',[],[3]).string(4,'com.autolink.hardkeyservice').string(5,'com.autolink.hardkeyservice.HardKeyAdapterService').v(I,'setClassName',I,[STR,STR],[3,4,5]).const(4,1).v(CTX,'bindService','Z',[I,CON,'I'],[0,3,2,4],5).ifz(5,'bad');log(x,0,1,'bindService=true');x.go('end').label('bad');log(x,0,1,'bindService=false');x.label('end').const(0,1).ret(0).label('err').exc(0);err(x,0,1).const(0,1).ret(0).catch('try','end','err')
for n,r,a in [('query',CUR,[URI,SA,STR,SA,STR]),('getType',STR,[URI]),('insert',URI,[URI,CV]),('delete','I',[URI,STR,SA]),('update','I',[URI,CV,STR,SA])]:
 x=Code(P,n,r,a,len(a)+2);x.const(0,0).ret(0,obj=r!='I')
# New callback per service connection; obsolete callback cannot dispatch after disconnect.
x=Code(C,'invalidate','V',[],3);x.get(0,2,cb).ifz(0,'done').const(1,1).put(1,0,dead).const(1,0).put(1,0,active).put(1,0,pressed).put(1,0,pending).put(1,0,view).put(1,2,cb).label('done').ret()
x=Code(C,'onServiceConnected','V',[CN,BI],7);x.v(C,'invalidate','V',[],[4]).get(3,4,cc).new(0,B).d(B,'<init>','V',[CTX],[0,3]).put(0,4,cb).new(1,W).d(W,'<init>','V',[BI,B],[1,6,0]).new(2,TH).d(TH,'<init>','V',[RUN],[2,1]).v(TH,'start','V',[],[2]).ret()
for name in ['onServiceDisconnected','onBindingDied','onNullBinding']:
 x=Code(C,name,'V',[CN],4);x.v(C,'invalidate','V',[],[2]);log(x,0,1,'Binder '+name+'; old callback disabled').ret()
# Register on worker; reply status checked. Old instance stays dead even on late reply.
x=Code(W,'run','V',[],9);x.get(0,8,remote).get(1,8,worker_cb).static(PA,'obtain',PA,[],[],2).static(PA,'obtain',PA,[],[],3).label('try').interface(BI,'getInterfaceDescriptor',STR,[],[0],4).string(5,SERVICE).v(STR,'equals','Z',[OBJ],[5,4],6).ifz(6,'bad').v(PA,'writeInterfaceToken','V',[STR],[2,5]).v(PA,'writeStrongBinder','V',[BI],[2,1]).const(4,1).const(5,0).interface(BI,'transact','Z',['I',PA,PA,'I'],[0,4,2,3,5],6).ifz(6,'bad').v(PA,'readException','V',[],[3]).get(6,1,dead).ifnz(6,'end').const(6,1).put(6,1,active);log(x,4,5,'Binder registration returned OK');x.go('end').label('bad');log(x,4,5,'Binder register failed / descriptor mismatch');x.label('end').go('clean').label('err').exc(4);err(x,4,5).label('clean').v(PA,'recycle','V',[],[2]).v(PA,'recycle','V',[],[3]).ret().catch('try','end','err')
# Binder pool threads only decode and timestamp, then post a task. Never consume OEM events.
x=Code(B,'onTransact','Z',['I',PA,PA,'I'],14,4) # p0=9,p1=10,p2=11,p3=12,p4=13
x.const(0,1598968902).ifeq(10,0,'descriptor').const(0,1).ifeq(10,0,'event').const(0,2).ifeq(10,0,'event').const(0,3).ifeq(10,0,'event').sup(BN,'onTransact','Z',['I',PA,PA,'I'],[9,10,11,12,13],0).ret(0)
x.label('descriptor').string(0,CALLBACK).v(PA,'writeString','V',[STR],[12,0]).const(0,1).ret(0)
x.label('event').string(0,CALLBACK).v(PA,'enforceInterface','V',[STR],[11,0]).v(PA,'readInt','I',[],[11],2).const(3,119).ifeq(2,3,'post').const(3,200082).ifeq(2,3,'post').go('reply')
# constructor has 6 words (receiver + owner+key+action+long); use invoke-range with contiguous v0..v5
x.label('post').get(3,9,active).ifz(3,'reply').get(3,9,dead).ifnz(3,'reply').now(4).new(0,E).move(1,9,True).move(3,10);x.outs=max(x.outs,6);x.op(0x76|(6<<8),('m',m(E,'<init>','V',B,'I','I','J')),0).get(1,9,bh).v(HAND,'post','Z',[RUN],[1,0]);x.label('reply').v(PA,'writeNoException','V',[],[12]).const(0,0).v(PA,'writeInt','V',['I'],[12,0]).const(0,1).ret(0)
# clear current press, main thread only
x=Code(B,'clearPress','V',[],4);x.const(0,0).put(0,3,pressed).put(0,3,view).wide(0,0).put(0,3,down).ret()
# Main queue task: reject stale or overlapping gestures; snapshot native view at DOWN, require same at UP.
x=Code(E,'run','V',[],16);# p0=v15
# explicit zero register for cmp; if-ltz 0x3a, if-gtz 0x3c.
x.get(0,15,eb).get(1,0,active).ifz(1,'done').get(1,0,dead).ifnz(1,'done').get(1,15,ea).get(2,0,pending).ifz(2,'noPending').const(9,2).ifeq(1,9,'done').const(9,1).put(9,2,gc).go('clear').label('noPending').const(2,3).ifeq(1,2,'clear').get(2,15,ek).get(3,15,et).now(5).sublong(5,5,3).wide(7,500).cmplong(9,5,7).op(0x3c|(9<<8),('branch','clear',len(x.ops))).wide(7,0).cmplong(9,5,7).op(0x3a|(9<<8),('branch','clear',len(x.ops))).const(9,1).ifeq(1,9,'down').const(9,2).ifeq(1,9,'up').go('clear')
x.label('down').get(9,0,pressed).ifz(9,'newdown').ifeq(9,2,'done').go('clear').label('newdown').label('try').static(UI,'acd',UI,[],[],9).ifz(9,'clear').v(UI,'getCurrentView',VIEW,[],[9],9).put(9,0,view).put(2,0,pressed).put(3,0,down);log(x,10,11,'DOWN accepted; waiting for UP');x.go('done')
x.label('up').get(9,0,pressed).ifeq(9,2,'clear',True).get(5,0,down).sublong(5,3,5).wide(7,1500).cmplong(9,5,7).op(0x3a|(9<<8),('branch','clear',len(x.ops))).wide(7,8000).cmplong(9,5,7).op(0x3c|(9<<8),('branch','clear',len(x.ops))).get(5,0,last).sublong(5,3,5).wide(7,350).cmplong(9,5,7).op(0x3a|(9<<8),('branch','clear',len(x.ops))).static(UI,'acd',UI,[],[],9).ifz(9,'clear').v(UI,'getCurrentView',VIEW,[],[9],9).get(10,0,view).ifeq(9,10,'clear',True)
# G ctor via invoke-range: v8=req,v9=B,v10=key,v11-v12=timestamp,v13=view. Preserve B v0, timestamp v3/4.
x.new(8,G).move(13,9,True).move(9,0,True).move(10,2).op(0x04|(11<<8)|(3<<12));x.outs=max(x.outs,6);x.op(0x76|(6<<8),('m',m(G,'<init>','V',B,'I','J',VIEW)),8).put(8,0,pending).v(B,'clearPress','V',[],[0]).new(1,TH).d(TH,'<init>','V',[RUN],[1,8]).v(TH,'start','V',[],[1]);log(x,10,11,'LONG accepted; checking parked state');x.go('done').label('clear').v(B,'clearPress','V',[],[0]);log(x,10,11,'IGNORE: short, stale, cancelled or overlapping gesture');x.label('end').go('done').label('err').exc(1);err(x,1,2).const(1,0).put(1,0,pending).v(B,'clearPress','V',[],[0]).label('done').ret().catch('try','end','err')
# VehicleReader reads only platform car properties, never writes. Unsupported -> exception -> no dispatch.
x=Code(V,'parked','Z',[CTX],14,9) # static p0=v13
x.static(CAR,'createCar',CAR,[CTX],[13],0).ifz(0,'badnull').label('try').v(CAR,'isConnected','Z',[],[0],1).ifz(1,'bad').string(1,'property').v(CAR,'getCarManager',OBJ,[STR],[0,1],1).ifz(1,'bad').cast(1,PROP).static(V,'gearParked','Z',[PROP],[1],2).ifz(2,'bad').clsconst(2,FLOAT).const(3,291504647).const(4,0).v(PROP,'getProperty',VALUE,[CLASS,'I','I'],[1,2,3,4],5).ifz(5,'bad').v(VALUE,'getStatus','I',[],[5],6).ifnz(6,'bad').v(VALUE,'getValue',OBJ,[],[5],6).ifz(6,'bad').cast(6,FLOAT).v(FLOAT,'floatValue','F',[],[6],6).const(7,0).op(0x2d|(8<<8),6|(7<<8)).ifnz(8,'bad').v(VALUE,'getTimestamp','J',[],[5],6).static(CLOCK,'elapsedRealtimeNanos','J',[],[],8).sublong(8,8,6).wide(10,2000000000).cmplong(12,8,10).op(0x3c|(12<<8),('branch','bad',len(x.ops))).wide(10,0).cmplong(12,8,10).op(0x3a|(12<<8),('branch','bad',len(x.ops))).static(V,'gearParked','Z',[PROP],[1],2).ifz(2,'bad').const(2,1);log(x,3,4,'VehicleReader: P gear and fresh zero speed');x.go('cleanup').label('bad').const(2,0).label('end').go('cleanup').label('err').exc(3);err(x,3,4).const(2,0).label('cleanup').v(CAR,'disconnect','V',[],[0]).ret(2).label('badnull').const(2,0).ret(2).catch('try','end','err')
x=Code(V,'gearParked','Z',[PROP],7,9);x.clsconst(0,INTEGER).const(1,289408000).const(2,0).v(PROP,'getProperty',VALUE,[CLASS,'I','I'],[6,0,1,2],3).ifz(3,'no').v(VALUE,'getStatus','I',[],[3],4).ifnz(4,'no').v(VALUE,'getValue',OBJ,[],[3],4).ifz(4,'no').cast(4,INTEGER).v(INTEGER,'intValue','I',[],[4],4).const(5,4).ifeq(4,5,'yes').label('no').const(0,0).ret(0).label('yes').const(0,1).ret(0)
# Guard worker always sends result, catches missing car library / security exception.
x=Code(G,'run','V',[],10);x.const(0,0).label('try').get(1,9,gb).get(2,1,bctx).static(V,'parked','Z',[CTX],[2],0).label('end').go('post').label('err').exc(1);err(x,1,2).const(0,0).label('post').now(3).new(5,D).d(D,'<init>','V',[G,'Z','J'],[5,9,0,3,4]).get(1,9,gb).get(2,1,bh).v(HAND,'post','Z',[RUN],[2,5]).ret().catch('try','end','err')
# AudioGuard: read-only checks. A single source 6 is a candidate, not proof of idle DuerOS.
# Do not acquire audio focus or record here. Native WeChat and OEM policy arbitrate actual resources.
x=Code(AG,'confirmAllowed','Z',[AUDIO],8,9) # p0=v7
x.label('try').v(AUDIO,'isMicrophoneMute','Z',[],[7],0).ifnz(0,'muted').v(AUDIO,'getActiveRecordingConfigurations',LIST,[],[7],0).ifz(0,'unknown').interface(LIST,'size','I',[],[0],1).ifz(1,'empty').const(2,1).ifeq(1,2,'one').go('multiple')
x.label('one').const(1,0).interface(LIST,'get',OBJ,['I'],[0,1],2).ifz(2,'unknown').cast(2,REC).v(REC,'getClientAudioSource','I',[],[2],3).v(REC,'getAudioSource','I',[],[2],4).const(5,6).ifeq(3,5,'effective').go('other').label('effective').ifeq(4,5,'candidate').go('other')
x.label('candidate');log(x,0,1,'AUDIO: one VOICE_RECOGNITION client; defer to native audio policy');x.const(0,1).ret(0).label('empty');log(x,0,1,'AUDIO: no active recording');x.const(0,1).ret(0)
x.label('other').static(INTEGER,'toString',STR,['I'],[3],0).string(1,'BLOCK: recording client source=').v(STR,'concat',STR,[STR],[1,0],1).string(0,TAG).static(LOG,'i','I',[STR,STR],[0,1]);x.static(INTEGER,'toString',STR,['I'],[4],0).string(1,'BLOCK: recording effective source=').v(STR,'concat',STR,[STR],[1,0],1).string(0,TAG).static(LOG,'i','I',[STR,STR],[0,1]);x.go('deny')
x.label('multiple');log(x,0,1,'BLOCK: multiple recording clients');x.go('deny').label('muted');log(x,0,1,'BLOCK: microphone muted');x.go('deny').label('unknown');log(x,0,1,'BLOCK: recording configuration unavailable');x.label('deny').const(0,0).label('end').ret(0).label('err').exc(2);err(x,2,3);log(x,0,1,'BLOCK: recording query exception');x.const(0,0).ret(0).catch('try','end','err')
# Dispatch only on main thread, same native view, authenticated, parked evidence fresh, overlay permission, native readiness and audio checks.
x=Code(D,'run','V',[],16);x.get(0,15,dg).get(1,0,gb).get(2,1,pending).ifeq(0,2,'done',True).const(2,0).put(2,1,pending).get(2,0,gc).ifnz(2,'done').get(2,1,dead).ifnz(2,'done').get(2,1,active).ifz(2,'done').get(2,15,dok).ifz(2,'parkfail').now(3).get(5,15,dt).sublong(5,3,5).wide(7,350).cmplong(9,5,7).op(0x3c|(9<<8),('branch','parkfail',len(x.ops))).wide(7,0).cmplong(9,5,7).op(0x3a|(9<<8),('branch','parkfail',len(x.ops))).get(5,0,gt).sublong(5,3,5).wide(7,2000).cmplong(9,5,7).op(0x3c|(9<<8),('branch','parkfail',len(x.ops))).wide(7,0).cmplong(9,5,7).op(0x3a|(9<<8),('branch','parkfail',len(x.ops)))
x.label('try').get(2,1,bctx).static(SET,'canDrawOverlays','Z',[CTX],[2],9).ifz(9,'overlayfail').static(ACCOUNT,'yt','Z',[],[],9).ifz(9,'accountfail').static(UI,'acd',UI,[],[],9).ifz(9,'statefail').v(UI,'getCurrentView',VIEW,[],[9],9).get(10,0,gv).ifeq(9,10,'statefail',True).get(11,0,gk).const(12,200082).ifeq(11,12,'cancelcheck').go('audio')
x.label('cancelcheck').ifz(9,'statefail') # cancel only when native view exists; no unrelated CarStateEvent on idle
x.label('audio').string(10,'audio').v(CTX,'getSystemService',OBJ,[STR],[2,10],10).ifz(10,'audioServiceFail').cast(10,AUDIO).v(AUDIO,'getMode','I',[],[10],12).ifnz(12,'modefail').const(12,200082).ifeq(11,12,'send')
# Confirm only with compatible recording configuration and (for new session) native focus flag false.
x.static(AG,'confirmAllowed','Z',[AUDIO],[10],12).ifz(12,'done').get(12,1,cancelPending).ifz(12,'checknew').get(12,1,cancelView).ifeq(9,12,'releasefail').go('focuscheck').label('checknew').ifnz(9,'send').label('focuscheck').clsconst(10,FOCUS).string(12,'fKp').v(CLASS,'getDeclaredField',FIELD,[STR],[10,12],10).const(12,1).v(FIELD,'setAccessible','V',['Z'],[10,12]).const(12,0).v(FIELD,'getBoolean','Z',[OBJ],[10,12],12).ifnz(12,'focusfail').const(12,0).put(12,1,cancelPending).put(12,1,cancelView)
x.label('send').static(DISPATCH,'nG',DISPATCH,[],[],10).ifz(10,'statefail').get(12,10,f(DISPATCH,'aAo',LIST)).ifz(12,'statefail').interface(LIST,'isEmpty','Z',[],[12],12).ifnz(12,'statefail').new(12,EVENT).d(EVENT,'<init>','V',[],[12]).const(13,1).put(13,12,f(EVENT,'aAp','I')).const(13,200082).ifeq(11,13,'cancel').const(13,2).go('confirmLog').label('cancel').const(13,1).put(13,1,cancelPending).put(9,1,cancelView).const(13,3);log(x,6,7,'DISPATCH CANCEL (1,3)');x.go('dispatch').label('confirmLog');log(x,6,7,'DISPATCH CONFIRM (1,2)');x.label('dispatch').put(13,12,f(EVENT,'aAq','I')).now(3).put(3,1,last).v(DISPATCH,'a','V',[EVENT],[10,12]);log(x,6,7,'NATIVE DISPATCH returned (not proof of recognition/release)');x.go('done')
for label,msg in [('overlayfail','BLOCK: overlay permission'),('accountfail','BLOCK: account not logged in'),('statefail','BLOCK: native view/session changed or listener unavailable'),('audioServiceFail','BLOCK: audio service unavailable'),('modefail','BLOCK: non-normal audio mode'),('releasefail','BLOCK: previous cancel view still active'),('focusfail','BLOCK: native record focus still held')]:x.label(label);log(x,6,7,msg);x.go('done')
x.label('end').go('done').label('err').exc(6);err(x,6,7).const(6,1).put(6,1,dead);log(x,6,7,'FAULT: adapter disabled until process restart');x.go('done').label('parkfail');log(x,6,7,'BLOCK: parked evidence unavailable, moving or stale');x.label('done').ret().catch('try','end','err')

def manifest_update(b):
 # Append only optional Android car library and two read permissions to existing verified manifest.
 ps=next(p for t,hs,n,p in chunks(b,8,len(b)) if t==1);size=u(b,ps+4);assert u(b,ps+12)==0 and u(b,ps+16)==0
 strings=pool(b,ps);n=len(strings);offsets=[u(b,ps+28+4*i) for i in range(n)];data=bytearray(b[ps+u(b,ps+20):ps+size]);old=list(strings)
 def idx(x):
  if x not in strings:strings.append(x);offsets.append(len(data));v=x.encode('utf-16le');data.extend(H(len(v)//2)+v+b'\0\0')
  return strings.index(x)
 ns=idx('http://schemas.android.com/apk/res/android');name=idx('name');req=idx('required')
 def node(tag,attrs):
  tag=idx(tag);body=b''.join(st.pack('<IIIHBBI',ns,k,raw,8,0,typ,val) for k,raw,typ,val in sorted(attrs));return st.pack('<HHIIIIIHHHHHH',0x102,16,36+len(body),1,0xffffffff,0xffffffff,tag,20,20,len(attrs),0,0,0)+body+st.pack('<HHIIIII',0x103,16,24,1,0xffffffff,0xffffffff,tag)
 def perm(p):i=idx(p);return node('uses-permission',[(name,i,3,i)])
 perms=perm('android.car.permission.CAR_POWERTRAIN')+perm('android.car.permission.CAR_SPEED');i=idx('android.car');lib=node('uses-library',[(name,i,3,i),(req,0xffffffff,18,0)])
 data.extend(bytes(-len(data)%4));newpool=st.pack('<HHIIIIII',1,28,28+4*len(strings)+len(data),len(strings),0,0,28+4*len(strings),0)+b''.join(U(x) for x in offsets)+data
 q=next(p for t,hs,n,p in chunks(b,8,len(b)) if t==0x102 and old[u(b,p+20)]=='application');r=next(p for t,hs,n,p in chunks(b,8,len(b)) if t==0x103 and old[u(b,p+20)]=='application')
 out=bytearray(b[:ps]+newpool+b[ps+size:q]+perms+b[q:r]+lib+b[r:]);out[4:8]=U(len(out));return bytes(out)
if __name__=='__main__':
 src,out=sys.argv[1:3];assert pathlib.Path(src).name=='wechat_car_L6_V3_RC1.apk'
 with zipfile.ZipFile(src) as a,zipfile.ZipFile(out,'w') as b:
  for i in a.infolist():
   if i.filename.startswith('META-INF/') and i.filename.upper().endswith(('.MF','.SF','.RSA','.DSA','.EC')):continue
   data=a.read(i)
   if i.filename=='classes3.dex':data=base.make_dex()
   b.writestr(copy.copy(i),data)
 print(out)
