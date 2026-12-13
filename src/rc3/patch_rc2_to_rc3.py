#!/usr/bin/env python3
"""Reproduce RC3 unsigned contents from the exact RC2 APK. No signing keys included."""
import copy
import hashlib
import pathlib
import struct
import sys
import zipfile
import zlib

RC2 = '573560e9e784887b74fdbb7f09a3541b39f1bfdbbf5928c00c9a91a970a75c56'
DEX2 = '35032fa88c05a40fe7cf1a2d62fec92dd1930fc9b167807dec5ea287445b3d73'
DEX3 = 'be9017dc2d1d975a6b94b74358f7e097ecbc55bcdc979de959b9a03844c8022f'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def patch(data):
    if sha(data) != DEX2:
        raise ValueError('Unexpected RC2 classes3.dex')
    b = bytearray(data)
    if b[5722] != 0x32 or b[9378:9380] != struct.pack('<H', 1500):
        raise ValueError('Unexpected DEX layout')
    b[5722] = 0x33  # RC2 -> RC3 startup log
    b[9378:9380] = struct.pack('<H', 1350)
    b[12:32] = hashlib.sha1(b[32:]).digest()
    b[8:12] = struct.pack('<I', zlib.adler32(b[12:]) & 0xffffffff)
    if sha(b) != DEX3:
        raise ValueError('Output DEX differs from reviewed RC3')
    return bytes(b)

def is_signature(name):
    return name.startswith('META-INF/') and name.upper().endswith(('.MF', '.SF', '.RSA', '.DSA', '.EC'))

def main(src, dst):
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    if src.resolve() == dst.resolve() or dst.exists():
        raise ValueError('Choose a new output file')
    if sha(src.read_bytes()) != RC2:
        raise ValueError('Exact reviewed RC2 APK required; verify SHA-256')
    with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, 'x') as b:
        for entry in a.infolist():
            if is_signature(entry.filename):
                continue
            data = a.read(entry)
            if entry.filename == 'classes3.dex':
                data = patch(data)
            b.writestr(copy.copy(entry), data)
    with zipfile.ZipFile(dst) as b:
        if b.testzip() or sha(b.read('classes3.dex')) != DEX3:
            raise ValueError('Output verification failed')
    print(f'{dst}: verified unsigned RC3 payload; align and sign separately')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: python3 patch_rc2_to_rc3.py RC2.apk RC3-unsigned.apk')
    main(*sys.argv[1:])
