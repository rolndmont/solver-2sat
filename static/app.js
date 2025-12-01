// --- app.js ---
document.getElementById('solve-button').addEventListener('click', solve2SAT);

const API_URL = 'http://127.0.0.1:5000/solve'; // URL de nuestro backend Flask

async function solve2SAT() {
    const formulaStr = document.getElementById('formula-input').value;

    const statusEl = document.getElementById('status');
    const modelEl = document.getElementById('model-output');
    const inconsistentEl = document.getElementById('inconsistent-output');

    // Limpiar resultados anteriores
    statusEl.innerHTML = "Analizando...";
    statusEl.className = "";
    modelEl.innerHTML = "";
    inconsistentEl.innerHTML = "";

    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                formula: formulaStr
            }),
        });

        const results = await response.json();

        if (!response.ok) {
            // Error del servidor (ej: error de parseo)
            throw new Error(results.error || 'Error desconocido');
        }
        
        // --- Actualizar UI con Resultados ---
        console.log("Resultados recibidos:", results);
        if (results.is_satisfiable) {
            statusEl.innerHTML = "La fórmula ES SATISFACTIBLE";
            statusEl.className = "satisfiable";
            modelEl.innerHTML = "<h4>Modelo (una asignación válida):</h4>";
            modelEl.innerHTML += `<pre>${JSON.stringify(results.model, null, 2)}</pre>`;
        } else {
            statusEl.innerHTML = "La fórmula NO ES SATISFACTIBLE";
            statusEl.className = "unsatisfiable";
            
            // Mostrar los conjuntos inconsistentes
            inconsistentEl.innerHTML = "<h4>Conjuntos Inconsistentes (SCCs con x y -x):</h4>";
            let setsHtml = results.inconsistent_sets
                .map(set => `<li>{ ${set.join(', ')} }</li>`)
                .join('');
            inconsistentEl.innerHTML += `<ul>${setsHtml}</ul>`;
        }

        // --- Visualizar el Grafo ---
        drawGraph(results.graph);

    } catch (error) {
        statusEl.innerHTML = `Error: ${error.message}`;
        statusEl.className = "unsatisfiable";
    }
}

function drawGraph(graphData) {
    const container = document.getElementById('graph-visualization');
    
    // vis.js espera 'nodes' y 'edges' como DataSets
    const nodes = new vis.DataSet(graphData.nodes);
    const edges = new vis.DataSet(graphData.edges);

    const data = { nodes, edges };
    
    const options = {
        layout: {
            hierarchical: false
        },
        physics: {
            enabled: true,
            solver: 'barnesHut',
            barnesHut: {
                gravitationalConstant: -4000,
                centralGravity: 0.5,
                springLength: 120,
                springConstant: 0.04,
                damping: 0.09,
                avoidOverlap: 0.1
            },
            stabilization: { iterations: 150}
        },
        edges: {
            arrows: {
                to: { enabled: true, scaleFactor: 0.5 }
            },
            color: {
                color: '#848484ff',
                highlight: '#848484', //highlight: '#b81d1dff',
                hover: '#848484'
            },
            smooth: {type: 'dynamic'}
        },
        nodes: {
            shape: 'circle',
            font: { size: 14 }
        },
        // 'groups' nos permite colorear basado en el ID de la SCC
        groups: {
            // vis.js aplicará automáticamente colores distintos para cada 'group' (nuestro scc_id)
        },
        interaction: {
            dragNodes: true,
            dragView: true,
            zoomView: true
        }
    };

    new vis.Network(container, data, options);
}

// Cargar un ejemplo al inicio
document.addEventListener('DOMContentLoaded', () => {
    console.log("App 2-SAT cargada.");
});