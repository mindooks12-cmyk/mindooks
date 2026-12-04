import json,sys,collections,re
rel=[json.loads(l) for l in open(sys.argv[1],encoding="utf-8")]
daum=collections.defaultdict(list)
for l in open(sys.argv[2],encoding="utf-8"):
    r=json.loads(l); daum[r["kw"]].append(r["title"].replace(" ",""))
print("seeds",len(rel),"empty",[r["kw"] for r in rel if not r["rel"]])
tot=sum(len(r["rel"]) for r in rel); print("related total",tot)
# suffix words
suf=collections.Counter()
for r in rel:
    seed=r["kw"].replace(" ","")
    for q in r["rel"]:
        rest=q.replace(" ","").replace(seed,"")
        for w in re.split(r"\s+",q):
            if w.replace(" ","") not in seed and len(w)>=2: suf[w]+=1
print("TOP suffix:",suf.most_common(45))
# rtl
rtl=collections.Counter(q for r in rel for q in r["rtl"]); print("RTL:",[q for q,_ in rtl.most_common(25)])
# opportunity: related query whose exact phrase (no spaces) appears in <=1 of 30 seed result titles
print()
out=[]
for r in rel:
    titles=daum[r["kw"]]
    for i,q in enumerate(r["rel"],1):
        qn=q.replace(" ","")
        hit=sum(qn in t for t in titles)
        out.append((r["cat"],r["kw"],i,q,hit))
json.dump(out,open(sys.argv[3],"w",encoding="utf-8"),ensure_ascii=False)
for cat in ["지원금·정책","부동산·대출·금리","주식·경제","AI·IT"]:
    L=[o for o in out if o[0]==cat and o[4]==0 and o[2]<=10 and o[3].replace(" ","")!=o[1].replace(" ","")]
    print(cat,len(L)); print("  ", " / ".join(f"{o[3]}" for o in L[:40]))
