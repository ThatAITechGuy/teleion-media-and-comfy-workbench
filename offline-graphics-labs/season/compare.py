"""Compare Statistics Iceland tables SAM01102 and SAM01103 without network access."""
from pathlib import Path
from fractions import Fraction
import json,csv,calendar,hashlib
base=Path(__file__).resolve().parent

def read(p):
    return json.loads((base/p).read_text(encoding='utf-8-sig'))

def signature(p):
    data=(base/p).read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def table():
    reg=read('by-region.json')
    assert [k['text']for k in reg['columns'][:-1]]==['Citizenship','Year','Region','Month']
    data={}
    for row in reg['data']:
        people,yr,area,mo=row['key']
        assert people=='Total'
        index=(int(yr),int(mo))
        value=row['values'][0]
        if area=='5' or index==(2026,12):
            assert value=='..'
            continue
        assert value.isdigit() and area not in data.setdefault(index,{})
        data[index][area]=int(value)
    assert len(data)==119
    for k,row in data.items():
        assert set(row)==set('0123467') and sum(v for i,v in row.items() if i!='0')==row['0'],k
    other=read('nights.json')
    assert len(other['data'])==12
    for row in other['data']:
        mo,cit,yr,unit=row['key']
        assert cit=='0' and unit=='1'
        assert int(row['values'][0])==data[int(yr),int(mo)]['0']
    return {k:v['0']for k,v in data.items()}

def main():
    totals=table()
    def rate(a,b):
        return round(float(100*(Fraction(a,b)-1)),4)
    def perday(key):
        return Fraction(totals[key],calendar.monthrange(*key)[1])
    rows=[]
    for key in sorted(totals):
        yr,mo=key
        if yr==2017:continue
        prev=(yr,mo-1) if mo>1 else (yr-1,12)
        yoy=(yr-1,mo)
        now,before,last=(totals[k] for k in (key,prev,yoy))
        monthly,annual=rate(now,before),rate(now,last)
        daily_m=rate(perday(key),perday(prev))
        daily_y=rate(perday(key),perday(yoy))
        flip=(now-before)*(now-last)<0
        flip_per=(perday(key)-perday(prev))*(perday(key)-perday(yoy))<0
        assert (monthly*annual<0)==flip and (daily_m*daily_y<0)==flip_per
        clear=not any((2020,3)<=d<=(2022,12)for d in [prev,yoy,key])
        rows.append(dict(month=f'{yr}-{mo:02d}',hotel_nights=now,previous_month=before,
            year_ago=last,monthly_pct=monthly,annual_pct=annual,opposite=flip,
            per_day_monthly_pct=daily_m,per_day_annual_pct=daily_y,per_day_opposite=flip_per,
            outside_202003_to_202212=clear))
    with (base/'comparison.csv').open('w',encoding='utf-8',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    def describe(rs):
        return {'months':len(rs),'opposite':sum(x['opposite']for x in rs),'per_day_opposite':sum(x['per_day_opposite']for x in rs)}
    summary={'checked':'2026-12-27','series':'Statistics Iceland · overnight stays in year-round hotels',
        'query':'SAM01102','crosscheck':'SAM01103','monthly_totals_checked_against_regions':len(totals),
        'cross_table_matches':12,'all':describe(rows),
        'excluding_window':describe([r for r in rows if r['outside_202003_to_202212']]),
        'autumn':rows[-3:],
        'inputs':{n:signature(n) for n in ['by-region.json','nights.json']}}
    (base/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    print(summary['all'],summary['excluding_window'])
    for r in rows[-3:]:print([r[k]for k in list(r)[:9]])
if __name__=='__main__':main()
