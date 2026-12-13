#!/usr/bin/env python3
# Standalone DEX/AXML emitter for this small diagnostic; no Android SDK required.
import struct as st, hashlib, zlib, zipfile, sys, pathlib
P=pathlib.Path(__file__).resolve().parent
U=lambda x:st.pack('<I',x); H=lambda x:st.pack('<H',x&65535)
def leb(x):
 b=bytearray()
 while x>=128:b.append((x&127)|128);x>>=7
 b.append(x);return bytes(b)
S=set(); T=set(); M=set(); F=set(); PR=set(); classes={}
def s(x):S.add(x);return x
def t(x):T.add(x);s(x);return x
def m(c,n,r,*a):
 for x in (c,r,*a):t(x)
 s(n); p=(r,tuple(a));PR.add(p);s(''.join(x[0] if x[0] not in '[L' else 'L' for x in (r,*a)));q=(c,n,p);M.add(q);return q
def f(c,n,typ):t(c);t(typ);s(n);q=(c,n,typ);F.add(q);return q
def cls(c,sup,interfaces=()):
 t(c);t(sup);[t(x) for x in interfaces];classes[c]=[sup,tuple(interfaces),[],[]]
def field(c,n,typ):q=f(c,n,typ);classes[c][2].append(q);return q
class Code:
 def __init__(self,c,n,r,args,regs,flags=1):
  self.q=m(c,n,r,*args);self.regs=regs;self.ins=len(args)+(0 if flags&8 else 1);self.flags=flags;self.ops=[];self.labels={};self.tries=[];self.outs=0;classes[c][3].append(self)
 def op(self,*w):self.ops.extend(w);return self
 def label(self,n):self.labels[n]=len(self.ops);return self
 def string(self,a,x):return self.op(0x1a|(a<<8),('s',s(x)))
 def const(self,a,x):return self.op(0x14|(a<<8),x&65535,(x>>16)&65535)
 def new(self,a,x):return self.op(0x22|(a<<8),('t',t(x)))
 def mv(self,a,b):return self.op(7|(a<<8)|(b<<12))
 def res(self,a,kind='L'):return self.op((0x0c if kind=='L' else 0x0a)|(a<<8))
 def invoke(self,op,c,n,r,args,rs,res=None):
  assert len(rs)<=5 and all(0<=x<16 for x in rs); self.outs=max(self.outs,len(rs)); q=m(c,n,r,*args); rr=rs+[0]*(5-len(rs));self.op(op|(len(rs)<<12)|(rr[4]<<8),('m',q),sum(rr[i]<<(4*i) for i in range(4)))
  if res is not None:self.res(res,'L' if r.startswith(('L','[')) else 'I')
  return self
 def v(self,c,n,r,args,rs,res=None):return self.invoke(0x6e,c,n,r,args,rs,res)
 def d(self,c,n,r,args,rs,res=None):return self.invoke(0x70,c,n,r,args,rs,res)
 def sup(self,c,n,r,args,rs,res=None):return self.invoke(0x6f,c,n,r,args,rs,res)
 def static(self,c,n,r,args,rs,res=None):return self.invoke(0x71,c,n,r,args,rs,res)
 def interface(self,c,n,r,args,rs,res=None):return self.invoke(0x72,c,n,r,args,rs,res)
 def get(self,a,b,q):return self.op((0x55 if q[2]=='Z' else 0x54)|(a<<8)|(b<<12),('f',q))
 def put(self,a,b,q):return self.op((0x5c if q[2]=='Z' else 0x5b)|(a<<8)|(b<<12),('f',q))
 def ifz(self,a,l,neq=False):return self.op((0x39 if neq else 0x38)|(a<<8),('branch',l,len(self.ops)))
 def ifeq(self,a,b,l,neq=False):return self.op((0x33 if neq else 0x32)|(a<<8)|(b<<12),('branch',l,len(self.ops)))
 def go(self,l):return self.op(0x29,('branch',l,len(self.ops)))
 def ret(self,a=None):return self.op(0x0e if a is None else 0x0f|(a<<8))
 def catch(self,start,end,handler):self.tries.append((start,end,handler));t('Ljava/lang/Exception;');return self
 def exception(self,a):return self.op(0x0d|(a<<8))
A='Lorg/l6/keyprobe/MainActivity;'; R='Lorg/l6/keyprobe/Receiver;'; C='Lorg/l6/keyprobe/Connection;'; B='Lorg/l6/keyprobe/Callback;'; J='Lorg/l6/keyprobe/UiLine;'
ACT='Landroid/app/Activity;'; CTX='Landroid/content/Context;'; TV='Landroid/widget/TextView;'; VIEW='Landroid/view/View;'; SC='Landroid/widget/ScrollView;'; STR='Ljava/lang/String;'; CS='Ljava/lang/CharSequence;'; I='Landroid/content/Intent;'; IF='Landroid/content/IntentFilter;'; BR='Landroid/content/BroadcastReceiver;'; CON='Landroid/content/ServiceConnection;'; CN='Landroid/content/ComponentName;'; BI='Landroid/os/IBinder;'; BN='Landroid/os/Binder;'; PA='Landroid/os/Parcel;'; RUN='Ljava/lang/Runnable;'; OBJ='Ljava/lang/Object;'; LOG='Landroid/util/Log;'; EX='Ljava/lang/Exception;'
ACTION='ecarx.intent.action.ECARX_KEY_RVOICEASSIST_EVENT'; KEY='ecarx.extra.ECARX_KEY_EVENT_TYPE'; ACTIONTYPE='ecarx.extra.ECARX_KEY_ACTION_TYPE'; SERVICE='com.autolink.adapterbinder.IHardKeyService'; CALLBACK='com.autolink.adapterbinder.IHardKeyCallback'; TAG='L6KeyProbe'
cls(A,ACT);cls(R,BR);cls(C,OBJ,[CON]);cls(B,BN);cls(J,OBJ,[RUN]);
text=field(A,'text',TV); scroll=field(A,'scroll',SC); receiver=field(A,'receiver',R); conn=field(A,'connection',C); callback=field(A,'callback',B); remote=field(A,'remote',BI); bound=field(A,'bound','Z'); registered=field(A,'registered','Z'); listening=field(A,'listening','Z'); active=field(A,'active','Z');
ro=field(R,'owner',A);co=field(C,'owner',A);bo=field(B,'owner',A);jo=field(J,'owner',A);jm=field(J,'message',STR)
def ctor(c,sup,fields=[]):
 a=[x[2] for x in fields]; x=Code(c,'<init>','V',a,1+len(a),0x10001);x.d(sup,'<init>','V',[],[0]);
 for i,q in enumerate(fields,1):x.put(i,0,q)
 x.ret()
ctor(A,ACT);ctor(R,BR,[ro]);ctor(C,OBJ,[co]);ctor(B,BN,[bo]);ctor(J,OBJ,[jo,jm]);
# 6 registers, p0=v4 p1=v5. Build a simple scrollable UI.
x=Code(A,'onCreate','V',['Landroid/os/Bundle;'],6,4);x.sup(ACT,'onCreate','V',['Landroid/os/Bundle;'],[4,5]);x.new(0,TV).d(TV,'<init>','V',[CTX],[0,4]).put(0,4,text);x.const(1,0xff17212b).v(TV,'setTextColor','V',['I'],[0,1]);x.const(1,0x41e00000).v(TV,'setTextSize','V',['F'],[0,1]);x.const(1,24).v(VIEW,'setPadding','V',['I','I','I','I'],[0,1,1,1,1]);x.string(1,'L6KeyProbe 0.1\nG733 voice key 200231 | PARKED TEST ONLY\nBroadcast + Binder (passive). Back/Home stops listening.\nNo microphone, network or overlay permissions.\n--------------------\n').v(TV,'setText','V',[CS],[0,1]);x.new(2,SC).d(SC,'<init>','V',[CTX],[2,4]).put(2,4,scroll);x.const(3,0xfff5f7fa).v(VIEW,'setBackgroundColor','V',['I'],[2,3]);x.v(SC,'addView','V',[VIEW],[2,0]);x.v(ACT,'setContentView','V',[VIEW],[4,2]).ret()
# log() posts a runnable to UI. All UI access stays on main thread.
x=Code(A,'log','V',[STR],5);x.string(0,TAG).static(LOG,'i','I',[STR,STR],[0,4]);x.new(1,J).d(J,'<init>','V',[A,STR],[1,3,4]);x.v(ACT,'runOnUiThread','V',[RUN],[3,1]).ret()
x=Code(J,'run','V',[],7);x.get(0,6,jo).get(1,0,active).ifz(1,'done');x.get(1,0,text);x.v(TV,'length','I',[],[1],2).const(3,8000).op(0x36|(3<<8)|(2<<12),('branch','append',len(x.ops)));x.string(2,'--- older entries cleared ---\n').v(TV,'setText','V',[CS],[1,2]);x.label('append').new(2,'Ljava/util/Date;').d('Ljava/util/Date;','<init>','V',[],[2]).v('Ljava/util/Date;','toString',STR,[],[2],3);x.string(4,' | ').v(STR,'concat',STR,[STR],[3,4],3);x.get(4,6,jm).v(STR,'concat',STR,[STR],[3,4],3).string(4,'\n').v(STR,'concat',STR,[STR],[3,4],3).v(TV,'append','V',[CS],[1,3]);x.label('done').ret()
# start/stop registration. Keep the broadcast and binding independent even if one fails.
x=Code(A,'onStart','V',[],3,4);x.sup(ACT,'onStart','V',[],[2]).const(0,1).put(0,2,active).string(0,'=== session START ===').v(A,'log','V',[STR],[2,0]).v(A,'startBroadcast','V',[],[2]).v(A,'startBinder','V',[],[2]).ret()
x=Code(A,'startBroadcast','V',[],6);x.label('try').new(0,R).d(R,'<init>','V',[A],[0,5]).put(0,5,receiver);x.new(1,IF).string(2,ACTION).d(IF,'<init>','V',[STR],[1,2]).string(2,'android.intent.category.DEFAULT').v(IF,'addCategory','V',[STR],[1,2]);x.v(CTX,'registerReceiver',I,[BR,IF],[5,0,1]);x.const(3,1).put(3,5,listening).string(2,'Broadcast listener registered').v(A,'log','V',[STR],[5,2]).label('end').ret();x.label('err').exception(0).v(OBJ,'toString',STR,[],[0],1).string(2,'Broadcast register failed: ').v(STR,'concat',STR,[STR],[2,1],2).v(A,'log','V',[STR],[5,2]).ret().catch('try','end','err')
x=Code(A,'startBinder','V',[],7);x.label('try').new(0,B).d(B,'<init>','V',[A],[0,6]).put(0,6,callback);x.new(1,C).d(C,'<init>','V',[A],[1,6]).put(1,6,conn);x.new(2,I).d(I,'<init>','V',[],[2]).string(3,'com.autolink.hardkeyservice').string(4,'com.autolink.hardkeyservice.HardKeyAdapterService').v(I,'setClassName',I,[STR,STR],[2,3,4]);x.const(3,1).v(CTX,'bindService','Z',[I,CON,'I'],[6,2,1,3],4).put(4,6,bound).ifz(4,'failed');x.string(2,'Binder bindService=true (awaiting connection)').go('status').label('failed').string(2,'Binder bindService=false').label('status').v(A,'log','V',[STR],[6,2]).label('end').ret();x.label('err').exception(0).v(OBJ,'toString',STR,[],[0],1).string(2,'Binder bind failed: ').v(STR,'concat',STR,[STR],[2,1],2).v(A,'log','V',[STR],[6,2]).ret().catch('try','end','err')
x=Code(A,'onStop','V',[],2,4);x.const(0,0).put(0,1,active).v(A,'stopBinder','V',[],[1]).v(A,'stopBroadcast','V',[],[1]).string(0,'=== session STOP ===').v(A,'log','V',[STR],[1,0]).sup(ACT,'onStop','V',[],[1]).ret()
x=Code(A,'stopBroadcast','V',[],4);x.get(0,3,listening).ifz(0,'done').const(0,0).put(0,3,listening).get(1,3,receiver);x.label('try').v(CTX,'unregisterReceiver','V',[BR],[3,1]).label('end').go('done');x.label('err').exception(0).v(OBJ,'toString',STR,[],[0],1).v(A,'log','V',[STR],[3,1]);x.label('done').ret().catch('try','end','err')
x=Code(A,'stopBinder','V',[],5);x.get(0,4,registered).ifz(0,'unbind');x.const(1,2).v(A,'transactCallback','Z',['I'],[4,1],2).ifz(2,'unregfail').string(3,'Binder unregister transaction OK').go('unreglog').label('unregfail').string(3,'Binder unregister failed; force-stop probe if callbacks persist').label('unreglog').v(A,'log','V',[STR],[4,3]);x.label('unbind').const(0,0).put(0,4,registered).put(0,4,remote);x.get(1,4,bound).ifz(1,'done').put(0,4,bound).get(1,4,conn);x.label('try').v(CTX,'unbindService','V',[CON],[4,1]).label('end').go('done');x.label('err').exception(0).v(OBJ,'toString',STR,[],[0],1).v(A,'log','V',[STR],[4,1]);x.label('done').ret().catch('try','end','err')
# Binder transaction codes are taken from vehicle APK, descriptor checked before sending.
x=Code(A,'transactCallback','Z',['I'],10);x.const(6,0).get(0,8,remote).ifz(0,'return');x.static(PA,'obtain',PA,[],[],1).static(PA,'obtain',PA,[],[],2);x.label('try').interface(BI,'getInterfaceDescriptor',STR,[],[0],3).string(4,SERVICE).v(STR,'equals','Z',[OBJ],[4,3],5).ifz(5,'mismatch');x.v(PA,'writeInterfaceToken','V',[STR],[1,4]);x.get(3,8,callback).v(PA,'writeStrongBinder','V',[BI],[1,3]);x.const(4,0).interface(BI,'transact','Z',['I',PA,PA,'I'],[0,9,1,2,4],5).ifz(5,'unsupported');x.v(PA,'readException','V',[],[2]);x.const(6,1).go('cleanup');x.label('mismatch').string(3,'Binder descriptor mismatch; no transaction sent').v(A,'log','V',[STR],[8,3]).go('cleanup');x.label('unsupported').string(3,'Binder transaction returned false').v(A,'log','V',[STR],[8,3]);x.label('end').go('cleanup');x.label('err').exception(3).v(OBJ,'toString',STR,[],[3],4).string(3,'Binder transaction failed: ').v(STR,'concat',STR,[STR],[3,4],3).v(A,'log','V',[STR],[8,3]);x.label('cleanup').v(PA,'recycle','V',[],[1]).v(PA,'recycle','V',[],[2]);x.label('return').ret(6).catch('try','end','err')
x=Code(C,'onServiceConnected','V',[CN,BI],7);x.get(0,4,co).get(1,0,active).ifz(1,'done').get(1,0,conn).ifeq(1,4,'done',True).put(6,0,remote).const(1,1).v(A,'transactCallback','Z',['I'],[0,1],2).put(2,0,registered).ifz(2,'failed').string(3,'Binder register transaction OK (awaiting key events)').go('log').label('failed').string(3,'Binder register failed').label('log').v(A,'log','V',[STR],[0,3]);x.label('done').ret()
x=Code(C,'onServiceDisconnected','V',[CN],4);x.get(0,2,co).const(1,0).put(1,0,remote).put(1,0,registered).string(1,'Binder disconnected').v(A,'log','V',[STR],[0,1]).ret()
x=Code(R,'onReceive','V',[CTX,I],8);x.string(0,KEY).const(1,-1).v(I,'getIntExtra','I',[STR,'I'],[7,0,1],2).const(3,200231).ifeq(2,3,'done',True);x.string(0,ACTIONTYPE).v(I,'getIntExtra','I',[STR,'I'],[7,0,1],2).static('Ljava/lang/Integer;','toString',STR,['I'],[2],0).string(1,'BROADCAST key=200231 action=').v(STR,'concat',STR,[STR],[1,0],1).get(3,5,ro).v(A,'log','V',[STR],[3,1]);x.label('done').ret()
# Raw Binder callback. Handles descriptor and exact 1/2/3 messages only; returns false (not consumed).
x=Code(B,'onTransact','Z',['I',PA,PA,'I'],10,4);# p0=5,p1=6,p2=7,p3=8,p4=9
x.const(0,1598968902).ifeq(6,0,'descriptor').const(0,1).ifeq(6,0,'down').const(0,2).ifeq(6,0,'up').const(0,3).ifeq(6,0,'cancel').sup(BN,'onTransact','Z',['I',PA,PA,'I'],[5,6,7,8,9],0).ret(0)
x.label('descriptor').string(1,CALLBACK).v(PA,'writeString','V',[STR],[8,1]).const(0,1).ret(0)
x.label('down').string(1,'BINDER key=200231 DOWN').go('event').label('up').string(1,'BINDER key=200231 UP').go('event').label('cancel').string(1,'BINDER key=200231 CANCEL')
x.label('event').string(0,CALLBACK).v(PA,'enforceInterface','V',[STR],[7,0]).v(PA,'readInt','I',[],[7],2).const(3,200231).ifeq(2,3,'reply',True).get(4,5,bo).get(0,4,active).ifz(0,'reply').get(0,4,callback).ifeq(0,5,'reply',True).v(A,'log','V',[STR],[4,1]);x.label('reply').v(PA,'writeNoException','V',[],[8]).const(0,0).v(PA,'writeInt','V',['I'],[8,0]).const(0,1).ret(0)
# DEX serialization: sorted IDs, aligned code/type lists, explicit map items.
def make_dex():
 ss=sorted(S);si={x:i for i,x in enumerate(ss)};tt=sorted(T,key=si.get);ti={x:i for i,x in enumerate(tt)};pp=sorted(PR,key=lambda x:(ti[x[0]],tuple(ti[y] for y in x[1])));pi={x:i for i,x in enumerate(pp)};ff=sorted(F,key=lambda x:(ti[x[0]],si[x[1]],ti[x[2]]));fi={x:i for i,x in enumerate(ff)};mm=sorted(M,key=lambda x:(ti[x[0]],si[x[1]],pi[x[2]]));mi={x:i for i,x in enumerate(mm)};cc=sorted(classes,key=ti.get)
 sizes=[(1,4,len(ss)),(2,4,len(tt)),(3,12,len(pp)),(4,8,len(ff)),(5,8,len(mm)),(6,32,len(cc))]; off=112;ids={};maps=[(0,1,0)]
 for typ,sz,n in sizes:ids[typ]=off;maps.append((typ,n,off));off+=sz*n
 dataoff=off;b=bytearray(off)
 def align():b.extend(bytes(-len(b)%4))
 def section(typ,items,fn,aligned=False):
  if not items:return {}
  result={}
  for item in items:
   if aligned:align()
   result[item]=len(b);b.extend(fn(item))
  maps.append((typ,len(items),next(iter(result.values()))));return result
 tls=sorted({a for _,a in pp if a}|{v[1] for v in classes.values() if v[1]},key=lambda a:tuple(ti[x] for x in a));tl=section(0x1001,tls,lambda a:U(len(a))+b''.join(H(ti[x]) for x in a),True)
 strloc=section(0x2002,ss,lambda x:leb(len(x.encode('utf-16-le'))//2)+x.encode('utf-8')+b'\0')
 refs={'s':si,'t':ti,'m':mi,'f':fi}
 def codebytes(c):
  words=[]
  for v in c.ops:
   if isinstance(v,tuple):v=(c.labels[v[1]]-v[2])&65535 if v[0]=='branch' else refs[v[0]][v[1]]
   words.append(v)
  result=st.pack('<HHHHII',c.regs,c.ins,c.outs,len(c.tries),0,len(words))+b''.join(H(v) for v in words)
  if c.tries:
   if len(words)%2:result+=b'\0\0'
   handlers=bytearray(leb(len(c.tries)));tr=[]
   for a,e,h in c.tries:
    tr.append(st.pack('<IHH',c.labels[a],c.labels[e]-c.labels[a],len(handlers)));handlers+=leb(1)+leb(ti[EX])+leb(c.labels[h])
   result+=b''.join(tr)+handlers
  return result
 codes=[x for c in cc for x in classes[c][3]];coff=section(0x2001,codes,codebytes,True)
 def cdata(c):
  _,_,fields,methods=classes[c];fields=sorted(fields,key=fi.get);direct=sorted([x for x in methods if x.flags&0x1000a],key=lambda x:mi[x.q]);virtual=sorted([x for x in methods if x not in direct],key=lambda x:mi[x.q]);out=leb(0)+leb(len(fields))+leb(len(direct))+leb(len(virtual));prev=0
  for q in fields:idx=fi[q];out+=leb(idx-prev)+leb(0x41 if q in (active,callback) else 1);prev=idx
  for arr in (direct,virtual):
   prev=0
   for x in arr:idx=mi[x.q];out+=leb(idx-prev)+leb(x.flags)+leb(coff[x]);prev=idx
  return out
 cd=section(0x2000,cc,cdata);align();mapoff=len(b);maps.append((0x1000,1,mapoff));maps.sort(key=lambda x:x[2]);b.extend(U(len(maps))+b''.join(st.pack('<HHII',typ,0,n,o) for typ,n,o in maps))
 for typ,arr in [(1,[U(strloc[x]) for x in ss]),(2,[U(si[x]) for x in tt]),(3,[st.pack('<III',si[''.join(x[0] if x[0] not in '[L' else 'L' for x in (r,*a))],ti[r],tl.get(a,0)) for r,a in pp]),(4,[st.pack('<HHI',ti[c],ti[y],si[n]) for c,n,y in ff]),(5,[st.pack('<HHI',ti[c],pi[p],si[n]) for c,n,p in mm]),(6,[st.pack('<8I',ti[c],1,ti[classes[c][0]],tl.get(classes[c][1],0),0xffffffff,0,cd[c],0) for c in cc])]:
  v=b''.join(arr);b[ids[typ]:ids[typ]+len(v)]=v
 b[:8]=b'dex\n035\0';b[32:112]=st.pack('<20I',len(b),112,0x12345678,0,0,mapoff,*[x for typ,sz,n in sizes for x in (n,ids[typ])],len(b)-dataoff,dataoff);b[12:32]=hashlib.sha1(b[32:]).digest();b[8:12]=U(zlib.adler32(b[12:])&0xffffffff);return bytes(b)
# Android binary XML, no resources and no permission declarations.
def make_manifest():
 ns='http://schemas.android.com/apk/res/android'; names={'label':0x01010001,'name':0x01010003,'exported':0x01010010,'versionCode':0x0101021b,'versionName':0x0101021c,'minSdkVersion':0x0101020c,'targetSdkVersion':0x01010270}
 strings=list(names); nodes=[]
 def idx(v):
  if v not in strings:strings.append(v)
  return strings.index(v)
 def start(tag,attrs=[]):
  at=[]
  for android,k,v in attrs:
   n=idx(ns) if android else 0xffffffff;ki=idx(k)
   if isinstance(v,bool):raw=0xffffffff;ty=18;val=int(v)
   elif isinstance(v,int):raw=0xffffffff;ty=16;val=v
   else:raw=idx(v);ty=3;val=raw
   at.append(st.pack('<IIIHBBI',n,ki,raw,8,0,ty,val))
  nodes.append(st.pack('<HHIII II HHHHHH',0x102,16,36+20*len(at),1,0xffffffff,0xffffffff,idx(tag),20,20,len(at),0,0,0)+b''.join(at))
 def end(tag):nodes.append(st.pack('<HHIIIII',0x103,16,24,1,0xffffffff,0xffffffff,idx(tag)))
 def namespace(typ):return st.pack('<HHIIIII',typ,16,24,1,0xffffffff,idx('android'),idx(ns))
 nodes.append(namespace(0x100));start('manifest',[(False,'package','org.l6.keyprobe'),(True,'versionCode',1),(True,'versionName','0.1')]);start('uses-sdk',[(True,'minSdkVersion',23),(True,'targetSdkVersion',30)]);end('uses-sdk');start('queries');start('package',[(True,'name','com.autolink.hardkeyservice')]);end('package');end('queries');start('application',[(True,'label','L6KeyProbe')]);start('activity',[(True,'name','org.l6.keyprobe.MainActivity'),(True,'exported',True)]);start('intent-filter');start('action',[(True,'name','android.intent.action.MAIN')]);end('action');start('category',[(True,'name','android.intent.category.LAUNCHER')]);end('category');end('intent-filter');end('activity');end('application');end('manifest');nodes.append(namespace(0x101))
 data=bytearray();offs=[]
 for x in strings:offs.append(len(data));enc=x.encode('utf-16-le');data+=H(len(enc)//2)+enc+b'\0\0'
 data+=bytes(-len(data)%4);pool=st.pack('<HHIIIIII',1,28,28+4*len(strings)+len(data),len(strings),0,0,28+4*len(strings),0)+b''.join(U(x) for x in offs)+data;rm=st.pack('<HHI',0x180,8,8+4*len(names))+b''.join(U(v) for v in names.values());body=pool+rm+b''.join(nodes);return st.pack('<HHI',3,8,8+len(body))+body
if __name__=='__main__':
 out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else P/'unsigned.apk');
 with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED) as z:z.writestr('AndroidManifest.xml',make_manifest());z.writestr('classes.dex',make_dex())
 print(out)
