class Solver2SAT:
    def __init__(self):
        # Grafo de implicaciones: literal -> [literales que implica]
        self.graph = {}
        self.graph_transposed = {}
        
        # Conjunto de todas las literales que aparecen
        self.all_literals = set()
        
        # Variables para encontrar SCCs (Kosaraju)
        self.visited = set()
        self.stack = []
        
        # Resultados de SCCs
        self.scc = {}  # literal -> id_scc
        self.scc_count = 0
        self.scc_sets = {}  # id_scc -> [literales]
        
        # Resultados finales
        self.is_satisfiable = True
        self.inconsistent_sets = []
        self.model = {}

    def _negate(self, literal):
        """Niega una literal: x1 -> ¬x1, ¬x1 -> x1"""
        if literal.startswith('¬'):
            return literal[1:]  # Quita el ¬
        else:
            return '¬' + literal  # Añade el ¬
    
    def _get_variable(self, literal):
        """Obtiene la variable sin el signo: x1 o ¬x1 -> x1"""
        return literal.lstrip('¬')
    
    def _add_edge(self, from_lit, to_lit):
        """Añade una arista al grafo de implicaciones"""
        # Añadir al grafo normal
        if from_lit not in self.graph:
            self.graph[from_lit] = []
        self.graph[from_lit].append(to_lit)
        
        # Añadir al grafo transpuesto
        if to_lit not in self.graph_transposed:
            self.graph_transposed[to_lit] = []
        self.graph_transposed[to_lit].append(from_lit)
        
        # Registrar literales
        self.all_literals.add(from_lit)
        self.all_literals.add(to_lit)

    def add_clause(self, lit1, lit2=None):
        """
        Añade una cláusula al solver.
        Si lit2 es None: (lit1) se trata como cláusula unitaria
            (¬x) ≡ (¬x ∨ F) ≡ (x → F) ≡ (V → ¬x)
            Esto significa: ¬lit1 → lit1 (lo que hace lit1 verdadero siempre)
            
        Si lit2 existe: (lit1 ∨ lit2)
            Equivale a: ¬lit1 → lit2  y  ¬lit2 → lit1
        """
        if lit2 is None:
            # Cláusula unitaria: (lit1)
            # Para forzar lit1 = True, añadimos: ¬lit1 → lit1
            not_lit1 = self._negate(lit1)
            self._add_edge(not_lit1, lit1)
        else:
            # Cláusula normal: (lit1 ∨ lit2)
            # ¬lit1 → lit2
            not_lit1 = self._negate(lit1)
            self._add_edge(not_lit1, lit2)
            
            # ¬lit2 → lit1
            not_lit2 = self._negate(lit2)
            self._add_edge(not_lit2, lit1)

    def _dfs1_fill_order(self, u):
        """Primer DFS: llena el stack con orden de finalización"""
        self.visited.add(u)
        if u in self.graph:
            for v in self.graph[u]:
                if v not in self.visited:
                    self._dfs1_fill_order(v)
        self.stack.append(u)

    def _dfs2_find_scc(self, u):
        """Segundo DFS: encuentra componentes fuertemente conexas"""
        self.visited.add(u)
        self.scc[u] = self.scc_count
        
        if self.scc_count not in self.scc_sets:
            self.scc_sets[self.scc_count] = []
        self.scc_sets[self.scc_count].append(u)
        
        if u in self.graph_transposed:
            for v in self.graph_transposed[u]:
                if v not in self.visited:
                    self._dfs2_find_scc(v)

    def solve(self):
        """Encuentra SCCs y verifica satisfactibilidad"""
        
        # Inicializar nodos que no tienen aristas salientes
        for lit in self.all_literals:
            if lit not in self.graph:
                self.graph[lit] = []
            if lit not in self.graph_transposed:
                self.graph_transposed[lit] = []
        
        # Paso 1: Primer DFS en grafo original
        self.visited = set()
        for literal in self.all_literals:
            if literal not in self.visited:
                self._dfs1_fill_order(literal)
        
        # Paso 2: Segundo DFS en grafo transpuesto
        self.visited = set()
        while self.stack:
            u = self.stack.pop()
            if u not in self.visited:
                self._dfs2_find_scc(u)
                self.scc_count += 1
        

        # Paso 3: Verificar inconsistencias
        variables = set()
        for lit in self.all_literals:
            variables.add(self._get_variable(lit))
        for var in variables:
            pos = var
            neg = '¬' + var
            if pos in self.scc and neg in self.scc:
                if self.scc[pos] == self.scc[neg]:
                    self.is_satisfiable = False
                    scc_id = self.scc[pos]
                    self.inconsistent_sets.append(self.scc_sets[scc_id])
        
        # Paso 4: Construir modelo si es satisfactible
        if self.is_satisfiable:
            for var in sorted(variables):
                pos = var
                neg = '¬' + var
                
                # En Kosaraju, los SCC se numeran en orden topológico INVERSO
                # SCC más bajo = viene DESPUÉS en orden topológico
                # Para satisfacer: asignamos True a la literal que viene ANTES (SCC más alto)
                # Si SCC(x) > SCC(¬x) → x viene antes → asignar x = True
                # Si SCC(x) < SCC(¬x) → ¬x viene antes → asignar x = False
                if pos in self.scc and neg in self.scc:
                    self.model[var] = self.scc[pos] < self.scc[neg]
                elif pos in self.scc:
                    self.model[var] = False  # Solo x está en el grafo, así que ¬x debe ser True
                elif neg in self.scc:
                    self.model[var] = True  # Solo ¬x está en el grafo, así que x debe ser True
        
        return self.is_satisfiable

    def get_results(self):
        """Devuelve resultados para el frontend"""
        edges = []
        for from_lit, neighbors in self.graph.items():
            for to_lit in neighbors:
                edges.append({
                    "from": from_lit,
                    "to": to_lit
                })
        
        nodes = []
        for lit in self.all_literals:
            nodes.append({
                "id": lit,
                "label": lit,
                "group": self.scc.get(lit, -1)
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
    
    def debug_graph(self):
        """Muestra el grafo para depuración"""
        print("=== DEBUG GRAPH ===")
        print("Nodos:", self.all_literals)
        print("Aristas:")
        for from_lit, to_list in self.graph.items():
            for to_lit in to_list:
                print(f"  {from_lit} -> {to_lit}")
        print("SCCs:")
        for scc_id, literals in self.scc_sets.items():
            print(f"SCC {scc_id}: {literals}")
        print("=== END DEBUG ===")