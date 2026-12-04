import json,re,sys,collections
rows=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")]
for r in rows: r["pos"]=(r["page"]-1)*15+r["rank"]
def feats(r):
    t=r["title"]; kw=r["kw"]; kwn=kw.replace(" ","")
    return {
     "길이":len(t),
     "검색어 그대로 포함":kw in t,
     "검색어 띄어쓰기 무시 포함":kwn in t.replace(" ",""),
     "검색어로 시작":t.replace(" ","").startswith(kwn),
     "연도(2026/2027)":bool(re.search(r"202[67]",t)),
     "숫자(금액·%·개수)":bool(re.search(r"\d+\s*(만|억|원|%|%p|가지|개|배|일|월|년)",t)),
     "물음표":"?" in t,
     "쉼표로 2단":"," in t,
     "괄호":bool(re.search(r"[\(\[]",t)),
     "총정리/정리":"정리" in t,
     "방법":"방법" in t,
     "조건/자격":bool(re.search("조건|자격|대상",t)),
     "신청":"신청" in t,
     "꿀팁/팁":"팁" in t,
     "비교/차이":bool(re.search("비교|차이|vs",t,re.I)),
     "후기/직접/실제":bool(re.search("후기|직접|실제|해봤|써봤|써 봤|해 봤",t)),
     "이모지/특수기호":bool(re.search(r"[^\w\s\.,\?!\(\)\[\]%~·:\-'\"…/|&+]",t)),
    }
groups={"1~5위":[r for r in rows if r["pos"]<=5],"6~15위":[r for r in rows if 6<=r["pos"]<=15],"16~30위":[r for r in rows if r["pos"]>=16]}
F=list(feats(rows[0]).keys())
print("| 특징 | "+" | ".join(f"{g} ({len(v)})" for g,v in groups.items())+" |")
print("|---|"+"---|"*len(groups))
for f in F:
    cells=[]
    for g,v in groups.items():
        vals=[feats(r)[f] for r in v]
        cells.append(f"{sum(vals)/len(vals):.0f}자" if f=="길이" else f"{100*sum(vals)/len(vals):.0f}%")
    print(f"| {f} | "+" | ".join(cells)+" |")
# by platform top5
print()
for cat in ["지원금·정책","부동산·대출·금리","주식·경제","AI·IT"]:
    t5=[r for r in groups["1~5위"] if r["cat"]==cat]
    print(cat, "1~5위 평균길이", round(sum(len(r["title"]) for r in t5)/len(t5)), "물음표", round(100*sum("?" in r["title"] for r in t5)/len(t5)),"%", "연도", round(100*sum(bool(re.search(r"202[67]",r["title"])) for r in t5)/len(t5)),"%")
# dates freshness
print()
def age(d):
    m=re.match(r"(\d{4})\.(\d{2})\.(\d{2})",d)
    if not m: return None
    import datetime
    return (datetime.date(2026,12,4)-datetime.date(*map(int,m.groups()))).days
for g,v in groups.items():
    a=sorted(x for x in (age(r["date"]) for r in v) if x is not None)
    print(g,"글 나이 중간값",a[len(a)//2],"일 / 30일 이내",round(100*sum(x<=30 for x in a)/len(a)),"% / 1년 넘음",round(100*sum(x>365 for x in a)/len(a)),"%")
# sample top1 titles
print()
for r in sorted(groups["1~5위"],key=lambda r:(r["cat"],r["kw"],r["pos"])):
    if r["pos"]==1: print(r["cat"][:2],"|",r["kw"],"|",r["title"])
