# --- app.py (Versión Simplificada) ---
from flask import Flask, request, jsonify
from flask_cors import CORS
from solver_2sat import Solver2SAT
import re

app = Flask(__name__)
app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

def parse_formula(formula_str):
    """
    Parsea una fórmula en formato:
    "(x1,x2),(¬x1,¬x3),(x2,¬x3),(¬x2)"
    
    Retorna una lista de tuplas, donde cada tupla puede tener:
    - 2 elementos: cláusula binaria (x1, x2)
    - 1 elemento: cláusula unitaria (x1,)
    """
    clauses = []
    
    # Normalizar: reemplazar símbolos de negación alternativos
    formula_str = formula_str.replace('~', '¬').replace('-', '¬').replace('!', '¬')
    
    # Regex para encontrar cláusulas: puede tener 1 o 2 literales
    # Busca patrones como (x1,x2) o (¬x1) o (x1)
    pattern = re.compile(r'\(\s*([¬]?x\d+)\s*(?:,\s*([¬]?x\d+)\s*)?\)')
    
    for match in pattern.finditer(formula_str):
        lit1 = match.group(1)
        lit2 = match.group(2)
        
        if lit2:
            # Cláusula binaria
            clauses.append((lit1, lit2))
        else:
            # Cláusula unitaria
            clauses.append((lit1,))
    
    if not clauses:
        raise ValueError("No se encontraron cláusulas válidas en la fórmula")
    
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

        if not formula_str:
            return jsonify({"error": "Falta el parámetro 'formula'"}), 400

        # 1. Parsear la fórmula
        clauses = parse_formula(formula_str)
        
        print(f"\nFórmula recibida: {formula_str}")
        print(f"Cláusulas parseadas: {clauses}")

        # 2. Crear el solver
        solver = Solver2SAT()

        # 3. Añadir cláusulas
        for clause in clauses:
            if len(clause) == 2:
                # Cláusula binaria: (lit1, lit2)
                solver.add_clause(clause[0], clause[1])
            elif len(clause) == 1:
                # Cláusula unitaria: (lit1)
                solver.add_clause(clause[0])
            
        # 4. Resolver
        solver.solve()
        
        # 5. Obtener resultados
        results = solver.get_results()
        print("Resultados obtenidos:", results)
        print(f"Satisfactible: {results['is_satisfiable']}")
        if results['is_satisfiable']:
            print(f"Modelo: {results['model']}")
        else:
            print(f"Conjuntos inconsistentes: {results['inconsistent_sets']}")

        return jsonify(results), 200

    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"Error interno: {str(e)}"}), 500


if __name__ == '__main__':
    print("=" * 60)
    print(" Servidor 2-SAT iniciado en http://127.0.0.1:5000")
    print("=" * 60)
    print("\n Formato de entrada:")
    print('   formula = "(x1,x2),(¬x1,¬x3),(x2,¬x3),(¬x2)"')
    print("\n Ejemplos:")
    print('   - Cláusula binaria: (x1,x2) significa x1 ∨ x2')
    print('   - Cláusula unitaria: (¬x2) significa x2 debe ser False')
    print('   - También acepta: ~, -, ! como símbolos de negación')
    print("=" * 60 + "\n")
    
    app.run(debug=True, port=5000)