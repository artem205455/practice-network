#!/usr/bin/env python3
"""Reproduce upstream Velocity generic Ratelimiter compatibility fix on locked 1.1.14 JAR.
Original source (AGPL-3.0): https://github.com/Elytrium/LimboAuth/tree/b93122d
Upstream source fix: https://github.com/Elytrium/LimboAuth/commit/5e36e85c14c0eeab38da3d8a4cf893b320688bbf
Run: python3 scripts/patch_limboauth.py upstream.jar patched.jar
No upstream JAR is included in this repository. Obtain it from the locked official release.
"""
import argparse, hashlib, struct, zipfile
from pathlib import Path

ORIGINAL='2502680c0c4cdfc51881e12c19cab2d2b666ab554f6056fa35458bb0f273480e'
CLASSES={
 'net/elytrium/limboauth/handler/AuthSessionHandler.class',
 'net/elytrium/limboauth/command/RatelimitedCommand.class',
}
OLD=b'(Ljava/net/InetAddress;)Z'
NEW=b'(Ljava/lang/Object;)Z'
OWNER=b'com/velocitypowered/proxy/util/ratelimit/Ratelimiter'

def patch(data):
    assert data[:4]==b'\xca\xfe\xba\xbe'
    count=struct.unpack_from('>H',data,8)[0]
    pos=10; idx=1; pool={}
    while idx<count:
        tag=data[pos]; start=pos; pos+=1
        if tag==1:
            n=struct.unpack_from('>H',data,pos)[0]; pos+=2
            value=data[pos:pos+n]; pos+=n
        elif tag in (3,4): value=None; pos+=4
        elif tag in (5,6): value=None; pos+=8
        elif tag in (7,8,16,19,20): value=struct.unpack_from('>H',data,pos)[0]; pos+=2
        elif tag in (9,10,11,12,17,18): value=struct.unpack_from('>HH',data,pos); pos+=4
        elif tag==15: value=None; pos+=3
        else: raise ValueError(f'Unknown constant tag {tag}')
        pool[idx]=(tag,value,start,pos)
        idx+=2 if tag in (5,6) else 1
    refs=[]
    for tag,val,_,_ in pool.values():
        if tag not in (10,11): continue
        c,nt=val; owner=pool[pool[c][1]][1]; name,desc=pool[nt][1]
        if owner==OWNER and pool[name][1]==b'attempt' and pool[desc][1]==OLD: refs.append(desc)
    assert len(set(refs))==1, 'Expected one old Ratelimiter.attempt descriptor'
    desc=refs[0]
    # Refuse modification if a different member shares the descriptor.
    for tag,val,_,_ in pool.values():
        if tag in (9,10,11):
            c,nt=val; name,d=pool[nt][1]
            if d==desc: assert pool[pool[c][1]][1]==OWNER and pool[name][1]==b'attempt'
    _,_,start,end=pool[desc]
    return data[:start]+b'\x01'+struct.pack('>H',len(NEW))+NEW+data[end:]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('source',type=Path); ap.add_argument('output',type=Path); args=ap.parse_args()
    assert hashlib.sha256(args.source.read_bytes()).hexdigest()==ORIGINAL, 'Wrong upstream artifact'
    assert args.source.resolve()!=args.output.resolve()
    with zipfile.ZipFile(args.source) as src, zipfile.ZipFile(args.output,'w') as dst:
        assert CLASSES.issubset(src.namelist())
        assert not any(n.upper().endswith(('.SF','.RSA','.DSA')) for n in src.namelist()), 'Signed artifact; refusing alteration'
        for info in src.infolist():
            data=src.read(info.filename)
            if info.filename in CLASSES: data=patch(data)
            dst.writestr(info,data)
    print(hashlib.sha256(args.output.read_bytes()).hexdigest())
if __name__=='__main__': main()
