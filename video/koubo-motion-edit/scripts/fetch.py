import re,subprocess,json,concurrent.futures as cf
tags="smartphone phone-call notification mobile-phone restaurant shopping delivery calendar night-city bedroom sleeping cloud server data-center farm plants seedling maze typing-on-phone texting coupon sale airport package woman-phone vertical".split()
UA="Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/120 Safari/537.36"
def page(tag):
    h=subprocess.run(["curl","-sL","-A",UA,f"https://mixkit.co/free-stock-video/discover/{tag}/"],capture_output=True,text=True,timeout=40).stdout
    seen=[]
    for s,i in re.findall(r'free-stock-video/([a-z0-9-]+)-(\d+)/',h):
        if i not in [x[1] for x in seen]: seen.append((s,i))
    return tag,seen[:12]
F={}
with cf.ThreadPoolExecutor(8) as ex:
    for t,l in ex.map(page,tags): F[t]=l; print(t,[s[:40]+'-'+i for s,i in l])
json.dump(F,open('index.json','w'),indent=1)
