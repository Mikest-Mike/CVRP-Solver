def Nearest_Neighbors_for_vehicle(problem,dist,demand,unvisited):
    result=[]
    capacity=problem['capacity']
    cur = 0
    cur_n = 0
    while True:
        cur_dem=0
        min_dist=100000
        for j in unvisited:
            if demand[j]<=capacity and dist[cur,j]<=min_dist:
                min_dist=dist[cur,j]
                cur_n = j
                cur_dem=demand[j]
        if cur_n!=cur:
            capacity-=cur_dem
            cur=cur_n
            result.append(cur_n)
            unvisited.remove(cur)
        else:
            break
    return result

def Nearest_Neighbors(problem,dist,demand):
    dim=problem['dimension']
    result={}
    unvisited=set(range(1,dim))
    i=1
    while unvisited:
        cur_route=Nearest_Neighbors_for_vehicle(problem,dist,demand,unvisited)
        result[i]=cur_route
        i+=1
    return result
def check_solution(problem,dist,demand,solution):
    total_cost=0
    for j in solution:
        cur_pos=0
        capacity=problem['capacity']
        for i in solution[j]:
            total_cost+=dist[cur_pos,i]
            cur_pos=i
            capacity-=demand[cur_pos]
        total_cost+=dist[cur_pos,0]
        if capacity<0:
            print('The solution is wrong, because the capacity is less than 0')
    return total_cost