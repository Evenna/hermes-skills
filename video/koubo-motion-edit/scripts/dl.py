import json,subprocess,os,concurrent.futures as cf
idx=json.load(open('index.json')); slug={i:s for v in idx.values() for s,i in v}
C={"texting":"4915","nighttext":"14669","bedphone":"24262","wake":"39780","watch":"16115","unlock":"17585","lockaside":"31412",
"call":"101027","vphone":"100880","callwoman":"39791","boothcall":"100852",
"resto":"29050","chef":"15875","cafe":"43248","waiter":"4672",
"salepage":"42136","discount":"49137","scroll":"42133","pkg":"42130","conveyor":"20770",
"calapp":"34197","caltab":"42629","plane":"28000","airport":"27760",
"hall":"23219","dcnight":"24033","login":"23030","racks":"23215",
"seed":"46091","seedgrow":"47540","plant":"46092","robotseed":"47263",
"clouds":"51105","citynight":"49878","street":"40746","insomnia":"51399","particles":"4407","stripes":"47596","mall":"31086"}
os.makedirs('raw',exist_ok=True)
def get(k):
    i=C[k]; out=f"raw/{k}.mp4"
    for v in ("720","1080"):
        r=subprocess.run(["curl","-sL","-o",out,"-w","%{http_code}",f"https://assets.mixkit.co/videos/{i}/{i}-{v}.mp4"],capture_output=True,text=True)
        if r.stdout=="200" and os.path.getsize(out)>50000: return k,v
    return k,None
meta={}
with cf.ThreadPoolExecutor(10) as ex:
    for k,v in ex.map(get,C):
        meta[k]={"id":C[k],"variant":v,"page":f"https://mixkit.co/free-stock-video/{slug.get(C[k],'')}-{C[k]}/"}; print(k,v)
json.dump(meta,open('clips.json','w'),indent=1)
