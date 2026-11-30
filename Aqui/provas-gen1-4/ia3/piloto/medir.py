"""Compare two controller-driven sea trips with the bundled mGBA fast-forward."""
import argparse
import base64
from functools import partial
import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / 'tools/unova'))
from bps import apply

LAYERS = [('atlas-route-pruning','-atlas172-HJK'), ('pwt-complete-rosters','-pwt-complete'),
          ('sootopolis-rescue','-rescue'), ('titan-story','-titans'),
          ('crossover-badges','-crossover'), ('pwt-arena-positions','')]
MODS = ROOT / 'mods/hoenn'
BATTERY = ROOT / 'docs/design/neighbor-layout-camera-review/native-v7/Route130-Route131-controller-save.sav'
REFERENCE = 'Aqui/provas-gen1-4/opcao-texto-fast.png'
HTML = """<!doctype html><meta charset=utf-8><div id=game style="width:720px;height:480px"></div>
<script>
EJS_player='#game'; EJS_core='gba'; EJS_gameName='pilot.gba'; EJS_gameUrl='pilot.gba';
EJS_pathtodata='emulator/'; EJS_DEBUG_XX=true; EJS_startOnLoaded=true; EJS_language='en-US';
</script><script src="emulator/loader.js"></script>"""


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        if args and len(args) > 1 and str(args[1]) not in ('200','304'):
            super().log_message(format, *args)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def capture(page):
    raw = page.evaluate("""async () => {
        const raw = await Promise.race([EJS_emulator.gameManager.screenshot(),
            new Promise((_,reject)=>setTimeout(()=>reject(Error('Screenshot timed out')),3500))]);
        let data = '';
        for(let i=0;i<raw.length;i+=4096)data+=String.fromCharCode(...raw.subarray(i,i+4096));
        return btoa(data);
    }""")
    return Image.open(BytesIO(base64.b64decode(raw))).convert('RGB').resize((240,160), Image.Resampling.NEAREST)


def mask(im, box, color):
    def selected(pixel):
        r,g,b = pixel
        return (r>160 and g<130 and b<130) if color=='red' else (r>125 and 35<g<195 and b<100 and r>g)
    return {i for i,p in enumerate(im.crop(box).getdata()) if selected(p)}


def matches(im, expected, box, color):
    actual, ref = mask(im,box,color),mask(expected,box,color)
    return bool(ref) and len(actual & ref) / len(actual | ref) >= 0.85


def options(page, reference, path):
    page.evaluate("pilot.speed(1)")
    page.evaluate("pilot.press('start',55)")
    page.evaluate("pilot.menu=manager().getState(); true")
    for ups in (2,1,3,0,4,5,6,7,8,9,10):
        page.evaluate("manager().loadState(pilot.menu)")
        page.evaluate("pilot.frames(25)")
        for _ in range(ups):
            page.evaluate("pilot.press('up',9)")
        page.evaluate("pilot.press('A',72)")
        screen=capture(page)
        if matches(screen,reference,(20,6,74,27),'orange') and matches(screen,reference,(20,39,89,56),'orange'):
            break
    else:
        raise RuntimeError('OPTION screen was not recognized')
    for _ in range(3):
        if matches(screen,reference,(186,40,218,56),'red'):
            screen.save(path/'texto-fast.png')
            page.evaluate("pilot.press('B',70)")
            page.evaluate("pilot.press('B',50)")
            return
        page.evaluate("pilot.press('right',12)")
        screen=capture(page)
    raise RuntimeError('Could not verify the red FAST selection')


def scene(page, path, stage, location):
    # Hold still after the map banner clears. Three captures sample the moving water.
    page.evaluate("pilot.frames(200)")
    screenshots=[]
    for phase in range(3):
        if phase:
            page.evaluate("pilot.frames(24)")
        if page.evaluate("pilot.position()") != location:
            raise ValueError('Unexpected position during camera check')
        screen=capture(page)
        filename=f'{stage}-{phase}.png'
        screen.save(path/filename)
        screenshots.append(screen)
    return screenshots


def check_rock(views):
    # Historical native tile witnesses give the screen coordinates of the same
    # 2x2 boulder on the Route 130 and Route 131 sides when the camera settles.
    crops=[]
    for label,images in views.items():
        x=96 if label=='rota131' else 48
        crops.append([im.crop((x,8,x+32,40)).convert('RGB') for im in images])
    historic='docs/design/neighbor-layout-camera-review/native-v7/Route130-Route131-after-entry-phase0.png'
    raw=subprocess.check_output(['git','show','HEAD:'+historic],cwd=ROOT)
    expected=Image.open(BytesIO(raw)).convert('RGB').crop((96,8,128,40))
    # Group the low-chroma colours in the historical rock. Compare the full
    # pixel coordinates of each shade, allowing the in-game clock to recolour it.
    from collections import Counter
    shapes={}
    for y in range(32):
        for x in range(32):
            rgb=expected.getpixel((x,y))
            if max(rgb)-min(rgb)<=70:
                shapes.setdefault(rgb,set()).add((x,y))
    if sorted(map(len,shapes.values()))!=[26,31,33,37,38,40]:
        raise ValueError('Reference boulder has changed')
    differing=[]
    for phases in crops:
        results=[]
        for img in phases:
            total=0
            colours=set()
            for points in shapes.values():
                colour=Counter(img.getpixel(p) for p in points).most_common(1)[0][0]
                if colour in colours:
                    total+=len(points)
                colours.add(colour)
                observed={(x,y) for y in range(32) for x in range(32) if img.getpixel((x,y))==colour}
                total+=len(observed^points)
            results.append(total)
        differing.append(results)
    return {'reference':historic,'reference_mask_pixels':sum(map(len,shapes.values())),
            'stage_order':list(views),'pixels_different_from_reference':differing,
            'matches_all':all(k==0 for phases in differing for k in phases)}


def log_gallery(path):
    names=['texto-fast.png','antes-0.png','rota131-0.png','retorno130-0.png']
    sheet=Image.new('RGB',(480,320))
    for i,filename in enumerate(names):
        with Image.open(path/filename) as im:
            sheet.paste(im,((i%2)*240,(i//2)*160))
    sheet.save(path/'galeria.png')
    data=(path/'galeria.png').read_bytes()
    print('PILOT_GALLERY',path.name,base64.b64encode(data).decode(),flush=True)


def edition(browser, site, url, proof, name, reference):
    stem = 'Pokemon-Journey-Gen1-4-' + name
    rom = (ROOT/'roms'/(stem+'.gba')).read_bytes()
    for directory, suffix in LAYERS:
        rom = apply((MODS/directory/(stem+suffix+'.bps')).read_bytes(),rom)
    expected = json.loads((MODS/'pwt-arena-positions/validation.json').read_text())['editions'][stem+'.gba']['rom_sha256']
    if sha(rom) != expected:
        raise ValueError(stem+' failed ROM hash check')
    (site/'pilot.gba').write_bytes(rom)
    path=proof/name
    path.mkdir(exist_ok=True)
    page=browser.new_page(viewport={'width':800,'height':600})
    try:
        page.goto(url)
        page.wait_for_function("window.EJS_emulator?.gameManager?.functions?.getFrameNum()>90", timeout=120000)
        page.add_script_tag(path=str(HERE/'controles.js'))
        page.evaluate('t=>window.romTitle=t',list(rom[0xa0:0xac]))
        page.evaluate("pilot.boot()")
        capture(page).save(path/'continue.png')
        start=page.evaluate("pilot.locate()")
        print(name, 'Continue', start, flush=True)
        options(page,reference,path)
        page.evaluate("pilot.field=manager().getState(); true")
        views={'antes':scene(page,path,'antes',[0,45,2,22])}
        runs=[]
        interruptions=[]
        for crossing in (False,True):
            for rate in (1,4,4,1,1,4):
                for attempt in range(5):
                    try:
                        result=page.evaluate("args=>pilot.route(args)",{'rate':rate,'crossing':crossing,'delay':attempt*53})
                        break
                    except Exception as failure:
                        if 'Movement ' not in str(failure):
                            raise
                        interrupts=len(interruptions)+1
                        filename=f'interrupcao-{interrupts}.png'
                        capture(page).save(path/filename)
                        interruptions.append({'rate':rate,'crossing':crossing,'attempt':attempt+1,
                                              'error':str(failure),'capture':filename})
                        if attempt==4:
                            raise

                runs.append(result)
                print(name, json.dumps(result), flush=True)
            if crossing:
                for attempt in range(5):
                    page.evaluate("manager().loadState(pilot.field)")
                    page.evaluate("n=>pilot.frames(n)",35+attempt*71)
                    try:
                        page.evaluate("pilot.move('left',[0,46,59,22])")
                        page.evaluate("pilot.frames(45)")
                        views['rota131']=scene(page,path,'rota131',[0,46,59,22])
                        page.evaluate("pilot.move('right',[0,45,2,22])")
                        page.evaluate("pilot.frames(45)")
                        views['retorno130']=scene(page,path,'retorno130',[0,45,2,22])
                        break
                    except Exception as failure:
                        if 'Movement ' not in str(failure):
                            raise
                        filename=f'camera-interrupcao-{attempt+1}.png'
                        capture(page).save(path/filename)
                        interruptions.append({'stage':'camera','attempt':attempt+1,'error':str(failure),'capture':filename})
                        if attempt==4:
                            raise
        log_gallery(path)
        camera=check_rock(views)
        result={'edition':name,'rom_sha256':expected,'battery_sha256':sha(BATTERY.read_bytes()),
                'fast_selected_by_controls':True,'rock_camera':camera,'interruptions':interruptions,'runs':runs,'median_wall_seconds':{}}
        for crossing,label in [(False,'route130'),(True,'route130-131')]:
            times={rate:statistics.median(x['seconds'] for x in runs if x['rate']==rate and x['crossing']==crossing)
                   for rate in (1,4)}
            result['median_wall_seconds'][label]=times
        print('PILOT_RESULT',json.dumps(result),flush=True)
        (path/'resultado.json').write_text(json.dumps(result,indent=2)+'\n')
        if not camera['matches_all']:
            raise ValueError('Boulder highlights differ between the camera and historical reference')
    except Exception:
        try:
            diagnostic=capture(page)
            buf=BytesIO()
            diagnostic.save(buf,format='PNG')
            print('PILOT_DIAGNOSTIC',name,base64.b64encode(buf.getvalue()).decode(),flush=True)
            diagnostic.save(path/'diagnostico.png')
        except Exception:
            page.screenshot(path=str(path/'navegador.png'),timeout=5000)
        raise
    finally:
        page.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chrome',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    site=args.output/'site'
    proof=args.output/'provas'
    site.mkdir(parents=True,exist_ok=True)
    proof.mkdir(parents=True,exist_ok=True)
    if not (site/'emulator').exists():
        (site/'emulator').symlink_to(ROOT/'web/emulator',target_is_directory=True)
    shutil.copyfile(BATTERY,site/'fixture.sav')
    (site/'index.html').write_text(HTML)
    refdata=subprocess.check_output(['git','show','HEAD:'+REFERENCE],cwd=ROOT)
    ref=Image.open(BytesIO(refdata)).convert('RGB')
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(site)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    errors=[]
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=args.chrome,headless=True,
                args=['--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader',
                      '--autoplay-policy=no-user-gesture-required'])
            for name in ('Normal','Hard'):
                try:
                    edition(browser,site,'http://127.0.0.1:'+str(server.server_port),proof,name,ref)
                except Exception as error:
                    errors.append((name,str(error)))
                    print('PILOT_ERROR', name, repr(error),flush=True)
            browser.close()
    finally:
        server.shutdown()
    if errors:
        raise RuntimeError(errors)


if __name__=='__main__':
    main()
