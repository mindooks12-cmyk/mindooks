"""다음 통합검색의 연관 검색어(NSJ)와 실시간 이슈(RTL)를 모은다. 사용: python3 -I rel.py 수집.py경로 out.jsonl"""
import json,re,html,time,random,subprocess,sys,urllib.parse,importlib.util
spec=importlib.util.spec_from_file_location("k",sys.argv[1]); src=open(sys.argv[1],encoding="utf-8").read()
KW=eval(re.search(r"KW = (\{.*?\n\})",src,re.S).group(1))
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
def grab(s,da):
    out=[]
    for q in re.findall(r'href="[^"]*?[?&]q=([^"&]+)[^"]*?DA='+da+'"',s):
        q=urllib.parse.unquote_plus(html.unescape(q))
        if q not in out: out.append(q)
    return out
with open(sys.argv[2],"w",encoding="utf-8") as f:
    for cat,kws in KW.items():
        for k in kws:
            u="https://search.daum.net/search?w=tot&q="+urllib.parse.quote_plus(k)
            s=subprocess.run(["curl","-sS","-m","30","-A",UA,"-H","Accept-Language: ko-KR,ko",u],capture_output=True).stdout.decode("utf-8","ignore")
            rel,rtl=grab(s,"NSJ"),grab(s,"RTL")
            f.write(json.dumps(dict(cat=cat,kw=k,rel=rel,rtl=rtl),ensure_ascii=False)+"\n"); f.flush()
            print(cat,k,len(rel),flush=True)
            if len(s)<1000: print("WARN short",flush=True); time.sleep(30)
            time.sleep(random.uniform(2.0,3.5))
print("DONE")
