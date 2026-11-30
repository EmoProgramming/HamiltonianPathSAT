# Hamiltonian path using SAT solver Glucose.

## TODO LIST

### Python script

- [x] handle input problem
- [x] encode to CNF in format DIMACS CNF
- [x] call Glucose solver, find solution 
- [x] decodes back
- [x] print human-readable solution
- [ ] additional options and statistics of solving

### README
- [ ] problem description (parameters, constraints, examples, ...)
- [ ] encoding to CNF
- [ ] user documentation of python script
- [ ] example instances 
- [ ] experiments

## Documentation

### Problem Description

The Hamiltonian Path Problem is problem of determining wheter graph has Hamiltonian path. More specifically, let G be a directed graph, let S and T be vertices of graph G, then Hamiltonian path in graph G from S to T is path starting in vertex S using edges of G and visiting every vertex in graph once and ending in vertex T.

The Hamiltonian Path Problem is also defined for undirected graphs, however I will be using directed because they are more general. 

Similar problem to the Hamiltonian Path Problem is Hamiltonian Cycle Problem. The main difference is that the starting vertex and the ending vertex are the same. However, in my implementation I assume that every vertex will be visited exactly once, including the start and end vertices. Therefore, the starting and the ending vertices must be different.

In next parts I will be using terminology such as Hamiltonian Path between X and Y, which refers to Hamiltonian Path from vertex X to Y.

Not every graph contains Hamiltonian path between given pair of vertices, easiest counter example is disconnected graph, in which no Hamiltonian Path can exist between any pair of vertices.

There are also graphs where between given pair of vertices exists Hamiltonian Path and between others not. Moreover, there might be more than one Hamiltonian Path between the same two vertices. 

Below is example of valid input:

```
3 6
1 3
1 2
2 1
1 3
3 1
2 3
3 2
```

The first line contains number of vertices and number of edges, let's denote them $V$, $E$. Vertices are numbered from 1 to the number of vertices. 
The second line contains two vertices, the starting vertex $S$ and goal vertex $G$ of Hamiltonian Path. 
The following lines represents edges, on single line there are two vertices, which means that these two vertices are connected by edge.

### Encoding

The problem is using two sets of variables. The first is $e_{ij}$, which represents that edge that connects vertex $i$ with vertex $j$ is part of Hamiltonian Path. These variables will tell us the solution to the Hamiltonian Path Problem. The second is $p_{vk}$, which represents that vertex $v$ has position $k$.

#### Constraints

In my implementation Hamiltonian Path is described by these 4 constraints.

1. The path consist of $N-1$ edges. This is because if we want to visit every vertex exactly once, we will use exactly $N-1$ edges, by each edge we must visit vertex yet not visited.

2. Each vertex, except goal vertex $G$, has one outgoing edge. We must leave each veretex except goal vertex. 

3. Each vertex, except start vertex $S$, has one ingoing edge. We must enter each vertex except start vertex.

4. Selected edges for Hamiltonian Path must form a path.

These four constraints must give Hamiltonian Path. The 4. constraint ensures that we have path, the 1. ensures that its length is $N-1$. The 2. and 3. ensures that the path starts $S$ and ends in $G$.

#### Encoding to SAT

For the first 3 constraints we will use the first set of variable, in which $e_{ij}$ represents that the edge from vertex $i$ to vertex $j$ is part of Hamiltonian Path. 

For all these the same method will be used. First constraints says that exactly $N-1$ variables $e_{ij}$ must be true. The second constraint says that for every vertex (except goal vertex) exactly 1 variable from its outgoing edges must be taken and therefor must be true. Similiar for the third, for every vertex (except start vertex) exactly 1 variable must be taken from its ingoing edges. 

In all of above constraints exactly $n$ variables must be true from some set of variables of size $k$. Such statement we may encode by splitting into two parts: At most $n$ variables must be true. At least $n$ variables must be true.

#### Encoding of At most $n$ variables must be true (from $k$ variables)

Let $t = n+1$, let $V$ be set of variables of size $k$ from which $n$ variables must be true.

$\bigvee_{W \subset V, |W| = t} \bigwedge_{v \isin W} \neg v$

