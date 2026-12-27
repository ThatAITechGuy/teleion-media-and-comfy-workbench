from pathlib import Path
import sys,json,threading,http.server,csv,collections
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'T03'))
import descent as d
z=d.read();nodes=d.tree(z);sites=d.markers(z)
full=json.loads((base.parent/'T03/timeline.json').read_text())
bodies={d.name(k):v.samples.tobytes()for k,v in nodes.items()}
class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def do_GET(self):
        if self.path not in bodies:self.send_error(404);return
        blob=bodies[self.path]
        self.send_response(200);self.send_header('Content-Type','application/octet-stream')
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(blob)));self.end_headers();self.wfile.write(blob)
    def log_message(self,*args):pass
server=http.server.HTTPServer(('127.0.0.1',0),Handler)
worker=threading.Thread(target=server.serve_forever,daemon=True)
worker.start()
raw={};rows=[]
try:
    for length in [240,60,24,12]:
        d.FRAMES=length
        for rep in range(3):
            for cap in [4,0]:
                for threshold in ([16,8] if rep%2==0 else [8,16]):
                    key=f'{threshold}-{cap}'
                    result=d.run(nodes,sites,server.server_port,threshold,cap,rep)
                    if length==240:assert result==full['trials'][key]
                    if cap:assert result['tiles']<=1+4*(length-1)
                    ident=f'{length}-{key}'
                    if rep:assert result==raw[ident]
                    else:raw[ident]=result
                    final=result['frames'][-1]['mask'].bit_count()
                    ever=sum(p['first'] is not None for p in result['points'])
                    period=sum(p['ready_frames'] for p in result['points'])
                    assert period==sum(p['mask'].bit_count()for p in result['frames'])
                    rows.append(dict(frames=length,trial=rep+1,quota=cap or 'all',threshold=threshold,requests=result['tiles'],bytes=result['total_bytes'],last_ready=final,ever=ever,point_frames=period))
                    if not rep:print(length,cap or 'all',threshold,final,ever,period,result['total_bytes'],flush=True)
finally:
    server.shutdown();server.server_close();worker.join(timeout=2)
with (base/'speed.csv').open('w',newline='')as fp:
    w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
(base/'log.json').write_text(json.dumps(raw,separators=(',',':')))
