import re,subprocess,json,os,concurrent.futures as cf
tags="office business-meeting signing-contract handshake server data-center programming code typing stairs electric-plug socket wires welding factory assembly-line robot calendar stamp door money dollar city-night skyscraper teamwork presentation documents paper whiteboard dashboard clock ruler key lock chess abstract-technology circuit-board".split()
UA="Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36"
found={}
def page(tag):
    try:
        h=subprocess.run(["curl","-sL","-A",UA,f"https://mixkit.co/free-stock-video/discover/{tag}/"],capture_output=True,text=True,timeout=40).stdout
    except Exception: return tag,[]
    return tag,re.findall(r'free-stock-video/([a-z0-9-]+)-(\d+)/',h)
with cf.ThreadPoolExecutor(8) as ex:
    for tag,lst in ex.map(page,tags):
        seen=[]
        for slug,i in lst:
            if i not in [x[1] for x in seen]: seen.append((slug,i))
        found[tag]=seen[:7]; print(tag,len(seen))
json.dump(found,open("index.json","w"),ensure_ascii=False,indent=1)
