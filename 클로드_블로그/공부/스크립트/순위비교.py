"""두 시점의 다음 블로그 검색 결과(jsonl)를 비교한다. 사용: python3 compare.py A.jsonl B.jsonl 이름A 이름B"""
import json,sys,collections,re,datetime
A,B,na,nb=sys.argv[1:5]
def load(p):
    d=collections.defaultdict(dict)
    for l in open(p,encoding="utf-8"):
        r=json.loads(l); r["pos"]=(r["page"]-1)*15+r["rank"]; u=r["url"].split("?")[0].rstrip("/")
        if u not in d[r["kw"]] or r["pos"]<d[r["kw"]][u]["pos"]: d[r["kw"]][u]=r
    return d
a,b=load(A),load(B)
kws=[k for k in a if k in b]
def top(d,k,n): return {u:r for u,r in d[k].items() if r["pos"]<=n}
def host(u):
    h=u.split("/")[2]
    return "blog.naver.com/"+u.split("/")[3] if h=="blog.naver.com" else h
same10=[];same1=0;new_age=[];moves=[]
gain=collections.Counter();lose=collections.Counter();rows=[]
for k in kws:
    ta,tb=top(a,k,10),top(b,k,10)
    ov=len(set(ta)&set(tb)); same10.append(ov)
    a1=[u for u,r in ta.items() if r["pos"]==1]; b1=[u for u,r in tb.items() if r["pos"]==1]
    s1=a1==b1; same1+=s1
    for u in set(ta)&set(tb): moves.append(abs(ta[u]["pos"]-tb[u]["pos"]))
    for u in set(tb)-set(ta):
        gain[host(u)]+=1
        m=re.match(r"(\d{4})\.(\d{2})\.(\d{2})",tb[u]["date"])
        if m: new_age.append(m.group(0))
    for u in set(ta)-set(tb): lose[host(u)]+=1
    rows.append((k,a[k] and tb and ov,s1,(tb[b1[0]]["title"][:30] if b1 else "-")))
n=len(kws)
print(f"## 다음 순위 변화: {na} → {nb}\n")
print(f"- 비교한 검색어: {n}개")
print(f"- 상위 10위 중 그대로 남은 글: 평균 {sum(same10)/n:.1f}개")
print(f"- 1위가 그대로인 검색어: {same1}개 ({same1*100//n}%)")
if moves: print(f"- 남은 글의 순위 이동: 평균 {sum(moves)/len(moves):.1f}칸, 그대로인 글 {sum(m==0 for m in moves)*100//len(moves)}%")
print(f"- 새로 10위 안에 들어온 글: {sum(10-x for x in same10)}개")
if new_age:
    c=collections.Counter(new_age); print("- 새로 들어온 글의 발행일 (많은 순): "+", ".join(f"{d} {v}개" for d,v in c.most_common(6)))
print("\n### 10위 안에 새로 많이 들어온 블로그\n")
for h,v in gain.most_common(10): print(f"- {h}: +{v}")
print("\n### 10위 밖으로 많이 밀려난 블로그\n")
for h,v in lose.most_common(10): print(f"- {h}: -{v}")
print("\n### 검색어별 (상위 10위 유지 개수가 적은 순)\n\n| 검색어 | 10위 유지 | 1위 유지 | 지금 1위 |\n|---|---|---|---|")
for k,ov,s1,t in sorted(rows,key=lambda x:x[1]): print(f"| {k} | {ov}/10 | {'✅' if s1 else '❌'} | {t} |")
