import sys, time
L=int(sys.argv[1])
cnt=[0]*(L+1)
P=[[0]*4]
w=[]
def ok():
    n=len(w); Pn=P[n]
    for p in range(1,n//2+1):
        A=P[n-p]; B=P[n-2*p]
        if Pn[0]-A[0]==A[0]-B[0] and Pn[1]-A[1]==A[1]-B[1] and Pn[2]-A[2]==A[2]-B[2] and Pn[3]-A[3]==A[3]-B[3]: return False
    return True
def dfs():
    n=len(w); cnt[n]+=1
    if n==L: return
    for x in range(4):
        if n and w[-1]==x: continue
        q=P[n][:]; q[x]+=1; P.append(q); w.append(x)
        if ok(): dfs()
        w.pop(); P.pop()
t=time.time(); dfs(); print(cnt, time.time()-t)
