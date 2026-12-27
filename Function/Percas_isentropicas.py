
from Function.FluidState import FluidState as fluid
from Function.Leis import segunda_Lei 
def entropia_gerada_componentes_isentropicos(FluidInlet: fluid,FluidOutlet : fluid ,massflow):
    """
    Implementação do cálculo da entropia gerada, que é a quantidade de entropia produzida durante um processo termodinâmico.
    e valida se está de acordo com a segunda lei da termodinâmica.
    """
    deltaS = FluidOutlet.state["S"] - FluidInlet.state["S"]
    Text=273.15 # Temperatura ambiente em Kelvin (aproximadamente 27°C)
    if segunda_Lei(Text, deltaS, 0):
        s_gerada = massflow * deltaS
        return s_gerada
     # Assumindo que não há troca de calor com o ambiente externo
    pass
def entalpia_real_componentes_geradores_de_potencia(nt,entalphyInlet,entalphyisentropic):
    """
    Implementação do cálculo da entalpia real, que é a quantidade de energia disponível para realizar trabalho.
    """
    return (entalphyInlet -nt*(entalphyInlet -entalphyisentropic))