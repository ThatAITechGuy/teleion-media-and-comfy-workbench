import json, pathlib, re, subprocess as sp
P=pathlib.Path
root=P('fixture');root.mkdir(exist_ok=True)
scene=[];negative=[];districts=[]
for i in range(20):
 name=f'District_{i:02}'
 payload=[];positions=[]
 for a in range(12):
  for b in range(12):
   x,y=3*a+1,3*b+1
   high=2+((i+3*a+5*b)%11)*2
   positions.append([x,y,high])
   payload.append(f'''    def Cube "Building_{a:02}_{b:02}" {{
        double size = 2
        double3 xformOp:translate = ({x}, {y}, {high/2})
        double3 xformOp:scale = (1, 1, {high/2})
        uniform token[] xformOpOrder = ["xformOp:translate", "xformOp:scale"]
    }}''')
 h=max(a[2] for a in positions)
 hint=f'    float3[] extentsHint = [(0, 0, 0), (35, 35, {h})]'
 loc=((i%5)*50,(i//5)*50,0)
 districts.append(dict(name=name,x=loc[0],y=loc[1],w=35,d=35,h=h))
 for buried,out in [(False,scene),(True,negative)]:
  key=('_hidden_' if buried else 'district_')+str(i)+'.usda'
  data=['#usda 1.0','(','    defaultPrim = "Block"','    metersPerUnit = 1','    upAxis = "Z"',')','def Xform "Block" {']
  if buried:data.append(hint)
  (root/key).write_text('\n'.join(data+payload+['}','']))
  out.append(f'''    def Xform "{name}" (
        kind = "component"
        prepend apiSchemas = ["GeomModelAPI"]
        prepend payload = @{key}@</Block>
    ) {{
        double3 xformOp:translate = {loc}
        uniform token[] xformOpOrder = ["xformOp:translate"]
        {'' if buried else hint}
    }}''')
for file,entries in [('visible.usda',scene),('buried.usda',negative)]:
 pre=['#usda 1.0','(','    defaultPrim = "City"','    metersPerUnit = 1','    upAxis = "Z"',')','def Xform "City" (','    kind = "assembly"',') {']
 (root/file).write_text('\n'.join(pre+entries+['}','']))
P('districts.json').write_text(json.dumps(districts,indent=2))
