import json
import math
import shutil
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET

NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
INK = 'http://www.inkscape.org/namespaces/inkscape'
ET.register_namespace('inkscape', INK)
ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
DEFAULT = dict(x=0, y=0, angle=0, scale=1, opacity=1)

def sample(keys, frame):
    previous = dict(DEFAULT)
    points = []
    for key in keys:
        previous = dict(previous, **{k: key[k] for k in DEFAULT if k in key})
        points.append((key['frame'], previous, key.get('ease', 'linear')))
    if not points:
        return previous
    if frame <= points[0][0]:
        return points[0][1]
    for (a, p, _), (b, q, ease) in zip(points, points[1:]):
        if frame <= b:
            t = (frame-a)/(b-a)
            t = {'linear': lambda t:t, 'smooth':lambda t:t*t*(3-2*t),
                 'ease_in':lambda t:t*t, 'ease_out':lambda t:1-(1-t)**2,
                 'hold':lambda t:float(t==1)}[ease](t)
            return {k:p[k]+t*(q[k]-p[k]) for k in DEFAULT}
    return points[-1][1]

def transform(p, pivot):
    x,y = pivot
    return 'translate({x} {y}) translate({px} {py}) rotate({angle}) scale({scale}) translate({nx} {ny})'.format(px=x,py=y,nx=-x,ny=-y,**p)

def load(path):
    path = Path(path)
    p = json.loads(path.read_text())
    for k in ('width','height','fps','frames'):
        if type(p[k]) is not int or p[k] <= 0:
            raise ValueError(k+' must be a positive integer')
    if not p['layers']:
        raise ValueError('No layers')
    for obj in [p.get('camera', {})]+p['layers']:
        keys = obj.get('keys', [])
        times = [k['frame'] for k in keys]
        if times != sorted(set(times)) or any(type(t) is not int or not 0<=t<p['frames'] for t in times):
            raise ValueError('Keyframes must be unique, increasing and in range')
        for k in keys:
            if k.get('ease','linear') not in ('linear','smooth','ease_in','ease_out','hold'):
                raise ValueError('Unknown easing')
            for field in DEFAULT:
                if field in k and (not isinstance(k[field], (int,float)) or not math.isfinite(k[field])):
                    raise ValueError('Invalid '+field)
            if k.get('scale',1)<=0 or not 0<=k.get('opacity',1)<=1:
                raise ValueError('Invalid scale or opacity')
    return p

def master_artwork(source, name):
    """Extract one top-level Inkscape layer, retaining shared definitions."""
    root = ET.parse(source).getroot()
    layers = [e for e in root if e.tag == '{%s}g' % NS
              and e.get('{%s}groupmode' % INK) == 'layer']
    matches = [e for e in layers if e.get('{%s}label' % INK) == name]
    if len(matches) != 1:
        raise ValueError(f'{source}: expected exactly one top-level layer named {name!r}; found {len(matches)}')
    selected = matches[0]
    for child in list(root):
        if child is not selected and child.tag not in (
                '{%s}defs' % NS, '{%s}style' % NS,
                '{%s}title' % NS, '{%s}desc' % NS):
            root.remove(child)
    # Editor visibility is independent of animation opacity.
    selected.attrib.pop('display', None)
    style = selected.get('style', '')
    if style:
        selected.set('style', ';'.join(part for part in style.split(';')
                                      if part.split(':', 1)[0].strip().lower() != 'display'))
    return root

def render_layer(project, base, layer, folder, progress=lambda:None):
    exe = shutil.which('inkscape')
    if not exe:
        raise RuntimeError('Inkscape executable not found on PATH')
    w,h = project['width'],project['height']
    if 'svg' in layer:
        source = (base / layer['svg']).resolve()
        artwork = ET.parse(source).getroot()
    elif 'source' in project:
        source = (base / project['source']).resolve()
        artwork = master_artwork(source, layer['name'])
    else:
        raise ValueError('Layer '+layer['name']+' requires svg or a project source')
    # Assets must use the project canvas as their viewBox.
    if [float(v) for v in artwork.get('viewBox','').replace(',',' ').split()] != [0,0,w,h]:
        raise ValueError(str(source)+': expected viewBox="0 0 %s %s"'%(w,h))
    artwork.set('width',str(w)); artwork.set('height',str(h)); artwork.set('overflow','visible')
    camera = project.get('camera', {})
    folder.mkdir(parents=True,exist_ok=True)
    files=[]
    cache={}
    for frame in range(project['frames']):
        progress()
        p=sample(layer.get('keys',[]),frame)
        c=sample(camera.get('keys',[]),frame) if layer.get('world',True) else DEFAULT
        signature=tuple(p.values())+tuple(c.values())
        png=folder/('frame_%05d.png'%frame)
        if signature in cache:
            shutil.copyfile(cache[signature],png)
        else:
            root=ET.Element('{%s}svg'%NS,dict(width=str(w),height=str(h),viewBox='0 0 %s %s'%(w,h)))
            g=ET.SubElement(root,'{%s}g'%NS,transform=transform(c,camera.get('pivot',[w/2,h/2])))
            g=ET.SubElement(g,'{%s}g'%NS,transform=transform(p,layer.get('pivot',[0,0])),opacity=str(p['opacity']))
            g.append(artwork)
            svg=folder/'render.svg'
            ET.ElementTree(root).write(svg,encoding='utf-8',xml_declaration=True)
            result=subprocess.run([exe,str(svg),'--export-area-page','--export-filename='+str(png)],capture_output=True,text=True,timeout=60)
            if result.returncode or not png.exists():
                raise RuntimeError(result.stderr or 'SVG rendering failed')
            cache[signature]=png
        files.append(str(png))
    return files
