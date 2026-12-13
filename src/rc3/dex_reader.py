import struct,zipfile,re
class Dex:
 def __init__(self,b):
  self.b=b;self.u=lambda p:struct.unpack_from('<I',b,p)[0];self.h=lambda p:struct.unpack_from('<H',b,p)[0];self.s=[]
  for i in range(self.u(56)):
   p=self.u(self.u(60)+4*i);_,p=self.leb(p);self.s.append(b[p:b.index(0,p)].decode('utf8','replace'))
  self.t=[self.s[self.u(self.u(68)+4*i)] for i in range(self.u(64))]; self.pr=[]
  for i in range(self.u(72)):
   p=self.u(76)+12*i;q=self.u(p+8);self.pr.append('('+''.join(self.t[self.h(q+4+2*j)] for j in range(self.u(q)))+')'+self.t[self.u(p+4)] if q else '()'+self.t[self.u(p+4)])
  self.m=[(self.t[self.h(p)],self.s[self.u(p+4)],self.pr[self.h(p+2)]) for p in range(self.u(92),self.u(92)+8*self.u(88),8)];self.f=[(self.t[self.h(p)],self.s[self.u(p+4)],self.t[self.h(p+2)]) for p in range(self.u(84),self.u(84)+8*self.u(80),8)]
 def leb(self,p):
  n=0;k=0
  while True:
   v=self.b[p];p+=1;n|=(v&127)<<k;k+=7
   if v<128:return n,p
 def methods(self):
  for p in range(self.u(100),self.u(100)+32*self.u(96),32):
   q=self.u(p+24)
   if not q:continue
   a=[]
   for _ in range(4):v,q=self.leb(q);a.append(v)
   for _ in range(2*sum(a[:2])):v,q=self.leb(q)
   for n in a[2:]:
    mid=0
    for _ in range(n):v,q=self.leb(q);mid+=v;flag,q=self.leb(q);c,q=self.leb(q);yield self.m[mid],c
 def ins(self,c):
  p=c+16;end=p+2*self.u(c+12);w={**{i:1 for i in range(256)},**{i:2 for i in [2,5,8,0x13,0x15,0x16,0x19,0x1a,0x1c,0x1f,0x20,0x22,0x23,0x29,*range(0x2d,0x3e),*range(0x44,0x6e),*range(0x90,0xb0),*range(0xd0,0xe3)]},**{i:3 for i in [3,6,9,0x14,0x17,0x1b,0x24,0x25,0x26,0x2a,0x2b,0x2c,*range(0x6e,0x73),*range(0x74,0x79)]},0x18:5}
  while p<end:
   x=self.h(p);op=x&255;k=w[op];d=''
   if op==0 and x:
    if x==0x100:k=4+2*self.h(p+2)
    elif x==0x200:k=2+4*self.h(p+2)
    elif x==0x300:k=4+(self.h(p+2)*self.u(p+4)+1)//2
   if op in (0x1a,0x1b):d=self.s[self.h(p+2) if op==0x1a else self.u(p+2)]
   if 0x52<=op<=0x6d:d=self.f[self.h(p+2)]
   if op in list(range(0x6e,0x73))+list(range(0x74,0x79)):d=self.m[self.h(p+2)]
   if op in (0x1c,0x1f,0x20,0x22,0x23):d=self.t[self.h(p+2)]
   if op==0x13:d=struct.unpack_from('<h',self.b,p+2)[0]
   if op==0x14:d=struct.unpack_from('<i',self.b,p+2)[0]
   yield (p-c-16)//2, self.b[p:p+2*k].hex(' '),d
   p+=2*k
 def dump(self,c):
  print('OFFSET',hex(c),'regs',self.h(c))
  for a,b,d in self.ins(c): print(f'{a:04x} {b:20s} {d}')
if __name__=='__main__':
 z=zipfile.ZipFile('/mnt/data/车载微信-适配竖屏.apk')
 for name in ['classes.dex','classes2.dex']:
  d=Dex(z.read(name));print(name)
  for m,c in d.methods():
   if c and (m[0].endswith('SystemLaunchReceiver;') or m[0]=='Lcom/tencent/mm/at/c/b;' or re.search(r'/at/c/b\$[^;]+;',m[0])):
    print(m,hex(c));d.dump(c)
