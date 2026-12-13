import zipfile,struct,hashlib,copy,sys
from pathlib import Path
from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PublicFormat
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography import x509
U=lambda n:struct.pack('<I',n);Q=lambda n:struct.pack('<Q',n);lp=lambda b:U(len(b))+b
src,keyfile,out=sys.argv[1:4];password=sys.argv[4].encode()
aligned=Path('/tmp/v3_diag_aligned.apk')
with zipfile.ZipFile(src) as a,zipfile.ZipFile(aligned,'w') as b:
 for old in a.infolist():
  i=copy.copy(old);i.extra=b''
  if i.compress_type==0:
   pos=b.fp.tell()+30+len(i._encodeFilenameFlags()[0]);pad=(-pos)%4
   if pad:i.extra=struct.pack('<HH',0xd935,pad)+bytes(pad)
  b.writestr(i,a.read(old))
def digest(parts):
 chunks=[]
 for p in parts:
  for n in range(0,len(p),1048576):
   c=p[n:n+1048576];chunks.append(hashlib.sha256(b'\xa5'+U(len(c))+c).digest())
 return hashlib.sha256(b'\x5a'+U(len(chunks))+b''.join(chunks)).digest()
b=aligned.read_bytes();e=b.rfind(b'PK\x05\x06');cd=struct.unpack_from('<I',b,e+16)[0];assert e+22+struct.unpack_from('<H',b,e+20)[0]==len(b)
key,cert,_=pkcs12.load_key_and_certificates(Path(keyfile).read_bytes(),password)
dig=digest([b[:cd],b[cd:e],b[e:]]);alg=U(0x0103);signed=lp(lp(alg+lp(dig)))+lp(lp(cert.public_bytes(Encoding.DER)))+lp(b'');sig=key.sign(signed,padding.PKCS1v15(),hashes.SHA256());pub=key.public_key().public_bytes(Encoding.DER,PublicFormat.SubjectPublicKeyInfo)
v=lp(lp(lp(signed)+lp(lp(alg+lp(sig)))+lp(pub)));pair=Q(4+len(v))+U(0x7109871a)+v;sz=len(pair)+24;block=Q(sz)+pair+Q(sz)+b'APK Sig Block 42';eo=bytearray(b[e:]);struct.pack_into('<I',eo,16,cd+len(block));Path(out).write_bytes(b[:cd]+block+b[cd:e]+eo)
# Reparse independent from construction.
r=Path(out).read_bytes();e=r.rfind(b'PK\x05\x06');cd=struct.unpack_from('<I',r,e+16)[0];size=struct.unpack_from('<Q',r,cd-24)[0];start=cd-size-8;assert r[cd-16:cd]==b'APK Sig Block 42' and struct.unpack_from('<Q',r,start)[0]==size
assert struct.unpack_from('<I',r,start+16)[0]==0x7109871a
get=lambda a,p:(a[p+4:p+4+struct.unpack_from('<I',a,p)[0]],p+4+struct.unpack_from('<I',a,p)[0])
ss,_=get(r,start+20);sg,_=get(ss,0);sd,p=get(sg,0);sigs,p=get(sg,p);pk,p=get(sg,p);rec,_=get(sigs,0);assert rec[:4]==alg;signature,_=get(rec,4);digs,p=get(sd,0);certs,p=get(sd,p);dr,_=get(digs,0);assert dr[:4]==alg;expected,_=get(dr,4);der,_=get(certs,0);c=x509.load_der_x509_certificate(der);c.public_key().verify(signature,sd,padding.PKCS1v15(),hashes.SHA256());assert c.public_key().public_bytes(Encoding.DER,PublicFormat.SubjectPublicKeyInfo)==pk
end=bytearray(r[e:]);struct.pack_into('<I',end,16,start);assert expected==digest([r[:start],r[cd:e],end]);print('V2 signature + digest OK');print('SHA256',hashlib.sha256(r).hexdigest())
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for i in z.infolist():
  if i.compress_type==0:
   off=i.header_offset+30+struct.unpack_from('<H',r,i.header_offset+26)[0]+struct.unpack_from('<H',r,i.header_offset+28)[0];assert off%4==0
 print('ZIP CRC and stored entry alignment OK')
