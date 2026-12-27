def primeira_Lei(Energia_entrada, Energia_saida, Energia_gerada,Energia_acumulada):
    """
    Implementação da primeira lei da termodinamica, na qual garante 
    que a energia não seja destruida e nem criada, apenas transformada de uma forma para outra.
    """
    veracidadeDaPrimeiraLei = Energia_entrada - Energia_saida+Energia_gerada ==  Energia_acumulada
    return veracidadeDaPrimeiraLei  # Implementação da função aqui
def segunda_Lei(temperatura_externa, deltaS,Qtrocado):
    """
    Implementação da segunda lei da termodinamica, na qual garante 
    que a entropia do universo sempre aumenta.
    """

    s_gerada = deltaS - Qtrocado/temperatura_externa
    veracidadeDaSegundaLei = s_gerada >= 0
    return veracidadeDaSegundaLei  # Implementação da função aqui

def exergia_de_escoamento(delta_entalpia, temperatura_estado_morto, delta_entropia):
    """
    Implementação do cálculo da exergia, que é a energia disponível para realizar trabalho.
    """
    exergia= (delta_entalpia - temperatura_estado_morto * delta_entropia)
    return exergia  # Implementação da função aqui