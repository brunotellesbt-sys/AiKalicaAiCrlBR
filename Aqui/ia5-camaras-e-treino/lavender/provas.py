"""Test the AREA markers, the surviving water tile and the two Mewtwo encounters in mGBA."""
import argparse
import ctypes
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / p) for p in ('Aqui/provas-gen1-4/ia4/camaras','mods/hoenn/gen1-4-dewford-ivs',
                                       'Aqui/provas-gen1-4/ia3/fechamento')]
from testar import ACTION, BALLS, BATTLE, FIELD, Run, fingerprint, place, stock_ball
from test_services import Services
from preparar_save import prepare

SITES = {
    'Genesis-Mewtwo': ((97,51), (5,5), 1),
    'Cerulean': ((35,74),(7,13),3),
    'Genesis-Mew': ((97,52),(6,5),1),
    'Faraway': ((26,57),(13,15),1),
    'Rusturf': ((98,32),(4,23),1),
    'Birth': ((26,58),(15,13),1),
}
PAIRS={150:('Genesis-Mewtwo','Cerulean'),151:('Genesis-Mew','Faraway'),386:('Rusturf','Birth')}
DEX = 0x081bf850
DIRECTIONS = {'U':64, 'D':128, 'L':32, 'R':16}
# End next to the moving rock, turn in place, then interact. The game checks the step budget.
TRIANGLE = [
    ('','U'), ('LLLD','L'), ('UUUUURRR','U'), ('RRRRDDDD','D'),
    ('UULLLLLL','L'), ('RRRR','R'), ('DDLL','D'), ('DLLL','L'),
    ('RRRRRR','R'), ('LLL','D'), ('UUU','U')
]


def visit(run,site):
    mid,point,actor=SITES[site]
    place(run,mid,point)
    assert run.location()==mid and run.position()==point
    return actor in run.visible()


def challenge(run,site):
    if site=='Birth':
        for i,(walk,face) in enumerate(TRIANGLE):
            for step in walk:
                previous=run.position()
                for _ in range(40):
                    run.c.frames(1,DIRECTIONS[step])
                    if run.position()!=previous:break
                else:raise AssertionError(('Triângulo',i,previous))
                run.c.frames(17,0)
            assert run.var(0x4035)==i and run.var(0x4034)==len(walk)
            run.press(DIRECTIONS[face],2,20)
            run.press(1,wait=120)
        assert run.c.read16(0x02001506)==2
    else:
        run.press(64,2,25)
        run.press(1,wait=110)


def battle(run,dex,site):
    challenge(run,site)
    for _ in range(110):
        if run.c.read32(0x030067d8)==BATTLE and fingerprint(run,(154,126,233,151))==ACTION:
            assert run.c.read16(0x02000460)==dex,(dex,run.c.read16(0x02000460))
            return
        run.press(1,wait=56)
    raise AssertionError(('Sem batalha',dex,site,run.location(),run.position(),run.visible(),run.c.read16(0x02001506)))


def throw(run):
    run.press(16,wait=15);run.press(1,wait=200)
    for _ in range(8):
        if fingerprint(run,(31,8,96,24))==BALLS:break
        run.press(16,wait=65)
    else:raise AssertionError('Bolso de bolas')
    for _ in range(3):run.press(64,wait=30)
    run.press(1,wait=110);run.press(1,wait=760)
    for _ in range(3):run.press(1,wait=210)
    for _ in range(12):
        if run.unlocked(): break
        run.press(2,wait=160)
    assert run.unlocked() and run.c.read8(0x02000148)==7


def in_order(core,rom,seed,folder,dex,first,second):
    run=Run(core,rom,seed,folder,field_callback=FIELD)
    svc=Services(run)
    try:
        assert not svc.native(DEX,dex,1)
        assert visit(run,first),(first,run.visible())
        stock_ball(run)
        battle(run,dex,first)
        throw(run)
        assert svc.native(DEX,dex,1)
        save=folder/f'{first}.sav'
        digest=svc.save_and_continue(save)
        assert svc.native(DEX,dex,1)
        visible=visit(run,second)
        if visible:
            # Check the actual refusal message, since the triangle also returns code 2.
            raw=rom.read_bytes()
            address=0x3e999d
            refusal=raw[address:raw.index(b'\xff',address)]
            challenge(run,second)
            for _ in range(150):
                assert core.read32(0x030067d8)!=BATTLE,(first,second)
                if core.read16(0x02001506)==2 and bytes(core.read8(0x0203aec0+i) for i in range(len(refusal)))==refusal:
                    break
                run.press(1,wait=18)
            else:raise AssertionError(('Sem recusa',second,run.visible(),run.position(),core.read16(0x02001506)))
            result='espécie já capturada'
        else: result='ator ausente'
        return dict(dex=dex,primeiro=first,segundo=second,resultado_batalha=7,save_sha256=digest,segundo_apos_continue=result)
    finally:core.stop()


def area(core,rom,seed,folder,dex):
    run=Run(core,rom,seed,folder,field_callback=FIELD);svc=Services(run)
    try:
        svc.native(DEX,dex,2)  # Register seen solely to open its entry, never the captured bit.
        run.press(8,wait=100)
        items=[core.read8(0x0203aea0+i) for i in range(core.read8(0x0203aeae))]
        target=next(i for i,k in enumerate(items) if core.read32(0x09091950+8*k+4)&~1==0x0821e270)
        for _ in items:
            if core.read8(0x0203ae9c)==target:break
            run.press(128)
        run.press(1,wait=400)
        view=core.read32(0x02036580);assert view
        for _ in range(15000):
            species=core.read16(view+4*core.read16(view+0x100a))
            if species==dex:break
            core.frames(1,128 if species<dex else 64)
        else:raise AssertionError(('Lista',dex,species))
        core.frames(70,0)
        for _ in range(16):
            run.press(1,wait=50)
            state=core.read32(0x02009a74)
            if state:break
        core.frames(100,0)
        assert state and core.read16(state+4)==dex
        markers=[]
        for i in range(core.read8(state+38)):
            sprite=0x02039d50+68*core.read8(state+6+i)
            markers.append((core.read16(sprite+32)-8,core.read16(sprite+34)-24))
        return markers
    finally:core.stop()


def surf(core,rom,ed,folder,badges):
    seed=folder/'surf.sav'
    seed.write_bytes(prepare(ed,'surf','JourneyAtlasScene021',2,5))
    run=Run(core,rom,seed,folder,field_callback=FIELD)
    try:
        assert run.location()==(91,32) and run.position()==(2,5) and core.read8(0x02001560)&8
        service=Services(run)
        flags=[start+i for start in (0xB5D,0x1AB0) for i in range(8)]
        for index,flag in enumerate(flags):
            service.native(0x0811e630 if index<badges else 0x0811e848,flag)
        phase=service.native(0x081799cc)
        assert phase==badges//6
        direction=16
        steps=0
        for _ in range(1200):
            if core.read32(0x030067d8)==BATTLE:break
            if not run.unlocked():
                # The original Surf battery starts with a Repel. Decline to renew it.
                run.press(2,wait=30)
                continue
            x,y=run.position()
            assert 1<=x<=4 and y==5
            if x==1:direction=16
            if x==4:direction=32
            for _ in range(40):
                core.frames(1,direction)
                if run.position()!=(x,y):
                    steps+=1
                    break
            core.frames(10,0)
        else:raise AssertionError('Encontro de Surf')
        core.frames(500,0)
        species=core.read16(0x02000460)
        assert species in ((320,),(320,321),(321,))[phase],(badges,phase,species)
        x,y=run.position()
        assert (603+x)//8==75 and (478+y)//8==60
        return dict(mapa='JourneyAtlasScene021',insignias_regionais=badges,fase=phase,inicio=[2,5],passos=steps,posicao_batalha=list(run.position()),
                    especie=species)
    finally:core.stop()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('edition',choices=['Normal','Hard'])
    for n in ('parent','candidate','bridge','output'):p.add_argument(n,type=Path)
    p.add_argument('--case',choices=['area','surf',*SITES,'all'],default='all')
    a=p.parse_args()
    base=a.parent.resolve();rom=a.candidate.resolve()
    profile=json.loads((ROOT/'mods/hoenn/gen1-4-lavender-habitats/validation.json').read_bytes())[a.edition]['183-campanha']
    assert sha256(base.read_bytes()).hexdigest()==profile['entrada'] and sha256(rom.read_bytes()).hexdigest()==profile['saida']
    core=ctypes.CDLL(str(a.bridge.resolve()));core.image.restype=ctypes.c_void_p
    seed=ROOT/f'Aqui/provas-ia2-gen1-4/24-insignias/{a.edition.lower()}-24-insignias.sav'
    result=dict(rom=profile['saida'],base=profile['entrada'],save_origem=sha256(seed.read_bytes()).hexdigest())
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        if a.case in ('all','area'):
            sys.path.insert(0,str(ROOT / 'tools/hoenn'))
            from prepare_lavender_coast_cut import CUT
            result['area']={}
            for dex in (320,321):
                before=area(core,base,seed,folder,dex);after=area(core,rom,seed,folder,dex)
                assert len(before)==32 and len(after)==29 and (75,60) in after
                assert set(before)-set(after)=={(81,56),(88,54),(74,58),(75,59)} and not set(after)&CUT
                result['area'][dex]=dict(antes=before,depois=after)
        if a.case in ('all','surf'):
            result['surf']=[surf(core,rom,a.edition,folder,badges) for badges in (0,6,12)]
        if a.case in SITES or a.case=='all':
            result['capturas']=[]
            for dex,pair in PAIRS.items():
                for first,second in (pair,pair[::-1]):
                    if a.case in ('all',first):
                        result['capturas'].append(in_order(core,rom,seed,folder,dex,first,second))
    a.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')


if __name__=='__main__':main()
