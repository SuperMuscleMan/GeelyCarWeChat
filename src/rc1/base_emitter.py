#!/usr/bin/env python3
"""Rebuild documented V1/V2 patches and add a passive in-process Binder integration diagnostic.
No native event dispatch, no vehicle control, no permission grants, no signature bypass changes.
"""
import struct as st,hashlib,zlib,zipfile,sys,copy,pathlib
U=lambda x:st.pack('<I',x);H=lambda x:st.pack('<H',x&65535)
def leb(x):
 b=bytearray()
 while x>=128:b.append((x&127)|128);x>>=7
 b.append(x);return bytes(b)
def u(b,p):return st.unpack_from('<I',b,p)[0]
def h(b,p):return st.unpack_from('<H',b,p)[0]
def chunks(b,p,end):
 while p<end:
  t,hs,n=st.unpack_from('<HHI',b,p);assert 8<=n<=end-p
  yield t,hs,n,p;p+=n
 assert p==end
def pool(b,p):
 n=u(b,p+8);flags=u(b,p+16);start=p+u(b,p+20);out=[]
 for i in range(n):
  q=start+u(b,p+h(b,p+2)+4*i)
  if flags&256:
   def v(q):return (((b[q]&127)<<8)|b[q+1],q+2) if b[q]&128 else (b[q],q+1)
   _,q=v(q);l,q=v(q);out.append(b[q:q+l].decode('utf8','replace'))
  else:
   l=h(b,q);q+=2
   if l&32768:l=((l&32767)<<16)|h(b,q);q+=2
   out.append(b[q:q+2*l].decode('utf-16le','replace'))
 return out

def patch_manifest(b):
 # Preserve all old string indices, resource IDs, and every existing XML node.
 ps=next(p for t,hs,n,p in chunks(b,8,len(b)) if t==1); size=u(b,ps+4);assert u(b,ps+12)==0 and u(b,ps+16)==0
 strings=pool(b,ps); oldn=len(strings);offsets=[u(b,ps+28+i*4) for i in range(oldn)];data=bytearray(b[ps+u(b,ps+20):ps+size]);
 def idx(x):
  if x not in strings:
   strings.append(x);offsets.append(len(data));v=x.encode('utf-16le');data.extend(H(len(v)//2)+v+b'\0\0')
  return strings.index(x)
 ns=idx('http://schemas.android.com/apk/res/android');tag=idx('provider');name=idx('name');exp=idx('exported');auth=idx('authorities');cl=idx('org.l6.v3diag.ProbeProvider');authority=idx('com.tencent.mm.l6v3diag');
 def attr(k,raw,t,v):return st.pack('<IIIHBBI',ns,k,raw,8,0,t,v)
 attrs=[(name,cl,3,cl),(exp,0xffffffff,18,0),(auth,authority,3,authority)];attrs.sort()
 body=b''.join(attr(*a) for a in attrs)
 provider=st.pack('<HHIIIIIHHHHHH',0x102,16,36+len(body),1,0xffffffff,0xffffffff,tag,20,20,len(attrs),0,0,0)+body+st.pack('<HHIIIII',0x103,16,24,1,0xffffffff,0xffffffff,tag)
 data.extend(bytes(-len(data)%4));newpool=st.pack('<HHIIIIII',1,28,28+4*len(strings)+len(data),len(strings),0,0,28+4*len(strings),0)+b''.join(U(x) for x in offsets)+data
 q=next(p for t,hs,n,p in chunks(b,8,len(b)) if t==0x103 and pool(b,ps)[u(b,p+20)]=='application')
 out=bytearray(b[:ps]+newpool+b[ps+size:q]+provider+b[q:]);out[4:8]=U(len(out));return bytes(out)

MAPPING={'logged_window_content_width':640,'logged_window_view_width':720,'main_float_view_width':760,'main_window_view_width':720,'msg_notify_float_view_width':800,'msg_response_float_view_min_width':760,'term_window_view_width':720,'voip_voice_float_view_width':760,'confirm_dialog_toast_weight':720}
def patch_res(b):
 out=bytearray(b);changes=[]
 for t,hs,n,p in chunks(b,h(b,2),len(b)):
  if t!=0x200:continue
  types=pool(b,p+u(b,p+268));keys=pool(b,p+u(b,p+276))
  for tt,hh,nn,q in chunks(b,p+hs,p+n):
   if tt!=0x201 or types[b[q+8]-1]!='dimen':continue
   assert b[q+9]==0
   count=u(b,q+12);start=u(b,q+16)
   for i in range(count):
    off=u(b,q+hh+i*4)
    if off==0xffffffff:continue
    r=q+start+off;name=keys[u(b,r+4)]
    if name not in MAPPING:continue
    assert not h(b,r+2)&1;v=r+h(b,r);assert b[v+3]==5
    old=u(b,v+4);new=(MAPPING[name]<<8)|1;out[v+4:v+8]=U(new);changes.append((name,hex(old),hex(new)))
 assert len(changes)==26,changes
 print('Resource edits',changes);return bytes(out)

S=set();T=set();M=set();F=set();PR=set();classes={}
def s(x):S.add(x);return x
def t(x):T.add(x);s(x);return x
def shorty(r,a):return ''.join('L' if x.startswith(('L','[')) else x[0] for x in (r,*a))
def m(c,n,r,*a):
 for x in (c,r,*a):t(x)
 s(n);p=(r,tuple(a));PR.add(p);s(shorty(*p));q=(c,n,p);M.add(q);return q
def f(c,n,y):t(c);t(y);s(n);q=(c,n,y);F.add(q);return q
def cls(c,sup,ifs=()):
 t(c);t(sup);[t(x) for x in ifs];classes[c]=[sup,tuple(ifs),[],[]]
def field(c,n,y):q=f(c,n,y);classes[c][2].append(q);return q
class Code:
 def __init__(self,c,n,r,args,regs,flags=1):self.q=m(c,n,r,*args);self.regs=regs;self.ins=sum(2 if a in ('J','D') else 1 for a in args)+(0 if flags&8 else 1);self.flags=flags;self.ops=[];self.labels={};self.tries=[];self.outs=0;classes[c][3].append(self)
 def op(self,*w):self.ops.extend(w);return self
 def label(self,n):self.labels[n]=len(self.ops);return self
 def string(self,a,x):return self.op(0x1a|(a<<8),('s',s(x)))
 def const(self,a,x):return self.op(0x14|(a<<8),x&65535,(x>>16)&65535)
 def new(self,a,x):return self.op(0x22|(a<<8),('t',t(x)))
 def inv(self,op,c,n,r,args,rs,res=None):
  assert len(rs)<=5 and all(0<=i<16 for i in rs);self.outs=max(self.outs,len(rs));q=m(c,n,r,*args);rr=rs+[0]*(5-len(rs));self.op(op|(len(rs)<<12)|(rr[4]<<8),('m',q),sum(rr[i]<<(i*4) for i in range(4)))
  if res is not None:self.op((0xc if r.startswith(('L','[')) else 0xb if r in ('J','D') else 0xa)|(res<<8))
  return self
 def v(self,*a,**k):return self.inv(0x6e,*a,**k)
 def d(self,*a,**k):return self.inv(0x70,*a,**k)
 def sup(self,*a,**k):return self.inv(0x6f,*a,**k)
 def static(self,*a,**k):return self.inv(0x71,*a,**k)
 def interface(self,*a,**k):return self.inv(0x72,*a,**k)
 def get(self,a,b,q):return self.op(0x54|(a<<8)|(b<<12),('f',q))
 def put(self,a,b,q):return self.op(0x5b|(a<<8)|(b<<12),('f',q))
 def ifz(self,a,l):return self.op(0x38|(a<<8),('branch',l,len(self.ops)))
 def ifeq(self,a,b,l,neq=False):return self.op((0x33 if neq else 0x32)|(a<<8)|(b<<12),('branch',l,len(self.ops)))
 def go(self,l):return self.op(0x29,('branch',l,len(self.ops)))
 def ret(self,a=None,obj=False):return self.op(0xe if a is None else (0x11 if obj else 0xf)|(a<<8))
 def catch(self,a,b,c):self.tries.append((a,b,c));t('Ljava/lang/Exception;');return self
 def exc(self,a):return self.op(0xd|(a<<8))
P='Lorg/l6/v3diag/ProbeProvider;'; C='Lorg/l6/v3diag/Connection;'; W='Lorg/l6/v3diag/RegisterWorker;'; B='Lorg/l6/v3diag/Callback;'
CP='Landroid/content/ContentProvider;';CTX='Landroid/content/Context;';I='Landroid/content/Intent;';CON='Landroid/content/ServiceConnection;';CN='Landroid/content/ComponentName;';BI='Landroid/os/IBinder;';BN='Landroid/os/Binder;';PA='Landroid/os/Parcel;';OBJ='Ljava/lang/Object;';STR='Ljava/lang/String;';LOG='Landroid/util/Log;';RUN='Ljava/lang/Runnable;';TH='Ljava/lang/Thread;';EX='Ljava/lang/Exception;';URI='Landroid/net/Uri;';CV='Landroid/content/ContentValues;';CUR='Landroid/database/Cursor;';SA='[Ljava/lang/String;'
SERVICE='com.autolink.adapterbinder.IHardKeyService';CALLBACK='com.autolink.adapterbinder.IHardKeyCallback';TAG='L6V3Diag'
cls(P,CP);cls(C,OBJ,[CON]);cls(W,OBJ,[RUN]);cls(B,BN)
conn=field(P,'connection',C); cb=field(C,'callback',B); remote=field(W,'remote',BI); worker_cb=field(W,'callback',B)
def ctor(c,sup,fields=()):
 x=Code(c,'<init>','V',[q[2] for q in fields],1+len(fields),0x10001);x.d(sup,'<init>','V',[],[0]);
 for i,q in enumerate(fields,1):x.put(i,0,q)
 x.ret()
ctor(P,CP);ctor(C,OBJ,[cb]);ctor(W,OBJ,[remote,worker_cb]);ctor(B,BN)
def log(x,tagreg,msgreg,txt):return x.string(tagreg,TAG).string(msgreg,txt).static(LOG,'i','I',[STR,STR],[tagreg,msgreg])
# Provider non-exported; startup in default app process; no queries, data or native voice invocation.
x=Code(P,'onCreate','Z',[],8);log(x,0,1,'V3-DIAG START: passive in-process dual-key listener; no voice dispatch');x.label('try').v(CP,'getContext',CTX,[],[7],0).ifz(0,'noctx').new(1,B).d(B,'<init>','V',[],[1]).new(2,C).d(C,'<init>','V',[B],[2,1]).put(2,7,conn).new(3,I).d(I,'<init>','V',[],[3]).string(4,'com.autolink.hardkeyservice').string(5,'com.autolink.hardkeyservice.HardKeyAdapterService').v(I,'setClassName',I,[STR,STR],[3,4,5]).const(4,1).v(CTX,'bindService','Z',[I,CON,'I'],[0,3,2,4],5).ifz(5,'bindfalse');log(x,0,1,'bindService=true');x.go('end').label('bindfalse');log(x,0,1,'bindService=false');x.go('end').label('noctx');log(x,0,1,'context missing');x.label('end').const(0,1).ret(0).label('err').exc(0).v(OBJ,'toString',STR,[],[0],1).string(0,TAG).static(LOG,'e','I',[STR,STR],[0,1]).const(0,1).ret(0).catch('try','end','err')
for n,r,a in [('query',CUR,[URI,SA,STR,SA,STR]),('getType',STR,[URI]),('insert',URI,[URI,CV]),('delete','I',[URI,STR,SA]),('update','I',[URI,CV,STR,SA])]:
 x=Code(P,n,r,a,len(a)+2);x.const(0,0).ret(0,obj=r!='I')
# Register in worker to avoid synchronous IPC on main thread. Reconnect reuses callback identity.
x=Code(C,'onServiceConnected','V',[CN,BI],7);x.get(0,4,cb).new(1,W).d(W,'<init>','V',[BI,B],[1,6,0]).new(2,TH).d(TH,'<init>','V',[RUN],[2,1]).v(TH,'start','V',[],[2]).ret()
x=Code(C,'onServiceDisconnected','V',[CN],4);log(x,0,1,'Binder disconnected');x.ret()
# Worker checks descriptor, registers one callback. Always recycle Parcels on ordinary Exception.
x=Code(W,'run','V',[],9);x.get(0,8,remote).get(1,8,worker_cb).static(PA,'obtain',PA,[],[],2).static(PA,'obtain',PA,[],[],3).label('try').interface(BI,'getInterfaceDescriptor',STR,[],[0],4).string(5,SERVICE).v(STR,'equals','Z',[OBJ],[5,4],6).ifz(6,'wrong').v(PA,'writeInterfaceToken','V',[STR],[2,5]).v(PA,'writeStrongBinder','V',[BI],[2,1]).const(4,1).const(5,0).interface(BI,'transact','Z',['I',PA,PA,'I'],[0,4,2,3,5],6).ifz(6,'fail').v(PA,'readException','V',[],[3]);log(x,4,5,'Binder registration returned OK');x.go('end').label('wrong');log(x,4,5,'Binder descriptor mismatch');x.go('end').label('fail');log(x,4,5,'Binder registration transact=false');x.label('end').go('clean').label('err').exc(4).v(OBJ,'toString',STR,[],[4],5).string(4,TAG).static(LOG,'e','I',[STR,STR],[4,5]).label('clean').v(PA,'recycle','V',[],[2]).v(PA,'recycle','V',[],[3]).ret().catch('try','end','err')
# Raw callback, exact verified protocol. Only two keys are logged; always non-consuming.
x=Code(B,'onTransact','Z',['I',PA,PA,'I'],12,4) # p0=7,p1=8,p2=9,p3=10,p4=11
x.const(0,1598968902).ifeq(8,0,'descriptor').const(0,1).ifeq(8,0,'down').const(0,2).ifeq(8,0,'up').const(0,3).ifeq(8,0,'cancel').sup(BN,'onTransact','Z',['I',PA,PA,'I'],[7,8,9,10,11],0).ret(0)
x.label('descriptor').string(0,CALLBACK).v(PA,'writeString','V',[STR],[10,0]).const(0,1).ret(0)
x.label('down').string(1,' DOWN').go('event').label('up').string(1,' UP').go('event').label('cancel').string(1,' CANCEL')
x.label('event').string(0,CALLBACK).v(PA,'enforceInterface','V',[STR],[9,0]).v(PA,'readInt','I',[],[9],2).const(3,119).ifeq(2,3,'star').const(3,200082).ifeq(2,3,'menu').go('reply').label('star').string(4,'STAR 119 / CONFIRM candidate').go('log').label('menu').string(4,'MENU 200082 / CANCEL candidate').label('log').v(STR,'concat',STR,[STR],[4,1],4).string(0,TAG).static(LOG,'i','I',[STR,STR],[0,4]).label('reply').v(PA,'writeNoException','V',[],[10]).const(0,0).v(PA,'writeInt','V',['I'],[10,0]).const(0,1).ret(0)

def make_dex():
 ss=sorted(S);si={x:i for i,x in enumerate(ss)};tt=sorted(T,key=si.get);ti={x:i for i,x in enumerate(tt)};pp=sorted(PR,key=lambda x:(ti[x[0]],tuple(ti[y] for y in x[1])));pi={x:i for i,x in enumerate(pp)};ff=sorted(F,key=lambda x:(ti[x[0]],si[x[1]],ti[x[2]]));fi={x:i for i,x in enumerate(ff)};mm=sorted(M,key=lambda x:(ti[x[0]],si[x[1]],pi[x[2]]));mi={x:i for i,x in enumerate(mm)};cc=sorted(classes,key=ti.get)
 sizes=[(1,4,len(ss)),(2,4,len(tt)),(3,12,len(pp)),(4,8,len(ff)),(5,8,len(mm)),(6,32,len(cc))];off=112;ids={};maps=[(0,1,0)]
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
 strloc=section(0x2002,ss,lambda x:leb(len(x.encode('utf-16-le'))//2)+x.encode('utf-8')+b'\0');refs={'s':si,'t':ti,'m':mi,'f':fi}
 def codebytes(c):
  assert c.regs>=c.ins
  words=[]
  for v in c.ops:
   if isinstance(v,tuple):v=(c.labels[v[1]]-v[2])&65535 if v[0]=='branch' else refs[v[0]][v[1]]
   words.append(v)
  result=st.pack('<HHHHII',c.regs,c.ins,c.outs,len(c.tries),0,len(words))+b''.join(H(v) for v in words)
  if c.tries:
   if len(words)%2:result+=b'\0\0'
   handlers=bytearray(leb(len(c.tries)));tr=[]
   for a,e,h in c.tries:tr.append(st.pack('<IHH',c.labels[a],c.labels[e]-c.labels[a],len(handlers)));handlers+=leb(1)+leb(ti[EX])+leb(c.labels[h])
   result+=b''.join(tr)+handlers
  return result
 codes=[x for c in cc for x in classes[c][3]];coff=section(0x2001,codes,codebytes,True)
 def cdata(c):
  _,_,fields,methods=classes[c];fields=sorted(fields,key=fi.get);direct=sorted([x for x in methods if x.flags&0x1000a],key=lambda x:mi[x.q]);virtual=sorted([x for x in methods if x not in direct],key=lambda x:mi[x.q]);out=leb(0)+leb(len(fields))+leb(len(direct))+leb(len(virtual));prev=0
  for q in fields:idx=fi[q];out+=leb(idx-prev)+leb(1);prev=idx
  for arr in (direct,virtual):
   prev=0
   for x in arr:idx=mi[x.q];out+=leb(idx-prev)+leb(x.flags)+leb(coff[x]);prev=idx
  return out
 cd=section(0x2000,cc,cdata);align();mapoff=len(b);maps.append((0x1000,1,mapoff));maps.sort(key=lambda x:x[2]);b.extend(U(len(maps))+b''.join(st.pack('<HHII',typ,0,n,o) for typ,n,o in maps))
 for typ,arr in [(1,[U(strloc[x]) for x in ss]),(2,[U(si[x]) for x in tt]),(3,[st.pack('<III',si[shorty(r,a)],ti[r],tl.get(a,0)) for r,a in pp]),(4,[st.pack('<HHI',ti[c],ti[y],si[n]) for c,n,y in ff]),(5,[st.pack('<HHI',ti[c],pi[p],si[n]) for c,n,p in mm]),(6,[st.pack('<8I',ti[c],1,ti[classes[c][0]],tl.get(classes[c][1],0),0xffffffff,0,cd[c],0) for c in cc])]:
  v=b''.join(arr);b[ids[typ]:ids[typ]+len(v)]=v
 b[:8]=b'dex\n035\0';b[32:112]=st.pack('<20I',len(b),112,0x12345678,0,0,mapoff,*[x for typ,sz,n in sizes for x in (n,ids[typ])],len(b)-dataoff,dataoff);b[12:32]=hashlib.sha1(b[32:]).digest();b[8:12]=U(zlib.adler32(b[12:])&0xffffffff);return bytes(b)

if __name__=='__main__':
 src,out=sys.argv[1:3];assert hashlib.sha256(pathlib.Path(src).read_bytes()).hexdigest()=='6504fb641d942121b695b2dc806cd3eed10807c718bc31f6e0da31a73f1088e6'
 with zipfile.ZipFile(src) as a,zipfile.ZipFile(out,'w') as b:
  for i in a.infolist():
   if i.filename.startswith('META-INF/') and i.filename.upper().endswith(('.MF','.SF','.RSA','.DSA','.EC')):continue
   data=a.read(i)
   if i.filename=='classes.dex':
    d=bytearray(data);off=0x59c9dc+16+0x113*2;assert d[off:off+6]==bytes.fromhex('6e30466c0c02');d[off:off+6]=bytes(6);d[12:32]=hashlib.sha1(d[32:]).digest();d[8:12]=U(zlib.adler32(d[12:])&0xffffffff);data=bytes(d)
   if i.filename=='resources.arsc':data=patch_res(data)
   if i.filename=='AndroidManifest.xml':data=patch_manifest(data)
   b.writestr(copy.copy(i),data)
  b.writestr('classes3.dex',make_dex(),compress_type=zipfile.ZIP_DEFLATED)
 print('unsigned',out)
