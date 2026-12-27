from pathlib import Path
import json,csv,zipfile,os
P=Path
os.chdir(P(__file__).resolve().parent)
captions=json.loads(P('captions.json').read_text())
view=P('page.html').read_text().replace('__WORDS__',json.dumps(captions,ensure_ascii=False))
P('index.html').write_text(view)
with open('Caption-drafts.csv','w',newline='',encoding='utf-8-sig')as f:
 w=csv.writer(f);w.writerow(['language','variant','label','closing','use'])
 for code,row in captions.items():
  for i,head in enumerate(row['labels']):w.writerow([code,i+1,head,row['one'],'comparison'if i<2 else'draft'])
with open('Study-sheet.csv','w',newline='',encoding='utf-8-sig')as f:
 w=csv.writer(f);w.writerow(['task','language','group','condition','assigned','missing_responses','two_reviewers_agree_correct','adjudicated_correct','notes'])
 for code in captions:
  for topic,groups,cases in [('M05',['general'],['small job first','tools first']),('M06',['office','field'],['email','orders'])]:
   for group in groups:
    for case in cases:w.writerow([topic,code,group,case,'','','','',''])
download=P.home()/'Downloads/Teleion-Intel-Bits-2026-12-27/Meme-studio.zip'
with zipfile.ZipFile(download.with_suffix('.building'),'w',zipfile.ZIP_DEFLATED) as z:
 for name in ['one-screw.png','inbox.png','One-screw-prompt.txt','Inbox-prompt.txt','Caption-drafts.csv','Study-sheet.csv','NOTES.md','captions.json']:
  z.write(name,name)
 z.writestr('index.html',view.replace('../index.html','NOTES.md').replace('Creator guide ↗','Study notes ↗'))
with zipfile.ZipFile(download.with_suffix('.building'))as z:assert z.testzip()is None
download.with_suffix('.building').replace(download)
print('Files',download.stat().st_size)
