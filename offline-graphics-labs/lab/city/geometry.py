"""Check this generated fixture only. It is not a general USD reader."""
import csv
import json
import re
import subprocess
from pathlib import Path

def numbers(s):
    return [float(n) for n in s.split(',')]

def field(text, name):
    return numbers(re.search(name + r' = \(([^)]+)\)', text)[1])

def inspect(scene):
    result = subprocess.run(['/usr/bin/usdchecker',str(scene)],capture_output=True,text=True)
    print(scene.name, 'checker exit', result.returncode, result.stdout.strip()[:120])
    text = subprocess.check_output(['/usr/bin/usdcat','--flatten','--skipSourceFileComment',str(scene)], text=True)
    blocks = text.split('def Xform "District_')[1:]
    assert len(blocks) == 20
    out = []
    for i, block in enumerate(blocks):
        header, *cubes = block.split('def Cube "Building_')
        assert int(header[:2]) == i and len(cubes)==144
        assert 'xformOpOrder = ["xformOp:translate"]' in header
        match = re.search(r'extentsHint = \[\(([^)]+)\), \(([^)]+)\)\]',header)
        hint = [numbers(match[1]),numbers(match[2])]
        origin = field(header,'xformOp:translate')
        bounds = []
        for cube in cubes:
            assert 'xformOpOrder = ["xformOp:translate", "xformOp:scale"]' in cube
            center = field(cube,'xformOp:translate')
            scale = field(cube,'xformOp:scale')
            assert min(scale)>0
            half = float(re.search(r'size = ([.0-9]+)',cube)[1])/2
            bounds.append([*[c-s*half for c,s in zip(center,scale)],
                           *[c+s*half for c,s in zip(center,scale)]])
        actual = [[min(b[d] for b in bounds) for d in range(3)],
                  [max(b[d+3] for b in bounds) for d in range(3)]]
        misses = sum(any(b[d]<hint[0][d] or b[d+3]>hint[1][d] for d in range(3)) for b in bounds)
        out.append(dict(district=i,hint=hint,actual=actual,origin=origin,misses=misses,boxes=bounds))
    return result.returncode, out

def main():
    f = Path('fixture')
    normal = (f/'visible.usda').read_text()
    before, after = normal.split('def Xform "District_07"')
    assert after.count('(35, 35, 22)') == 13
    stale = f/'stale.usda'
    stale.write_text(before+'def Xform "District_07"'+after.replace('(35, 35, 22)','(35, 35, 10)',1))
    returncodes = {}
    ref = {}
    report = []
    for name in ['visible','buried','stale']:
        code, blocks = inspect(f/(name+'.usda'))
        if name!='stale':
            assert code==0
        returncodes[name] = code
        for r in blocks:
            i = r['district']
            assert r['origin']==[(i%5)*50,(i//5)*50,0]
            if name=='visible':
                ref[i]=r
            else:
                assert ref[i]['boxes']==r['boxes'] and ref[i]['origin']==r['origin']
            bad = name=='stale' and i==7
            assert (r['hint']!=r['actual']) == bad
            assert (r['misses']>0)==bad
            if bad:
                print('Stale hint in',i, 'hint',r['hint'],'actual',r['actual'],'misses',r['misses'])
            report.append(dict(layout=name, district=i, checker_exit=code,
                hint_height_m=int(r['hint'][1][2]),actual_height_m=int(r['actual'][1][2]),
                buildings=len(r['boxes']),outside_bounds=r['misses']))
    with open('check.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=report[0])
        w.writeheader()
        w.writerows(report)
    Path('box-data.json').write_text(json.dumps(dict(blocks=list(ref.values()),check=returncodes,
        error=next(r for r in report if r['outside_bounds'])),separators=(',',':')))
    print('Verified',len(report),'district rows. All three layouts have identical geometry.')

if __name__=='__main__':
    main()
