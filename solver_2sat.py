# --- solver_2sat.py ---
# Esta clase implementa el algoritmo 2-SAT usando el
# algoritmo de Tarjan para encontrar Componentes Fuertemente Conexas (SCC).

class Solver2SAT:
    def __init__(self, num_variables):
        self.n = num_variables
        self.num_nodes = 2 * self.n
        # Creamos el grafo de implicaciones y su transpuesto
        self.graph = [[] for _ in range(self.num_nodes)]
        self.graph_transposed = [[] for _ in range(self.num_nodes)]

        # Variables para el algoritmo de Tarjan/Kosaraju
        self.visited = [False] * self.num_nodes
        self.stack = [] # Para el primer DFS (Kosaraju)
        
        # Variables para el segundo DFS (Kosaraju)
        self.scc = [-1] * self.num_nodes
        self.scc_count = 0
        self.scc_sets = {} # Almacenará los nodos de cada SCC

        # Resultados
        self.is_satisfiable = True
        self.inconsistent_sets = []
        self.model = {} # Almacenará la asignación (ej: x1=True)

    def _literal_to_node(self, literal):
        """Mapea un literal (ej: 1, -1, 2, -2) a un nodo (0 a 2n-1)"""
        if literal > 0:
            # x_i -> 2*(i-1)
            return 2 * (literal - 1)
        else:
            # -x_i -> 2*(i-1) + 1
            return 2 * (abs(literal) - 1) + 1

    def _negate_node(self, node_index):
        """Obtiene el nodo opuesto (ej: x_i -> -x_i o viceversa)"""
        # (2*i) ^ 1 = 2*i + 1
        # (2*i + 1) ^ 1 = 2*i
        return node_index ^ 1

    def _node_to_literal_str(self, node_index):
        """Convierte un índice de nodo a un string legible (ej: 'x1', '-x2')"""
        if node_index % 2 == 0:
            return f"x{node_index // 2 + 1}"
        else:
            return f"-x{node_index // 2 + 1}"

    def add_clause(self, lit1, lit2):
        """
        Añade una cláusula (a V b), que es equivalente a
        (-a -> b) y (-b -> a)
        """
        node_a = self._literal_to_node(lit1)
        node_b = self._literal_to_node(lit2)

        node_not_a = self._negate_node(node_a)
        node_not_b = self._negate_node(node_b)

        # Implicación -a -> b
        self.graph[node_not_a].append(node_b)
        self.graph_transposed[node_b].append(node_not_a) # Para Kosaraju

        # Implicación -b -> a
        self.graph[node_not_b].append(node_a)
        self.graph_transposed[node_a].append(node_not_b) # Para Kosaraju

    # --- Algoritmo de Kosaraju (2-Pass DFS) ---
    
    # 1. Primer DFS (en el grafo original) para obtener el orden
    def _dfs1_fill_order(self, u):
        self.visited[u] = True
        for v in self.graph[u]:
            if not self.visited[v]:
                self._dfs1_fill_order(v)
        self.stack.append(u) # Apila nodos en orden de finalización

    # 2. Segundo DFS (en el grafo transpuesto) para encontrar SCCs
    def _dfs2_find_scc(self, u):
        self.visited[u] = True
        self.scc[u] = self.scc_count
        # Añadir al diccionario de conjuntos
        if self.scc_count not in self.scc_sets:
            self.scc_sets[self.scc_count] = []
        self.scc_sets[self.scc_count].append(self._node_to_literal_str(u))

        for v in self.graph_transposed[u]:
            if not self.visited[v]:
                self._dfs2_find_scc(v)

    def solve(self):
        """
        Ejecuta el algoritmo para encontrar SCCs y verificar satisfactibilidad.
        """
        
        # Paso 1: Primer DFS en G para obtener el orden de finalización
        for i in range(self.num_nodes):
            if not self.visited[i]: # Si no ha sido visitado, hacer DFS.
                self._dfs1_fill_order(i) 

        # Paso 2: Reiniciar visitados para el segundo DFS
        self.visited = [False] * self.num_nodes
        
        # Paso 3: Segundo DFS en G_T en el orden de la pila
        while self.stack:
            u = self.stack.pop()
            if not self.visited[u]:
                self._dfs2_find_scc(u)
                self.scc_count += 1
        
        # Paso 4: Revisar inconsistencias
        for i in range(self.n): 
            node_x_i = self._literal_to_node(i + 1)
            node_not_x_i = self._literal_to_node(-(i + 1))
            
            if self.scc[node_x_i] == self.scc[node_not_x_i]:
                self.is_satisfiable = False
                # Encontramos un conjunto inconsistente
                scc_id = self.scc[node_x_i]
                self.inconsistent_sets.append(self.scc_sets[scc_id])
        
        # Si es satisfactible, construimos el modelo
        if self.is_satisfiable:
            assignment = [-1] * self.n
            # El orden de las SCC (scc_count) es un orden topológico inverso
            # Asignamos valores en el orden inverso al orden topológico
            for scc_id in range(self.scc_count):
                for literal_str in self.scc_sets[scc_id]:
                    var_index = int(literal_str.replace('x', '').replace('-', '')) - 1
                    if assignment[var_index] == -1:
                        # Si el literal es negativo (-x_i), asignamos x_i = False
                        # Si el literal es positivo (x_i), asignamos x_i = True
                        is_negated = literal_str.startswith('-')
                        assignment[var_index] = 0 if is_negated else 1 # 0=False, 1=True

            for i in range(self.n):
                self.model[f"x{i+1}"] = (assignment[i] == 1)

        return self.is_satisfiable

    def get_results(self):
        """Devuelve un diccionario con toda la información del análisis."""
        
        # Prepara las aristas para el frontend (vis.js)
        edges = []
        for u, neighbors in enumerate(self.graph):
            for v in neighbors:
                edges.append({
                    "from": self._node_to_literal_str(u),
                    "to": self._node_to_literal_str(v)
                })
        
        # Prepara los nodos para el frontend
        nodes = []
        for i in range(self.num_nodes):
            nodes.append({
                "id": self._node_to_literal_str(i),
                "label": self._node_to_literal_str(i),
                "group": self.scc[i] # El 'group' le dirá a vis.js cómo colorear
            })
        
        return {
            "is_satisfiable": self.is_satisfiable,
            "model": self.model,
            "inconsistent_sets": self.inconsistent_sets,
            "graph": {
                "nodes": nodes,
                "edges": edges
            },
            "scc_sets": self.scc_sets
        }