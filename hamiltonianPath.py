from itertools import combinations
from itertools import product

import subprocess

from argparse import ArgumentParser

def load_instance(input_file_name):
    global NUMBER_OF_VERTICES, NUMBER_OF_EDGES, START_VERTEX, GOAL_VERTEX, ATOMIC_STATEMENTS
    global out_edges, in_edges, vertices, edge_in_graph, edges, neighbors

    edges = {} # edges[i] is edge i-th in the input
    vertices = [] # all vertices from 1, ..., NUMBER_OF_VERTICES
    edge_in_graph = [] # edge in position edges[i] is in Hamiltonian path
    ATOMIC_STATEMENTS = [] # all atomic statements used in final CNF


    with open(input_file_name, "r") as file:
        NUMBER_OF_VERTICES, NUMBER_OF_EDGES = map(int, file.readline().split())
        START_VERTEX, GOAL_VERTEX = map(int, file.readline().split()) # start and end of hamiltonian path

        if (START_VERTEX == GOAL_VERTEX):
            raise ValueError("Start and goal vertex must be different.")

        out_edges = {vertex+1:[] for vertex in range(NUMBER_OF_VERTICES)} # out_edges[i] are all edges that ends in vertex i
        in_edges = {vertex+1:[] for vertex in range(NUMBER_OF_VERTICES)} 

        neighbors = {vertex+1:[] for vertex in range(NUMBER_OF_VERTICES)}

        for i in range(NUMBER_OF_EDGES):
            edge_in_graph.append(i+1)
            ATOMIC_STATEMENTS.append(i+1) # it is also atomic statement
            vertices.append(i+1)

        number_of_edge = 1

        for line in range(NUMBER_OF_EDGES):
            line = map(int, file.readline().split())
            if line:

                u, v = [int(i) for i in line]

                edges[number_of_edge] = [u, v]

                out_edges[u].append(number_of_edge)

                in_edges[v].append(number_of_edge)

                neighbors[u].append(v)

            number_of_edge += 1
    

    return edges


def encode():

    cnf = [] # final cnf to solver

    if (NUMBER_OF_EDGES == 0):
        return [[]], len(ATOMIC_STATEMENTS)

    restrict_number_of_edges(cnf) # exactly NUMBER_OF_VERTICES - 1 edges must be in hamiltonian path
    restrict_degrees_of_path(cnf) # each vertex must have 1 in and 1 out edges except start and goal vertex

    position_statements = vertex_positions() # helper statements, vertex i is on position j

    restrict_to_be_path(cnf, position_statements)

    return cnf, len(ATOMIC_STATEMENTS)




def restrict_number_of_edges(cnf):
        new_cnf = exactly_n_from_k(edge_in_graph, NUMBER_OF_VERTICES-1, len(edge_in_graph))
        cnf += new_cnf

def exactly_n_from_k(variables, n, k): # add cnf statement, that exactly n variables must be satisfied

    if n > k:
        return [[]]

    new_cnf = []
    combs = combinations(variables, k - n + 1)
    for comb in combs:
        condition = []

        for atomic_statement in comb:
            condition.append(atomic_statement)
        
        new_cnf.append(condition)

    combs = combinations(variables, n+1)
    for comb in combs:
        condition = []
        
        for atomic_statement in comb:
            condition.append(-atomic_statement)

        new_cnf.append(condition)

    return new_cnf


def restrict_degrees_of_path(cnf): # degree of every vertex, except goal vertex, is 1

    for vertex in in_edges:

        if vertex == START_VERTEX: # skip start vertex, because its deg of in edges must be 0
            continue

        variables = in_edges[vertex]
        cnf_for_deg_in = exactly_n_from_k(variables, 1, len(variables))
        cnf += cnf_for_deg_in
        #print(cnf_for_deg_in)

    for vertex in out_edges:

        if vertex == GOAL_VERTEX:
            continue

        variables = out_edges[vertex]
        cnf_for_deg_out = exactly_n_from_k(variables, 1,  len(variables))
        cnf += cnf_for_deg_out
        #print(cnf_for_deg_out)

def restrict_to_be_path(cnf, position_statements): # the edges must create one path from start to goal

    every_vertex_one_position(position_statements, cnf)
    every_position_one_vertex(position_statements, cnf)

    path_from_start_to_goal(position_statements, cnf)



def vertex_positions():
    atomic_statements_size = len(ATOMIC_STATEMENTS)
    atomic_statement_index = atomic_statements_size + 1

    # position_statements[i][j] - vertex i has position j
    position_statements = [[] for _ in range(NUMBER_OF_VERTICES)]

    for i in range(NUMBER_OF_VERTICES):

        for j in range(NUMBER_OF_VERTICES):

            position_statements[i].append(atomic_statement_index)
            ATOMIC_STATEMENTS.append(atomic_statement_index)
            atomic_statement_index += 1

    return position_statements

def every_vertex_one_position(position_statements, cnf): # each vertex may have only 1 position

    for vertex_positions in position_statements:
        cnf_vertex_one_position = exactly_n_from_k(vertex_positions, 1, len(vertex_positions))
        cnf += cnf_vertex_one_position
        #print(cnf_vertex_one_position)

def every_position_one_vertex(position_statements, cnf):

    for i in range(NUMBER_OF_VERTICES):

        vertices_at_one_position = []

        for j in range(NUMBER_OF_VERTICES):

            vertices_at_one_position.append(position_statements[j][i])

        cnf_position_one_vertex = exactly_n_from_k(vertices_at_one_position, 1, len(vertices_at_one_position))
        cnf += cnf_position_one_vertex
        #print(cnf_position_one_vertex)


# format: A -> ((B and C) or (D and E) or .... )
def special_implication_to_cnf(variables): # input is list of variables [A, B, C, D] where it means statement above

    new_cnf = []
    len_of_parts = len(variables) // 2

    one_zero_vectors = list(product([0, 1], repeat=len_of_parts))

    for vector in one_zero_vectors:

        part_of_cnf = [-variables[0]]

        for i in range(len(vector)):
            index_of_var = 2*i + 1 + vector[i]
            part_of_cnf.append(variables[index_of_var])

        new_cnf.append(part_of_cnf)

    return new_cnf

def get_position_statement(position_statements, vertex, position):
    return position_statements[vertex-1][position-1]

def path_from_start_to_goal(position_statements, cnf):

    for edge in edge_in_graph:
        special_implication = [edge]
        edge_vertices = edges[edge]
        #print(edge, edge_vertices)
        for i in range(NUMBER_OF_VERTICES - 1):
            position_statemet1 = get_position_statement(position_statements, edge_vertices[0], i+1)
            position_statemet2 = get_position_statement(position_statements, edge_vertices[1], i+2)
            #print(position_statemet1, position_statemet2)
            special_implication += [position_statemet1, position_statemet2]
        #print(special_implication)

        new_cnf = special_implication_to_cnf(special_implication)
        cnf += new_cnf

def create_formula_file(output_name, cnf, atomic_statements_size):
    with open(output_name, "w") as file:
        file.write("p cnf " + str(atomic_statements_size) + " " + str(len(cnf)) + '\n')
        for clause in cnf:
            file.write(' '.join(str(lit) for lit in clause) + " " + "0" + '\n')

def call_solver(output_name, solver_name, verbosity):
    return subprocess.run(['./' + solver_name, '-model', '-verb=' + str(verbosity) , output_name], stdout=subprocess.PIPE)

def print_result(result):
    for line in result.stdout.decode('utf-8').split('\n'):
        print(line) 

    if (result.returncode == 20):
        return

    model = []
    for line in result.stdout.decode('utf-8').split('\n'):
        if line.startswith("v"):
            vars = line.split(" ")
            vars.remove("v")
            model += [int(vars[i]) for i in range(NUMBER_OF_EDGES)]

    print()
    print("##################################################################")
    print("######[ Human readable result of Hamiltonian Path Problem  ]######")
    print("##################################################################")
    print()

    print("These are neighbors of each vertex")
    print("VERTEX | ITS NEIGHBORS")
    for vertex in neighbors:
        print(vertex, end=" | ")
        print(neighbors[vertex])
    print()

    print("These are edges that are part of Hamiltonian Path from vertex", START_VERTEX, "to vertex", GOAL_VERTEX)
    edges_dict = {}
    for edge in model:
        if (edge > 0):
            edges_dict.update({edges[edge][0]: edges[edge][1]})

    vertex = START_VERTEX
    while vertex != GOAL_VERTEX:
        print(vertex, "->", edges_dict[vertex])
        vertex = edges_dict[vertex]
        





if __name__ == "__main__":

    parser = ArgumentParser()

    parser.add_argument(
        "-i",
        "--input",
        default="./instances/input-triangle.in",
        type=str,
        help=(
            "The instance file."
        ),
    )
    parser.add_argument(
        "-o",
        "--output",
        default="formula.cnf",
        type=str,
        help=(
            "Output file for the DIMACS format (i.e. the CNF formula)."
        ),
    )
    parser.add_argument(
        "-s",
        "--solver",
        default="glucose-simp",
        type=str,
        help=(
            "The SAT solver to be used."
        ),
    )
    parser.add_argument(
        "-v",
        "--verb",
        default=1,
        type=int,
        choices=range(0,2),
        help=(
            "Verbosity of the SAT solver used."
        ),
    )

    args = parser.parse_args()

    instance = load_instance(args.input)
    cnf, atomic_statements_size = encode()

    create_formula_file(args.output, cnf, len(ATOMIC_STATEMENTS))
    
    result = call_solver(args.output, args.solver, args.verb)

    print_result(result)
