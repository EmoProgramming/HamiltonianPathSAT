# Hamiltonian path using SAT solver Glucose.

## Problem Description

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

The first line contains number of vertices and number of edges, let's denote them $N$, $M$. Vertices are numbered from 1 to the number of vertices. 
The second line contains two vertices, the starting vertex $S$ and goal vertex $G$ of Hamiltonian Path. 
The following lines represents edges, on single line there are two vertices, which means that these two vertices are connected by edge.

## Encoding

The problem is using two sets of variables. The first is $e_{ij}$, which represents that edge that connects vertex $i$ with vertex $j$ is part of Hamiltonian Path. These variables will tell us the solution to the Hamiltonian Path Problem. The second is $p_{vk}$, which represents that vertex $v$ has position $k$.

### Constraints

In my implementation Hamiltonian Path is described by these 4 constraints.

1. The path consist of $N-1$ edges. This is because if we want to visit every vertex exactly once, we will use exactly $N-1$ edges, by each edge we must visit vertex yet not visited.

2. Each vertex, except goal vertex $G$, has one outgoing edge. We must leave each veretex except goal vertex. 

3. Each vertex, except start vertex $S$, has one ingoing edge. We must enter each vertex except start vertex.

4. Selected edges for Hamiltonian Path must form a path.

These four constraints must give Hamiltonian Path. The 4. constraint ensures that we have path, the 1. ensures that its length is $N-1$. The 2. and 3. ensures that the path starts $S$ and ends in $G$.

### First, second and third constraint

For the first 3 constraints we will use the first set of variable, in which $e_{ij}$ represents that the edge from vertex $i$ to vertex $j$ is part of Hamiltonian Path. 

For all these the same method will be used. First constraint says that exactly $N-1$ variables $e_{ij}$ must be true. The second constraint says that for every vertex (except goal vertex) exactly 1 variable from its outgoing edges must be taken and therefore must be true. Similiar for the third, for every vertex (except start vertex) exactly 1 variable must be taken from its ingoing edges. 

In all of above constraints exactly $r$ variables must be true from some set of variables of size $k$. Such statement we may encode by splitting into two parts: At most $r$ variables must be true. At least $r$ variables must be true.

#### Encoding of At most $r$ variables must be true (from $k$ variables)

Let $t = r+1$, let $V$ be set of variables of size $k$ from which $r$ variables must be true.

$\bigwedge_{W \subset V, |W| = t} \bigvee_{v \in W} \neg v$

Now if $r+1$ or more variables are set to be true, then the statement is not satisfied.

#### Encoding of At least $r$ variables must be true (from $k$ variables)

Let $s = k - r + 1$, let $V$ be set of variables of size $k$ from which $r$ variables must be true.

$\bigwedge_{W \subset V, |W| = s} \bigvee_{v \in W} v$

Now if $r-1$ or less variables are set to be true, then the statement is not satisfied.

#### Exactly $r$ variables must be true (from $k$ variables)

Now this statement may be used for first, second and third constraint, however with differenet variables. For the first constraint the set of variables will be all $e_{ij}$. For the second constraint for some vertex $v$ the set of variables will be all edges outgoing from $v$, and similiar for the third constraint, but ingoing edges.

### Last constraint

For the last contraint both sets of variables will be used. In the second set there is $p_{vk}$, which says that position of vertex $v$ is $k$. This set will have total of $N^2$ variables. For every vertex there are $N$ possible positions. 

For these variables are required these constraints:

$I.$ To a vertex may be assigned only one position.

$II.$ single position may contain only one vertex. 

These two conditions may be encoded by already shown approach which constrains exactly $r$ variables from $k$ to be true.
For the $I.$ exactly one of the $p_{vk}$ for every $k$ from $1$ to $N$ must be true (where $v$ is fixed).
For the $II.$ exactly one of the $p_{vk}$ for every $v$ from $1$ to $N$, must be true (where $k$ is fixed).

The last statement is following

$e_{ij} \implies \bigvee_{\forall l \in {1, ..., N-1}} (p_{i,l} \wedge p_{j,l+1})$

This statements says that if $e_{ij}$ is part of Hamiltonian Path, then position of $i$ must be right before position of $j$ in the Hamiltonian Path.

### Encoding to CNF

Only the last statement is not in CNF, however it may be converted. 

First, let's rename the variable names for better readability to following
$A \implies (B \wedge C) \vee (D \wedge E)...$

The CNF of above in the set notation looks like this:
{
    { $\neg A, B, D$ }
    { $\neg A, B, E$ }
    { $\neg A, C, D$ }
    { $\neg A, C, E$ }
}

From this the pattern could be found. In the first place there is always $\neg A$. In the second place there is always variable from the first bracket after implication symbol. In the third place there is value from the second bracket after implication symbol and so on.

The approach to see why it's true is by simplifying the implication. Firstly, remove it:
$\neg A \vee (B \wedge C) \vee (D \wedge E) ...$
And then by expanding $(\neg A \vee (B \wedge C))$. This would get us {{ $\neg A, B$ }, { $\neg A, C$ }}. Now after adding the next bracket $(D \wedge E)$, this will add either $D$ or $E$ at the end. This would continue similarly for statements with more brackets.


## User Documentation

Basic usage: 
```
hamiltonianPath.py [-h] [-i INPUT] [-o OUTPUT] [-s SOLVER] [-v {0,1}]
```

Command-line options:

* `-h`, `--help` : Show a help message and exit.
* `-i INPUT`, `--input INPUT` : The instance file. Default: "instances/input-triangle.in".
* `-o OUTPUT`, `--output OUTPUT` : Output file for the DIMACS format (i.e. the CNF formula).
* `-s SOLVER`, `--solver SOLVER` : The SAT solver to be used.
*  `-v {0,1}`, `--verb {0,1}` :  Verbosity of the SAT solver used.

## Example instances

* `input-triangle`: A triangle graph. (solvable)
* `input-rectangle.in`: A rectangle graph. (solvable)
* `input-random10.in`: A random graph on 10 vertices. (solvable)
* `input-path-unsat.in`: A path graph. (unsolvable)
* `input-no-edges-unsat.in`: A graph without edges. (unsolvable)
* `input-disconnected-unsat.in`: A disconnected graph. (unsolvable)
* `input-same-start-and-goal.in`: Start and end vertex are same. (unsolvable)
* `input-x-y.in`: Graphs with x vertices and y edges. (all solvable)

## Experiments

Below may be found experiments in which are measured execution time of the solver. The goal of experiments is to find out how much is increasing the time based on the number of vertices or edges. All the following instances are SAT.

| *number of vertices* | *number of edges* | *time (s)* |
|------------:|:-----------|:-----------:|
 3 | 3 | 0
 6 | 23 | 9
 6 | 24 | 17
 6 | 25 | 29
 6 | 26 | 49
 7 | 20 | 7
 7 | 21 | 14
 7 | 22 | 33
 7 | 23 | 68
 8 | 19 | 11
 8 | 20 | 30
 8 | 21 | 62
 9 | 19 | 17
 9 | 20 | 80
 10 | 19 | 39
 10 | 20 | 136

The experiments in the table suggest that the time is increasing rapidly as the number of vertices grows. This is noticeable when comparing the graphs with 20 edges. The time increases from 7 seconds for 7 vertices to 136 seconds for 10 vertices. However, more experiments would be needed to say something about how quickly the time grows. Also the structure of graph may play a role in the solving time. 

Time is similarly increasing as the number of edges grows. For 6 vertices from 9 seconds for 23 edges to 49 seconds for 26 edges. For 7 vertices from 7 seconds for 20 edges to 68 seconds for 23 edges. For 10 vertices from 39 seconds for 19 edges to 136 seconds for 20 edges. Also as the number of vertices increases the time is more sensitive to the number of edges. For example, for the graphs with 6, 7 or 8 vertices when added new edge the time is approximately 2 times longer than before, however for graph with 9 the it takes 17 seconds for 19 edges and 80 seconds for 20 edges, and for graph with 10 vertices it takes 39 seconds for 19 edges and 136 seconds for 20 edges.

More experiments would be needed to estimate the growth rate of solving time more accurately.