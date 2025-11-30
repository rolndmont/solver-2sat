# --- app.py ---
from flask import Flask, request, jsonify
from flask_cors import CORS
from solver_2sat import Solver2SAT # Importamos nuestra clase
import re # Para parsear la entrada

app = Flask(__name__)
app= Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app) # Permite peticiones desde el frontend

def parse_formula(formula_str, num_vars):
    """
    Parsea un string como ' (1, -2), (-1, 3)'
    y lo convierte en una lista de cláusulas [(1, -2), (-1, 3)]
    """
    clauses = []
    # Regex para encontrar pares de números (positivos o negativos)
    pattern = re.compile(r'\(\s*(-?\d+)\s*,\s*(-?\d+)\s*\)')
    
    max_var_found = 0
    
    for match in pattern.finditer(formula_str):
        lit1 = int(match.group(1))
        lit2 = int(match.group(2))
        
        # Validar variables
        if abs(lit1) > num_vars or abs(lit2) > num_vars:
            raise ValueError(f"La cláusula ({lit1}, {lit2}) contiene una variable "
                             f"mayor que el número de variables ({num_vars})")
        
        clauses.append((lit1, lit2))
        max_var_found = max(max_var_found, abs(lit1), abs(lit2))

    # Advertencia si el número de variables no coincide
    if max_var_found != num_vars:
        print(f"Advertencia: Se declararon {num_vars} variables "
              f"pero la más alta encontrada fue {max_var_found}")

    return clauses


@app.route('/')
def index():
    """Sirve la interfaz gráfica (frontend)"""
    return app.send_static_file('index.html')

@app.route('/solve', methods=['POST'])
def handle_solve():
    try:
        data = request.json
        formula_str = data.get('formula')
        num_vars = int(data.get('num_variables'))

        if not formula_str or not num_vars:
            return jsonify({"error": "Faltan 'formula' o 'num_variables'"}), 400

        # 1. Parsear la fórmula
        clauses = parse_formula(formula_str, num_vars)

        # 2. Inicializar el Solver
        solver = Solver2SAT(num_vars)

        # 3. Añadir cláusulas
        for lit1, lit2 in clauses:
            solver.add_clause(lit1, lit2)
            
        # 4. Resolver
        solver.solve()
        
        # 5. Obtener resultados
        results = solver.get_results()

        return jsonify(results), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Error interno del servidor: {str(e)}"}), 500

if __name__ == '__main__':
    print("Servidor 2-SAT iniciado en http://127.0.0.1:5000")
    app.run(debug=True, port=5000)