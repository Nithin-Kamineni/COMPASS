import math
import pulp
import os
import networkx as nx
import matplotlib.pyplot as plt
from collections import deque
import time
from multiprocessing import Pool
from collections import OrderedDict

class OrderedSet:
    def __init__(self, iterable=None):
        self._dict = OrderedDict()
        if iterable is not None:
            for item in iterable:
                self.add(item)

    def add(self, item):
        self._dict[item] = None

    def discard(self, item):
        self._dict.pop(item, None)

    def __contains__(self, item):
        return item in self._dict

    def __iter__(self):
        return iter(self._dict)

    def __len__(self):
        return len(self._dict)

    def __repr__(self):
        return f"OrderedSet({list(self._dict.keys())})"

    def pop(self, last=True):
        if not self._dict:
            raise KeyError("pop from an empty OrderedSet")
        key, _ = self._dict.popitem(last=last)
        return key

    def clear(self):
        self._dict.clear()

def is_one(value, tol=1e-5):
    if(value==None):
        return False
    return math.isclose(value, 1.0, abs_tol=tol)

print("Available solvers:", pulp.listSolvers())

def MILPOptimalPath(edges, input_nodes, output_nodes, nodes, K, timeLimit, preMap={}, timeSteps=0, target_M=50):
    # T = len(nodes) - len(input_nodes)  # Number of time steps equals the number of nodes
    T = timeSteps

    # Create the MILP problem instance
    prob = pulp.LpProblem("Memory_Minimization", pulp.LpMinimize)

    # node_process_count = 0
    # Initialize decision variables X (binary for first K steps, continuous after), Z, M, and C
    X = {}
    Z = {}
    print("T1:",T)
    for i in nodes:
        node_process_count = 0
        for t in range(T):
            if t <= K//2:
                X[(i, t)] = pulp.LpVariable(f"X_{i}_{t}", lowBound=0, cat="Binary")
                Z[(i, t)] = pulp.LpVariable(f"Z_{i}_{t}", lowBound=0, cat="Continuous")
                node_process_count+=1
            elif K//2 < t <= K//2 + (K//2)//5:
                X[(i, t)] = pulp.LpVariable(f"X_{i}_{t}", lowBound=0, cat="Binary")
                Z[(i, t)] = pulp.LpVariable(f"Z_{i}_{t}", lowBound=0, cat="Continuous")
                node_process_count+=min(5,timeSteps-node_process_count)
                if(node_process_count==timeSteps):
                    break
            elif(node_process_count>=K):
                node_process_count+=min(5,timeSteps-node_process_count)
                X[(i, t)] = pulp.LpVariable(f"X_{i}_{t}", lowBound=0, upBound=1, cat="Continuous")
                Z[(i, t)] = pulp.LpVariable(f"Z_{i}_{t}", lowBound=0, upBound=1, cat="Continuous")
                if(node_process_count==timeSteps):
                    break
            

    T = t+1
    print("T2:",T)

    for i in nodes:
        for t in range(T):
            if(f"X{i},{t}" in preMap):
                prob += X[(i, t)] == preMap[f"X{i},{t}"]
            if(f"Z{i},{t}" in preMap):
                prob += Z[(i, t)] == preMap[f"Z{i},{t}"]
            
    M = pulp.LpVariable("M", lowBound=0, cat="Continuous")
    C = pulp.LpVariable.dicts("C", [t for t in range(T)], lowBound=0, cat="Continuous")

    # Objective function: minimize the maximum memory M
    prob += M, "Objective"

    # Memory usage constraints
    for t in range(T):
        mem_sum = 0
        for i in nodes:
            if i not in input_nodes:
                if t > 0 and t <= K//2:
                # if t > 0 and t <= K:
                    mem_sum += X[(i, t)] - Z[(i, t - 1)]
                # else:
                #     mem_sum += X[(i, t)]  # No Z term for t = 0
        prob += mem_sum <= C[t]
        prob += C[t] <= M  # C^t should be less than or equal to max memory M

    # Precedence constraints for the DAG
    for (i, j) in edges:
        for t in range(T):
            prob += X[(j, t)] <= X[(i, t)]
            prob += Z[(i, t)] <= X[(j, t)]

    # Monotonicity of active nodes
    for i in nodes:
        for t in range(T - 1):
            prob += X[(i, t + 1)] >= X[(i, t)]
            prob += Z[(i, t + 1)] >= Z[(i, t)]

    # Activation constraints: Ensure exactly one new node becomes active at each time step until K//2 steps
    for t in range(T - 1):
        if(t<=(K//2)):
        # if(t<T-6):
            prob += pulp.lpSum([X[(i, t + 1)] - X[(i, t)] for i in nodes]) == 1
            # print("not min", 1)
        else:
            prob += pulp.lpSum([X[(i, t + 1)] - X[(i, t)] for i in nodes]) == min(5, timeSteps-t)
            # if(T-t+1)
            # print("min(5, timeSteps-t):", min(5, timeSteps-t), "timeSteps:",timeSteps, "t:",t)

    # Z_i^t can only be 1 if X_i^t has been processed
    for i in nodes:
        for t in range(T):
            prob += Z[(i, t)] <= X[(i, t)]

    # Ensure input nodes are ready from timestep 0
    if(preMap=={}):
        for i in input_nodes:
            prob += X[(i, 0)] == 1
            
    if(target_M==-1):
        prob.solve(pulp.CPLEX_CMD(msg=False, timeLimit=timeLimit))
        current_M = pulp.value(M)
        print("current_M:", current_M, T)
        return prob,M,C,X,Z
    else:
        current_M = 100
        previous_M = 100
        flag_m = 0
        print("time_limit_in_seconds",timeLimit)
        while current_M > target_M:
            # Remove existing upper bound constraint if it exists
            constraint_name = f"UpperBound_M_{current_M}"
            if constraint_name in prob.constraints:
                prob.constraints.pop(constraint_name)
            
            # Set a new upper bound for M
            prob += M <= current_M - 1, constraint_name
            
            # Solve the problem with the current upper bound
            prob.solve(pulp.CPLEX_CMD(msg=False, timeLimit=timeLimit))
            # prob.solve()
            
            # Update current_M to the new optimized value if a solution is found
            current_M = pulp.value(M)
            if(previous_M==current_M):
                flag_m+=1
                if(flag_m==2):
                    break
            else:
                flag_m=0
            previous_M = current_M
            
            print("current_M:",current_M, T)
            current_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
            print("Current Time:", current_time)
            
            if current_M is None:
                break  # Stop if solution is infesable
    
    return prob,M,C,X,Z

def OptimisationIterations(edges, input_nodes, output_nodes, nodes, K, timeLimit, target_M, debug=False):
    preMap = {}
    prevMap = {}
    
    processedNodes = OrderedSet([]) #processed nodes
    
    releasedOrderedSet = OrderedSet([])
    
    timeSteps = len(nodes) - len(input_nodes)+1 # Number of time steps equals the number of nodes
    minMem = 0

    stepMaps = []
    
    # Iteratively solve for K-step intervals
    for iteration in range(math.ceil(timeSteps / (K//2))+1):
        print("Timesteps:", timeSteps, "K:", K)
        startTimeiteration = time.time()
        prob,M,C,X,Z = MILPOptimalPath(edges, input_nodes, output_nodes, nodes, K, preMap = preMap, timeSteps = timeSteps, timeLimit = timeLimit, target_M=target_M)
        # debug = False

        print("duration of the iteration:",iteration, "Duration:",time.time() - startTimeiteration)
        if(pulp.value(M)!=None):
            minMem = max(pulp.value(M), minMem)

        if debug:
            # print(preMap, timeSteps)
            print(f"Iteration {iteration + 1}: Minimum memory required: {pulp.value(M)}")
            # for t in range(timeSteps):
            for t in range(min(timeSteps,K//2)):
                for i in nodes:
                    print(f"X_{i}_{t}: {pulp.value(X[(i, t)])}, Z_{i}_{t}: {pulp.value(Z[(i, t)])}")
                print(f"C_{t}: {pulp.value(C[t])}")
                print("---------------")
    
        
        print("(K//2)+1,timeSteps",(K//2)+1,timeSteps, C.keys())
        # Store values for the Kth timestep for the next iteration
        for t in range(min((K//2)+1,timeSteps)):
            stepMap = {"MemSteps":None, "Processed":None, "Released":[]}
            for i in nodes:
                if(is_one(pulp.value(X[(i, t)]))):  # Only fix nodes that have been set to 1
                    preMap[f"X{i},{0}"] = 1
                    processedNodes.add(i)
                if(is_one(pulp.value(Z[(i, t)]))):  # Only fix nodes that have been set to 1
                    preMap[f"Z{i},{0}"] = 1
                    processedNodes.add(i)
                    
            for i in nodes:
                if(is_one(pulp.value(X[(i, t)])) and f"X{i}" not in prevMap):
                    stepMap["Processed"] = str(i)
                if(is_one(pulp.value(Z[(i, t)])) and f"Z{i}" not in releasedOrderedSet):
                    stepMap["Released"].append(i)
                    releasedOrderedSet.add(f"Z{i}")

            prevMap = {}
            for i in nodes:
                if(is_one(pulp.value(X[(i, t)]))):
                    prevMap[f"X{i}"] = 1
                
            stepMap["MemSteps"] = pulp.value(C[t])
            # stepMap["MemSteps"] = pulp.value(M)

            if(stepMap["Processed"] and int(stepMap["Processed"]) not in input_nodes):            
                print("CAME HERE if")
                stepMaps.append(stepMap)
            print(stepMap)
            print("preMap.keys():",[keynode for keynode in preMap.keys() if keynode[0]=="X"])
                    
        timeSteps = len(nodes)
        for key in preMap:
            if(key[0]=="X"):
                timeSteps = timeSteps - 1
        timeSteps = timeSteps + 1 #starting step will not process
    return processedNodes, minMem, stepMaps