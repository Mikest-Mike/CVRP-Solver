def check_sum(solution,dist):
    if len(solution)==0:
        return 0
    cur=0
    cost=0
    for j in solution:
        cost+=dist[cur,j]
        cur=j
    cost+=dist[cur,0]
    return cost
def check_full_sum(solution,dist):
    cost=0
    for i in solution:
        cost+=check_sum(solution[i],dist)
    return cost