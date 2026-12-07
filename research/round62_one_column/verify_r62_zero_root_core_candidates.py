#!/usr/bin/env python3
"""Independent read-only verifier for one zero-ordinary-root candidate audit."""
import hashlib,json,sys
from fractions import Fraction as Q
from pathlib import Path
EXPECTED_PROJECTION_SHA="3f87efce076c172e644eef00e40d7e55fc5cf37d0701ffd486d7224f7e1b5196"
SOURCE_ID=3240
CORE_F={tuple(sorted(e)) for e in {(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(0,6),(4,7),(7,8),(0,8),(4,9),(9,10),(0,10),(5,8),(7,9),(6,10),(5,7),(6,8),(0,11),(5,11),(10,11)}}
SAT=tuple(tuple(range(1000+5*j,1005+5*j)) for j in range(4))
OWNER={v:j for j,c in enumerate(SAT) for v in c}
SAT_F={tuple(sorted((c[i],c[(i+1)%5]))) for c in SAT for i in range(5)}
BRIDGES={(0,c[0]) for c in SAT}
C5={"T":(0,8,7,9,10),"U":(4,5,6,10,9),"V":(5,6,10,9,7),"W":(6,8,7,9,10),"X1":(4,5,11,10,9),"X2":(5,7,9,10,11)}
WEIGHTS={"T":{9:Q(1,2),10:Q(1,2)},"U":{9:Q(1,2),10:Q(1,2)},"V":{7:Q(3,8),9:Q(3,8),10:Q(1,4)},"W":{6:Q(1,2),8:Q(1,2)},"X1":{v:Q(1,5) for v in C5["X1"]},"X2":{v:Q(1,5) for v in C5["X2"]}}
def freeze(x): return tuple(freeze(y) for y in x) if isinstance(x,list) else x
def atom(x): return (isinstance(x,str),str(x))
def F(x,y):
    if x==y:return False
    if isinstance(x,int) and isinstance(y,int):
        if x in OWNER or y in OWNER:
            if x in OWNER and y in OWNER:return tuple(sorted((x,y))) in SAT_F
            return tuple(sorted((x,y))) in BRIDGES
        return tuple(sorted((x,y))) in CORE_F
    if isinstance(x,tuple) and x and x[0]=="o":
        return (isinstance(y,tuple) and y and y[0]=="o") or (isinstance(y,int) and y in range(12))
    if isinstance(y,tuple) and y and y[0]=="o": return isinstance(x,int) and x in range(12)
    return False
def pair(p): return tuple(sorted((freeze(p[0]),freeze(p[1])),key=atom))
def matching(m): return tuple(sorted((pair(p) for p in m),key=lambda p:tuple(map(atom,p))))
def cycle(c):
    c=tuple(map(freeze,c));return min((c[i:]+c[:i] for i in range(len(c))),key=lambda z:tuple(map(atom,z)))
def family(cs): return tuple(sorted((cycle(c) for c in cs),key=repr))
def key(t): return (freeze(t["root"]),family(t["odd_cycles"]),family(t["even_cycles"]),matching(t["matching"]))
def skey(q,m,e): return (tuple(map(freeze,q)),matching(m),family(e))
def phi(cs): return sum((Q(len(c),2*(len(c)-1)) for c in cs),Q(0))
def stat(q,m,e):
    n=len(q); A=phi(e)+Q(n+1,2*n); r=sum(not F(v,z) for v in q for ed in m for z in ed)
    good=bad=0
    for i in range(n):
        for u,v in m:
            for x,y in ((u,v),(v,u)):
                a,b=F(q[i-1],x),F(q[(i+1)%n],y); good+=int(a and b); bad+=int(not a and not b)
    D=2*good; beta=Q(1,4*n*A); K=max(Q(0),Q(len(m))-Q(r,n))/A; W=D*beta
    assert D==4*(len(m)*n-r)+2*bad
    return D,K,W,beta,beta/W if W else None
def slots(t):
    root=freeze(t["root"]);ev=tuple(tuple(map(freeze,c)) for c in t["even_cycles"]);m=tuple(tuple(map(freeze,p)) for p in t["matching"]);out=[]
    for ci,R in enumerate(ev):
        other=tuple(c for j,c in enumerate(ev) if j!=ci);n=len(R)
        for j in range(n):
            block=(R[j],R[(j+1)%n]);path=tuple(R[(j+2+k)%n] for k in range(n-2));legal=F(root,path[0]) and F(root,path[-1])
            for d in (0,1):
                q=(root,)+(path if d==0 else tuple(reversed(path)));mm=m+(block,)
                D,K,W,beta,fs=stat(q,mm,other);qual=legal and K>=1 and W>=1
                out.append({"ci":ci,"n":n,"j":j,"block":block,"direction":d,"Q":q,"M":mm,"E":other,
                    "legal":legal,"qual":qual,"D":D,"K":K,"W":W,"beta":beta,"fs":fs})
    return out
def fw(q,m,odd,e,p):
    path=tuple(q[1:]);out=[]
    for oi,(x,y) in enumerate((tuple(p),tuple(p)[::-1])):
        if F(path[-1],x) and F(y,path[0]):
            cyc=path+(x,y)
            for di,directed in enumerate((cyc,tuple(reversed(cyc)))):
                t={"root":q[0],"odd_cycles":[list(c) for c in odd],"even_cycles":[list(c) for c in e]+[list(directed)],
                   "matching":[list(z) for z in m if pair(z)!=pair(p)]}
                out.append((key(t),oi,di,directed))
    return out
def sigs():
    out={}
    for nm,cy in C5.items():
        for root,w in WEIGHTS[nm].items():
            rem=set(cy)-{root};edges={tuple(sorted((u,v))) for u in rem for v in rem if u<v and F(u,v)}
            def rec(L):
                if not L:return [()]
                u=min(L);ans=[]
                for v in sorted(L-{u}):
                    if (u,v) in edges:ans += [((u,v),)+z for z in rec(L-{u,v})]
                return ans
            sols=rec(rem)
            if len(sols)!=1:raise ValueError("nonunique support deletion")
            out[(root,matching(sols[0]))]=(nm,w)
    return out
def die(msg): raise SystemExit("VERIFY_REJECT: "+msg)
def verify(fixed,audit):
    sig=sigs();zr=next(x for x in fixed["zero_ordinary_root_long_rows"]["rows"] if x["source_id"]==SOURCE_ID)
    src=next(x for x in fixed["source_rows"] if x["source_id"]==SOURCE_ID)
    q=tuple(map(freeze,zr["source_key"]["Q"]));m=tuple(tuple(map(freeze,p)) for p in zr["source_key"]["matching"]);e=tuple(tuple(map(freeze,c)) for c in zr["source_key"]["retained_even"])
    source=skey(q,m,e);D,K,W,beta,fs=stat(q,m,e)
    if D!=86 or K!=Q(51,47) or W!=Q(129,94) or fs!=Q(1,86):die("source R21 weight mismatch")
    if zr["source_loss"]!="2/43" or len(src["P_s_pool_ids"])!=4:die("source full P_s/loss mismatch")
    ordinary=[i for i,v in enumerate(q) if isinstance(v,tuple) and v and v[0]=="o" and isinstance(q[i-1],tuple) and q[i-1][0]=="o" and isinstance(q[(i+1)%len(q)],tuple) and q[(i+1)%len(q)][0]=="o"]
    if ordinary:die("source unexpectedly has ordinary root")
    # Independently enumerate every source vertex x matching deletion and
    # derive the only R25-authorized forward operations from the original
    # positive root/deletion signatures.
    signature_table=sigs()
    allowed=[]
    for qi,root in enumerate(q):
        qrot=q[qi:]+q[:qi]
        for mi,p0 in enumerate(m):
            residual=matching(z for z in m if pair(z)!=pair(p0))
            entry=signature_table.get((root,residual))
            if entry is None: continue
            support,weight=entry
            outputs=fw(qrot,m,SAT,e,p0)
            if len(outputs)!=4 or len({x[0] for x in outputs})!=4:
                die("authorized R25 operation has wrong output multiplicity")
            allowed.append((qi,root,mi,p0,support,weight,outputs))
    if len(allowed)!=1:die("positive R25 root/deletion route set is not singleton")
    qi,root,mi,p0,support,weight,outputs=allowed[0]
    if (qi,root,mi,support)!=(0,10,0,"T"):die("unexpected authorized R25 route")
    if sum((weight for _ in (0,1)),Q(0))!=1:die("opposite R25 direction budget does not sum to one")
    pool_by_id={x["pool_id"]:x for x in fixed["pool_keys"]}
    pset={key(pool_by_id[i]["pool_key"]) for i in src["P_s_pool_ids"]}
    expected={};poolhit=0
    for mi,p in enumerate(m):
        for k,oi,di,directed in fw(q,m,SAT,e,p):
            if k in pset:poolhit+=1;continue
            if k in expected:die("duplicate candidate physical key")
            expected[k]=(mi,p,oi,di,directed)
    if poolhit!=4 or len(expected)!=8:die("forward candidate count or selected-pool hit mismatch")
    authorized_outside=[x for x in outputs if x[0] not in pset]
    if len(authorized_outside)!=0:die("authorized positive R25 route leaves full P_s")
    if len(outputs)!=4 or sum((weight for _ in (0,1)),Q(0))!=1:
        die("positive R25 source-row budget is not conserved")
    if ordinary or 12*len(ordinary)!=0:
        die("R52 ordinary-root exit family is nonempty for zero-root source")
    obstruction=audit.get("row_transport_obstruction",{})
    if Q(obstruction.get("source_loss","0"))!=Q(2,43):die("wrong source loss")
    if Q(obstruction.get("opposite_direction_total_budget","0"))!=1:die("wrong R25 budget identity")
    if obstruction.get("authorized_positive_R25_signatures")!=1:die("wrong authorized route count")
    if obstruction.get("authorized_positive_R25_outputs_in_full_P_s")!=4:die("authorized outputs not all in P_s")
    if obstruction.get("authorized_positive_R25_outputs_outside_full_P_s")!=0:die("authorized route leaks outside P_s")
    if obstruction.get("R52_ordinary_exit_count")!=0:die("R52 ordinary exits unexpectedly present")
    if obstruction.get("R50_row_balance_requires_pi_total")!="1":die("R50 row probability budget missing")
    if obstruction.get("R52_available_exit_distribution_size")!=0:die("R52 exit set not empty")
    if obstruction.get("cross_source_exchange_allowed") is not False:die("unauthorized cross-source exchange")
    delta_map={};incoming_map={}
    for er in fixed["actual_recovery_edges"]:
        ek=key(er["receiver_key"]);delta_map[ek]=delta_map.get(ek,Q(0))+Q(er["per_exit_restore"])
        incoming_map[ek]=incoming_map.get(ek,0)+1
    candidates=audit.get("candidate_columns")
    if not isinstance(candidates,list) or len(candidates)!=8:die("missing candidate edge/column")
    actual_keys=[]
    for c in candidates:
        rk=key(c["receiver_key"]);actual_keys.append(rk)
        if rk not in expected:die("wrong receiver physical key/root")
        mi,p,oi,di,directed=expected[rk];op=c["operation"]
        if op["root"]!=q[0] or op["matching_index"]!=mi or op["endpoint_order"]!=oi or op["directed_output_direction"]!=di:die("forward operation witness mismatch")
        if pair(op["borrowed_pair"])!=pair(p):die("borrowed pair mismatch")
        if c["P_s_pool_hit"] or c["duplicate_physical_target"]:die("candidate hits selected P_s or duplicates")
        if c["source_id"]!=SOURCE_ID or skey(c["source_key"]["Q"],c["source_key"]["matching"],c["source_key"]["retained_even"])!=source:die("wrong complete source key")
        inv=slots(c["receiver_key"]);matches=[x for x in inv if skey(x["Q"],x["M"],x["E"])==source]
        if len(matches)!=1:die("candidate inverse slot is not unique")
        sl=matches[0]
        if not sl["legal"] or not sl["qual"]:die("candidate inverse slot not endpoint/KW qualified")
        claim=c["inverse_slot"]
        if (claim["component_index"],claim["even_length"],claim["block_index"],claim["direction"])!=(sl["ci"],sl["n"],sl["j"],sl["direction"]):die("inverse slot identity mismatch")
        if Q(claim["K"])!=sl["K"] or Q(claim["W"])!=sl["W"] or Q(claim["beta"])!=sl["beta"]:die("inverse slot weights mismatch")
        quals=[x for x in inv if x["qual"]]
        H=sum((x["beta"]/x["W"] for x in quals),Q(0));S0=sum((x["beta"] for x in inv if not x["legal"]),Q(0))
        SK=sum((x["beta"] for x in inv if x["legal"] and not x["qual"]),Q(0))
        SW=sum((x["beta"]*(1-1/x["W"]) for x in quals),Q(0))
        if H+S0+SK+SW!=1:die("receiver ledger conservation")
        delta=delta_map.get(rk,Q(0));incoming=incoming_map.get(rk,0);col=c["column"]
        claimed_delta=Q(col["existing_Delta"]);claimed_available=Q(col["available_after_S0_SK"])
        if claimed_available-H-claimed_delta<0:die("CAPACITY_OVERLOAD")
        if claimed_delta!=delta or incoming!=col["existing_incoming_edges"]:die("existing Delta not derived from actual edge table")
        if claimed_available!=1-S0-SK:die("available capacity not independently recomputed")
        if Q(col["H"])!=H or Q(col["S0"])!=S0 or Q(col["SK"])!=SK or Q(col["SW"])!=SW:die("H/S0/SK/SW mismatch")
        if Q(col["remaining_margin"])!=claimed_available-H-claimed_delta:die("margin mismatch")
        if c["positive_R25_signature"] is not None:die("candidate falsely claims positive R25 signature")
        if c["ordinary_R52_root"] or c["authorized_for_allocation"]:die("unauthorized core-root refill")
        if Q(c["allocated_restore_weight"])!=0:die("unauthorized restore weight")
    if len(set(actual_keys))!=8 or set(actual_keys)!=set(expected):die("candidate edge set differs from independent forward set")
    if audit.get("allocation",{}).get("authorized_edges")!=0:die("unauthorized allocation count")
    if audit.get("allocation",{}).get("candidate_edge_weights_allocated")!="0":die("candidate allocation weight")
    if audit.get("status")!="ALGEBRAIC_CANDIDATES_FOUND_BUT_NO_AUTHORIZED_RESTORATION_EDGE; source remains OPEN":die("wrong status")
    print("READ_ONLY_INDEPENDENT_VERIFICATION=ACCEPT")
def main():
    if len(sys.argv)!=3:raise SystemExit("usage: verifier projection.json candidate_audit.json")
    raw=Path(sys.argv[1]).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=EXPECTED_PROJECTION_SHA:die("fixed-point projection SHA mismatch")
    fixed=json.loads(raw);audit=json.loads(Path(sys.argv[2]).read_text());verify(fixed,audit)
if __name__=="__main__":main()
