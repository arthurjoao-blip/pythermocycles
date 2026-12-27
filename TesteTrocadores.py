#Testes basicos dos trocadores


import math

from CoolProp.CoolProp import PropsSI
from Function.FluidState import FluidState
from Componests.Trocadores_Folder.Condensador import Condensador
from Componests.Trocadores_Folder.Evaporador import Evaporador


def verificar_proximidade(valor, esperado):
    assert math.isclose(valor, esperado, rel_tol=1e-7, abs_tol=1e-6), (
        f"Resultado {valor} diferente do esperado {esperado}"
    )


def executar_testes():
    fluido = "R134a"
    m = 0.05  # kg/s

    # Condensador: vapor saturado a 8 bar -> liquido saturado a 8 bar.
    p_cond = 800_000  # Pa
    t_cond = PropsSI("T", "P", p_cond, "Q", 1, fluido)
    entrada_cond = FluidState(p_cond, t_cond, fluido, 1)
    cond = Condensador(m, entrada_cond)

    verificar_proximidade(cond.fluidOutlet.state["P"], p_cond)
    verificar_proximidade(cond.fluidOutlet.state["X"], 0)
    verificar_proximidade(cond.fluidOutlet.state["T"], t_cond)
    assert cond.heatRejected > 0

    # Referencia termodinamica calculada independentemente das classes.
    h_vapor = PropsSI("H", "P", p_cond, "Q", 1, fluido)
    h_liquido = PropsSI("H", "P", p_cond, "Q", 0, fluido)
    verificar_proximidade(cond.heatRejected, m * (h_vapor - h_liquido))

    # Evaporador: mistura bifasica x=0.25 a 3 bar -> vapor saturado.
    p_evap = 300_000  # Pa
    x_entrada = 0.25
    t_evap = PropsSI("T", "P", p_evap, "Q", x_entrada, fluido)
    entrada_evap = FluidState(p_evap, t_evap, fluido, x_entrada)
    evap = Evaporador(m, entrada_evap)

    verificar_proximidade(evap.fluidOutlet.state["P"], p_evap)
    verificar_proximidade(evap.fluidOutlet.state["X"], 1)
    verificar_proximidade(evap.fluidOutlet.state["T"], t_evap)
    assert evap.heatAbsorbed > 0

    h_entrada = PropsSI("H", "P", p_evap, "Q", x_entrada, fluido)
    h_saida = PropsSI("H", "P", p_evap, "Q", 1, fluido)
    verificar_proximidade(evap.heatAbsorbed, m * (h_saida - h_entrada))

    # Para os mesmos estados, dobrar a vazao dobra a potencia termica.
    cond_dobro = Condensador(2 * m, entrada_cond)
    verificar_proximidade(cond_dobro.heatRejected, 2 * cond.heatRejected)

    # O programa deve rejeitar parametros invalidos.
    for massa_invalida in (-0.05, 0, float("nan")):
        try:
            Condensador(massa_invalida, entrada_cond)
        except ValueError:
            pass
        else:
            raise AssertionError("Vazao invalida foi aceita")

    try:
        Evaporador(m, entrada_evap, xOutlet=1.5)
    except ValueError:
        pass
    else:
        raise AssertionError("Titulo fora da faixa foi aceito")

    print(f"Condensador: {cond.heatRejected / 1000:.3f} kW rejeitados")
    print(f"Evaporador: {evap.heatAbsorbed / 1000:.3f} kW absorvidos")
    print("Todos os testes basicos passaram.")


if __name__ == "__main__":
    executar_testes()
