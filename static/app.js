const { createApp } = Vue;

createApp({
    data() {
        return {
            numVariables: 3,
            formulaInput: '(1, -2), (-1, 3)',
            loading: false,
            error: null,
            results: {
                is_satisfiable: false,
                model: {},
                inconsistent_sets: [],
                graph: { nodes: [], edges: [] },
                scc_sets: {}
            },
            activeTab: 'graph',
            tabs: ['graph', 'results', 'closure'],
            tabNames: {
                'graph': 'Grafo',
                'results': 'Resultados',
                'closure': 'Cerradura'
            },
            network: null // Instancia de vis-network
        };
    },

    computed: {
        satisfiabilityClass() {
            return this.results.is_satisfiable ? 'success' : 'error';
        },
        satisfiabilityIcon() {
            return this.results.is_satisfiable 
                ? 'fas fa-check-circle' 
                : 'fas fa-times-circle';
        },
        inconsistentVars() {
            if (!this.results.inconsistent_sets.length) return [];
            return this.results.inconsistent_sets.map(
                set => set.map(lit => lit.replace('x', ''))
            );
        }
    },

    methods: {
        async solve() {
            // Validación básica
            if (!this.formulaInput.trim()) {
                this.error = 'Por favor ingresa una fórmula';
                return;
            }
            if (!this.numVariables || this.numVariables < 1) {
                this.error = 'Número de variables inválido';
                return;
            }

            this.loading = true;
            this.error = null;
            this.activeTab = 'graph';

            try {
                const response = await fetch('/solve', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        formula: this.formulaInput,
                        /* num_variables: this.numVariables */
                    })
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(data.error || 'Error en la resolución');
                }

                this.results = data;
                console.log('Resultados recibidos:', data);
                
                // Actualizar visualización del grafo
                this.$nextTick(() => {
                    this.renderGraph();
                });

            } catch (err) {
                this.error = err.message;
                console.error('Error:', err);
            } finally {
                this.loading = false;
            }
        },

        renderGraph() {
            const container = this.$refs.graphContainer;
            if (!container) return;

            // Preparar datos para vis-network
            const nodes = new vis.DataSet(
                this.results.graph.nodes.map(node => ({
                    ...node,
                    color: this.getNodeColor(node.group),
                    font: { color: '#fff' }
                }))
            );

            const edges = new vis.DataSet(
                this.results.graph.edges.map(edge => ({
                    ...edge,
                    arrows: 'to',
                    color: { color: '#64748b' },
                    font: { align: 'middle' }
                }))
            );

            // Opciones de visualización
            const options = {
                physics: {
                    enabled: true,
                    barnesHut: {
                        gravitationalConstant: -8000,
                        centralGravity: 0.3,
                        springLength: 150,
                        springConstant: 0.04,
                        damping: 0.09
                    }
                },
                layout: {
                    improvedLayout: true
                },
                interaction: {
                    hover: true,
                    tooltipDelay: 200
                },
                nodes: {
                    shape: 'circle',
                    size: 30,
                    borderWidth: 2,
                    borderWidthSelected: 4,
                    font: {
                        size: 14,
                        face: 'Arial'
                    }
                },
                edges: {
                    width: 2,
                    smooth: {
                        type: 'curvedCW',
                        roundness: 0.2
                    }
                }
            };

            // Crear o actualizar el grafo
            if (this.network) {
                this.network.destroy();
            }

            this.network = new vis.Network(container, { nodes, edges }, options);
        },

        getNodeColor(sccId) {
            // Paleta de colores para SCCs
            const colors = [
                '#3b82f6', '#ef4444', '#10b981', '#f59e0b', 
                '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16'
            ];
            return colors[sccId % colors.length];
        },

        containsBothPolarities(literals) {
            // Verifica si una SCC contiene x_i y -x_i
            const positives = literals.filter(lit => !lit.startsWith('-'));
            const negatives = literals.filter(lit => lit.startsWith('-'));
            
            return positives.some(pos => 
                negatives.includes('-' + pos)
            );
        },

        clearAll() {
            this.formulaInput = '';
            this.numVariables = 3;
            this.results = {
                is_satisfiable: false,
                model: {},
                inconsistent_sets: [],
                graph: { nodes: [], edges: [] },
                scc_sets: {}
            };
            this.error = null;
            if (this.network) {
                this.network.destroy();
                this.network = null;
            }
        },

        loadExample(type) {
            const examples = {
                sat: {
                    numVars: 3,
                    formula: '(1, -2), (-1, 3), (2, 3)'
                },
                unsat: {
                    numVars: 2,
                    formula: '(1, 1), (-1, -1)'  // x1 AND -x1
                },
                complex: {
                    numVars: 5,
                    formula: '(1,2),(-1,-3),(2,-3),(-2,4),(-2,-4),(3,5),(4,-5),(-1,5)'
                }
            };
            
            const example = examples[type];
            this.numVariables = example.numVars;
            this.formulaInput = example.formula;
        }
    },

    mounted() {
        // Resolver ejemplo inicial al cargar
        this.solve();
    }
}).mount('#app');