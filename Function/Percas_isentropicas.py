
from Function.FluidState import FluidState as fluid
from Function.Estado_do_fluido import Estado_do_fluido as Estado
from Function.Leis import segunda_Lei 
def entropia_gerada_componentes_isentropicos(FluidInlet: Estado,FluidOutlet : Estado ,massflow):
    """
    Implementação do cálculo da entropia gerada, que é a quantidade de entropia produzida durante um processo termodinâmico.
    e valida se está de acordo com a segunda lei da termodinâmica.
    """
    deltaS = FluidOutlet.estado["S"] - FluidInlet.estado["S"]
    return massflow * deltaS
def entalpia_real_componentes_geradores_de_potencia(nt,entalphyInlet,entalphyisentropic):
    """
    Implementação do cálculo da entalpia real, que é a quantidade de energia disponível para realizar trabalho.
    """
    return (entalphyInlet -nt*(entalphyInlet -entalphyisentropic))