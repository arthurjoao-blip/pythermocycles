from Interface.GraphPlot import GraphPlot

# Listas fictícias rápidas (pressão em Pa, volume em m³/kg) só para testar a plotagem
pmap = [2.6e5, 10e5, 10e5, 2.6e5, 2.6e5]
vmap = [0.077, 0.020, 0.0008, 0.018, 0.077]

grafico = GraphPlot('R134a', pmap, vmap)
grafico.plot()