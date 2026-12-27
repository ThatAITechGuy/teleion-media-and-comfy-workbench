"""Original text alternatives. The English pilot has no spoken audio."""
import pathlib, os
os.chdir(pathlib.Path(__file__).resolve().parent)
cues=[
(0,4,'Same size. One starts|37 frames too early.','Mismo tamaño. Un corte empieza|37 fotogramas antes.','Pareho ang laki. Mas maaga|ng 37 frame ang isa.'),
(4,6.5,'At 24 fps, two seconds|means 48 frames.','A 24 fps, dos segundos|son 48 fotogramas.','Sa 24 fps, 48 frame|ang dalawang segundo.'),
(6.5,9,'We want frames 37 through 84.','Queremos los fotogramas 37 a 84.','Gusto natin ang frame 37 hanggang 84.'),
(9,11.5,'Cut A kept 85 packets.','El corte A guardó 85 paquetes.','May 85 packet sa kopyang A.'),
(11.5,14,'The decoder skipped the first 37.','El decodificador omitió|los primeros 37.','Nilaktawan ng decoder ang unang 37.'),
(14,16.5,'Cut B shifted the timestamps.','B cambió las marcas de tiempo.','Binago sa B ang mga timestamp.'),
(16.5,19,'All 85 frames became visible.','Aparecieron los 85 fotogramas.','Lumabas ang lahat ng 85 frame.'),
(19,21.5,'Cut C selected frames|after decoding.','C eligió los fotogramas|tras decodificar.','Sa C, pumili ng frame|matapos i-decode.'),
(21.5,24,'All 48 matched the target.','Los 48 coincidieron con el objetivo.','Tugma ang lahat ng 48 frame.'),
(24,27,'We tested 36 more cuts|at three frame rates.','Probamos 36 cortes más|a tres frecuencias de imagen.','Sinubukan ang 36 pang cut|sa tatlong frame rate.'),
(27,30,'Matches per 12 trials|A = 6   B = 3   C = 12','Aciertos en 12 pruebas|A = 6   B = 3   C = 12','Tugma sa 12 pagsubok|A = 6   B = 3   C = 12'),
(30,33,'Check the first and last frames,|then count them.','Revisa los dos extremos|y cuenta los fotogramas.','Suriin ang una at huling frame.|Bilangin ang lahat.'),
(33,35,'Other players can differ.','Otros reproductores pueden variar.','Maaaring mag-iba sa ibang player.')]
def time(t):
 return '00:00:%02d,%03d'%(int(t),int((t%1)*1000))
for i,lang in enumerate(['en','es','fil'],2):
 out=[];cps=[]
 for n,x in enumerate(cues,1):
  a,b=x[:2];t=x[i].replace('|','\n')
  assert b>a and (a==0 if n==1 else a==cues[n-2][1])
  assert max(map(len,t.splitlines()))<=40
  out.append(f'{n}\n{time(a)} --> {time(b)}\n{t}\n')
  cps.append((round(len(t.replace(chr(10),''))/(b-a),1),n))
 pathlib.Path('Frame-37.'+lang+'.srt').write_text('\n'.join(out))
 assert max(cps)[0]<=17
 print(lang,sorted(cps,reverse=True)[:4])
