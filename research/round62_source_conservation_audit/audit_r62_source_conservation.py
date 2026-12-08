#!/usr/bin/env python3
"""Bounded independent R62 source-0 withdrawal/actual-edge certificate."""
import hashlib,json,sys
from collections import defaultdict
from fractions import Fraction as Q
from pathlib import Path
FIXED_SHA="21d03357934f4a736d491b395495101cb4c11470df0af4d06c7aeb65dae16d78"
CORE_F={tuple(sorted(e)) for e in {(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER={v:j for j,c in enumerate(SAT) for v in c}
SAT_F={tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES={(0,c[0]) for c in SAT}
C5={"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),"W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
WT={"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},"V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},"X1":{v:Q(1,5) for v in C5["X1"]},"X2":{v:Q(1,5) for v in C5["X2"]}}
class Reject(Exception):pass
def need(x,msg):
    if not x:raise Reject(msg)
def fr(x):return tuple(fr(y) for y in x) if isinstance(x,list) else x
def atom(x):return (isinstance(x,str),str(x))
def F(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER:return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and 0<=y<12)
    if isinstance(y,tuple) and y and y[0]=="o":return isinstance(x,int) and 0<=x<12
    return False
def pkpair(p):return tuple(sorted((fr(p[0]),fr(p[1])),key=atom))
def mk(m):return tuple(sorted((pkpair(p) for p in m),key=lambda p:tuple(map(atom,p))))
def cyc(c):
    c=tuple(map(fr,c));return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def fam(cs):return tuple(sorted((cyc(c) for c in cs),key=repr))
def phys(t):return (fr(t["root"]),fam(t["odd_cycles"]),fam(t["even_cycles"]),mk(t["matching"]))
def key_json(k):
    def ser(x):return [ser(y) for y in x] if isinstance(x,tuple) else x
    return {"root":ser(k[0]),"odd_cycles":[ser(c) for c in k[1]],
            "even_cycles":[ser(c) for c in k[2]],"matching":[ser(p) for p in k[3]]}
def sk(q,m,e):return (tuple(map(fr,q)),mk(m),fam(e))
def phi(e):return sum((Q(len(c),2*(len(c)-1)) for c in e),Q(0))
def stats(q,m,e):
    n=len(q);A=phi(e)+Q(n+1,2*n);r=sum(not F(v,z) for v in q for p in m for z in p)
    lp=da=0
    for i in range(n):
        for u,v in m:
            for x,y in ((u,v),(v,u)):
                a,b=F(q[i-1],x),F(q[(i+1)%n],y);lp+=int(a and b);da+=int(not a and not b)
    D=2*lp;need(D==4*(len(m)*n-r)+2*da,"source degree identity")
    beta=Q(1,4*n*A);K=max(Q(0),Q(len(m))-Q(r,n))/A;W=D*beta
    return {"D":D,"beta":beta,"K":K,"W":W,"f":beta/W if W else Q(0)}
def inv(t):
    root=fr(t["root"]);ev=tuple(tuple(map(fr,c)) for c in t["even_cycles"]);m=tuple(tuple(map(fr,p)) for p in t["matching"]);out=[]
    for ci,R in enumerate(ev):
        other=tuple(c for j,c in enumerate(ev) if j!=ci);n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]);path=tuple(R[(j+2+k)%n] for k in range(n-2));legal=F(root,path[0]) and F(root,path[-1])
            for d in (0,1):
                q=(root,)+(path if d==0 else tuple(reversed(path)));mm=m+(block,);z=stats(q,mm,other)
                out.append({"Q":q,"M":mm,"E":other,"block":block,"direction":d,"legal":legal,"qualified":legal and z["K"]>=1 and z["W"]>=1,**z})
    return out
def perfect(left,edges):
    if not left:return [()]
    u=min(left);out=[]
    for v in sorted(left-{u}):
        if (u,v) in edges:out.extend([((u,v),)+tail for tail in perfect(left-{u,v},edges)])
    return out
def signatures():
    out={}
    for name,C in C5.items():
        for root,w in WT[name].items():
            rem=set(C)-{root};edges={tuple(sorted((u,v))) for u in rem for v in rem if u<v and F(u,v)};ms=perfect(rem,edges)
            need(len(ms)==1,"R25 deletion matching not unique");key=(root,mk(ms[0]));need(key not in out,"R25 signature collision");out[key]=(name,w)
    need(len(out)==19,"R25 signature count");return out
def outputs(q,m,odd,e,pair):
    root=q[0];path=tuple(q[1:]);out=[]
    for eo,(x,y) in enumerate((tuple(pair),tuple(pair)[::-1])):
        if F(path[-1],x) and F(y,path[0]):
            cyc0=path+(x,y)
            for d,directed in enumerate((cyc0,tuple(reversed(cyc0)))):
                t={"root":root,"odd_cycles":[list(c) for c in odd],"even_cycles":[list(c) for c in e]+[list(directed)],"matching":[list(p) for p in m if pkpair(p)!=pkpair(pair)]}
                out.append((phys(t),eo,d,directed))
    return out
def positive_P(q,m,odd,e,sig):
    P=set();roots=[]
    for i,root in enumerate(q):
        qr=q[i:]+q[:i]
        for mi,pair in enumerate(m):
            residual=mk(p for p in m if pkpair(p)!=pkpair(pair));s=sig.get((root,residual))
            if s is None:continue
            name,w=s;out=outputs(qr,m,odd,e,pair);need(len(out)==4 and len({x[0] for x in out})==4,"R25 output multiplicity")
            P.update(x[0] for x in out);roots.append((root,name,w,mi,pair))
    return P,roots
def recovery(q,m,odd,e):
    core=[pkpair(p) for p in m if all(isinstance(v,int) and 0<=v<12 for v in p)]
    need(len(core)==2,"short source core-pair count");pair=min(core,key=lambda p:tuple(map(atom,p)))
    out=outputs(q,m,odd,e,pair);need(len(out)==4,"short recovery output count")
    return [(q[0],pair,eo,d,t,"short-core",q,directed) for t,eo,d,directed in out]
def edge_key(e):return (fr(e[0]),pkpair(e[1]),e[2],e[3],e[4],e[5])
def validate_edges(expected,got):need(set(expected)==set(got),"actual recovery edge set mismatch")
def validate_assoc(expected,got):need(set(expected)==set(got) and len(got)==len(set(got)),"source P_s pool association mismatch")
def validate_sw(t,claim):
    slots=inv(t);v=sum((z["beta"]*(1-1/z["W"]) for z in slots if z["legal"] and z["qualified"]),Q(0))
    need(Q(claim)==v,"receiver SW mismatch");return v
def run(path):
    raw=Path(path).read_bytes();need(hashlib.sha256(raw).hexdigest()==FIXED_SHA,"fixed-point SHA mismatch");d=json.loads(raw);sig=signatures()
    s=next(x for x in d["source_rows"] if x["source_id"]==0);k=s["source_key"];q=tuple(map(fr,k["Q"]));m=tuple(tuple(map(fr,p)) for p in k["matching"]);e=tuple(tuple(map(fr,c)) for c in k["retained_even"]);odd=SAT
    z=stats(q,m,e);f=z["f"];need(f==Q(s["f_s"])==Q(1,28),"source 0 f_s mismatch")
    P,roots=positive_P(q,m,odd,e,sig);pool={phys(x["pool_key"]):x for x in d["pool_keys"]}
    need(len(P)==4 and P.issubset(pool),"source 0 positive P_s target mismatch");ids=sorted(pool[x]["pool_id"] for x in P);need(ids==sorted(s["P_s_pool_ids"]),"source 0 P_s IDs mismatch")
    inc=[x for x in d["pool_inverse_incidences"] if x["source_id"]==0];incids=[x["pool_id"] for x in inc];validate_assoc(ids,incids);need(len(inc)==4,"source 0 incidence count")
    withdrawals=[];pool_receipts=[]
    for pkey in P:
        row=pool[pkey];slots=inv(row["pool_key"]);matches=[x for x in slots if x["qualified"] and sk(x["Q"],x["M"],x["E"])==sk(q,m,e)]
        need(len(matches)==1 and matches[0]["f"]==f,"source 0 qualified inverse / f_st mismatch")
        qualified=[x for x in slots if x["qualified"]];H=sum((x["beta"]/x["W"] for x in qualified),Q(0));S0=sum((x["beta"] for x in slots if not x["legal"]),Q(0));SK=sum((x["beta"] for x in slots if x["legal"] and not x["qualified"]),Q(0));SW=sum((x["beta"]*(1-1/x["W"]) for x in qualified),Q(0))
        need(sum((x["beta"] for x in slots),Q(0))==1 and H+S0+SK+SW==1,"pool inverse ledger conservation")
        name,w=sig[(pkey[0],pkey[3])];dirs=row["R25_directions"];fw=tuple(C5[name]);i=fw.index(pkey[0]);fw=fw[i:]+fw[:i];rv=tuple(reversed(C5[name]));i=rv.index(pkey[0]);rv=rv[i:]+rv[:i]
        need(len(dirs)==2 and [tuple(x["directed_R25_cycle"]) for x in dirs]==[fw,rv],"pool directed R25 signatures mismatch")
        need(all(phys(x["generated_physical_target_key"])==pkey and Q(x["root_weight"])==w for x in dirs),"pool R25 target/weight mismatch")
        h=2*w;rho=max(Q(0),H+h-1)/H;need(Q(row["h_t"])==h and Q(row["rho_t"])==rho and h==rho==1 and H==Q(2501,6622),"pool h/rho/H mismatch")
        wd=rho*f;withdrawals.append(wd);pool_receipts.append({"pool_id":row["pool_id"],"H":str(H),"h":str(h),"rho":str(rho),"f_st":str(f),"withdrawal":str(wd),"slots":len(slots)})
    ell=sum(withdrawals,Q(0));need(ell==f*len(P)==Q(1,7),"source 0 withdrawal mismatch")
    edges=recovery(q,m,odd,e);need(len(edges)==4 and len({x[4] for x in edges})==4,"source 0 recovery edge uniqueness")
    pi=Q(1,len(edges));per=ell*pi;need(per==Q(1,28),"source 0 per-edge restore")
    stored=[x for x in d["actual_recovery_edges"] if x["source_id"]==0];need(len(stored)==4,"source 0 stored edge count")
    expected={edge_key(x) for x in edges};recorded=set()
    for x in stored:
        op=x["operation"];recorded.add((fr(op["root"]),pkpair(op["borrowed_pair"]),op["endpoint_order"],op["directed_output_direction"],phys(x["receiver_key"]),op["kind"]))
        need(sk(x["source_key"]["Q"],x["source_key"]["matching"],x["source_key"]["retained_even"])==sk(q,m,e),"source 0 stored full source key mismatch")
        need(Q(x["per_exit_restore"])==per and Q(x["source_f_s"])==f and Q(x["source_loss"])==ell,"source 0 stored edge mass mismatch")
        need(tuple(op["directed_even"])==tuple(x["receiver_key"]["even_cycles"][-1]),"source 0 directed edge orientation mismatch")
        matches=[v for v in inv(x["receiver_key"]) if v["qualified"] and sk(v["Q"],v["M"],v["E"])==sk(q,m,e)]
        need(len(matches)==1 and Q(x["receiver_inverse_slot"]["f_s"])==matches[0]["f"],"source 0 receiver inverse association mismatch")
    validate_edges(expected,recorded)
    restored=sum((Q(x["per_exit_restore"]) for x in stored),Q(0));residual=ell-restored;need(restored==ell and residual==0,"source 0 conservation mismatch")
    # Re-sum actual receiver deltas from the edge list and compare complete keys.
    delta=defaultdict(Q);cnt=defaultdict(int)
    for x in d["actual_recovery_edges"]:delta[phys(x["receiver_key"])]+=Q(x["per_exit_restore"]);cnt[phys(x["receiver_key"])]+=1
    receivers={phys(x["receiver_key"]):x for x in d["receiver_columns"]};need(set(delta)==set(receivers),"receiver physical-key set mismatch")
    for key,row in receivers.items():need(delta[key]==Q(row["Delta_t"]) and cnt[key]==row["incoming_recovery_edges"],"receiver Delta / edge-count mismatch")
    target=edges[0][4];receiver=receivers[target];sw=validate_sw(key_json(target),receiver["SW"])
    # Exact global ledger cross-sums from sealed rows; these are not a global
    # independent re-enumeration of every source or receiver inverse family.
    loss=sum((Q(x["source_loss"]) for x in d["source_rows"]),Q(0));pool_rho_H=sum((Q(x["rho_t"])*Q(x["H_t"]) for x in d["pool_keys"]),Q(0));restore=sum((Q(x["per_exit_restore"]) for x in d["actual_recovery_edges"]),Q(0))
    zero={x["source_id"] for x in d["zero_ordinary_root_long_rows"]["rows"]};openmass=sum((Q(x["source_loss"]) for x in d["source_rows"] if x["source_id"] in zero),Q(0))
    need(len(zero)==720 and openmass==Q(1440,43),"zero-root OPEN mass mismatch")
    need(loss==pool_rho_H==Q(1800720,3311),"source-loss / pool-rhoH ledger cross-sum mismatch")
    need(restore==Q(1689840,3311) and loss-restore==openmass,"restore / open residual cross-sum mismatch")
    # Real same-checker negative controls.
    missing=False
    try:validate_edges(expected,{edge_key(x) for x in edges[:-1]})
    except Reject as ex:need(str(ex)=="actual recovery edge set mismatch","wrong missing-edge rejection");missing=True
    bad=incids.copy();bad[0]=next(i for i in range(len(d["pool_keys"])) if i not in set(ids));wrong_assoc=False
    try:validate_assoc(ids,bad)
    except Reject as ex:need(str(ex)=="source P_s pool association mismatch","wrong pool-association rejection");wrong_assoc=True
    wrong_sw=False
    try:validate_sw(key_json(target),Q(receiver["SW"])+Q(1,1763))
    except Reject as ex:need(str(ex)=="receiver SW mismatch","wrong SW rejection");wrong_sw=True
    need(missing and wrong_assoc and wrong_sw,"negative control not triggered")
    return {"source_id":0,"source_key":k,"D_I":z["D"],"K":str(z["K"]),"W":str(z["W"]),"beta":str(z["beta"]),"f_s":str(f),"selected_R25_roots":[{"root":r[0],"support":r[1],"weight":str(r[2]),"matching_index":r[3]} for r in roots],"P_s_pool_ids":ids,"pool_receipts":pool_receipts,"withdrawal":str(ell),"actual_recovery_edges":len(edges),"actual_edge_targets":[key_json(x[4]) for x in edges],"pi":str(pi),"restore_per_edge":str(per),"restored":str(restored),"residual":str(residual),"sample_receiver_SW":str(sw),"sample_receiver_Delta":str(delta[target]),"global_ledger_cross_sums":{"source_loss":str(loss),"pool_rho_H":str(pool_rho_H),"actual_edge_restore":str(restore),"zero_root_no_edge_rows":len(zero),"unrestored_open_mass":str(openmass)},"negative_controls":{"missing_actual_edge_rejected":missing,"wrong_source_pool_association_rejected":wrong_assoc,"wrong_SW_plus_1_over_1763_rejected":wrong_sw}}
def main(path,out):
    r=run(path);Path(out).write_text(json.dumps(r,indent=2,sort_keys=True)+"\n");print(json.dumps(r,sort_keys=True))
if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("usage: audit_r62_source_conservation.py fixed-point.json report.json")
    try:main(*sys.argv[1:])
    except Reject as ex:print("R62_SOURCE_CONSERVATION_REJECT: "+str(ex),file=sys.stderr);sys.exit(1)
