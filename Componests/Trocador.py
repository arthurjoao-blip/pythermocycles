"""Base dos trocadores de calor simplificados do pythermocycles.

Hipoteses: regime permanente, sem trabalho, variacoes de energia cinetica e
potencial despreziveis, e pressao constante entre entrada e saida.
O estado de saida e imposto por seu titulo de vapor; nao ha calculo de UA,
geometria ou transferencia com um segundo fluido.
"""

import math

from CoolProp.CoolProp import PropsSI
from Function.FluidState import fluidState


class Trocador:
    def __init__(self, massflow, fluidinlet):
        if isinstance(massflow, bool):
            raise TypeError("A vazao massica deve ser numerica")
        try:
            massflow = float(massflow)
        except (TypeError, ValueError) as exc:
            raise TypeError("A vazao massica deve ser numerica") from exc
        if not math.isfinite(massflow) or massflow <= 0:
            raise ValueError("A vazao massica deve ser positiva e finita")

        self.massflow = massflow
        self.fluidinlet = fluidinlet
        self.fluidOutlet = None

    def criar_saida_saturada(self, titulo):
        if isinstance(titulo, bool):
            raise TypeError("O titulo de saida deve ser numerico")
        try:
            titulo = float(titulo)
        except (TypeError, ValueError) as exc:
            raise TypeError("O titulo de saida deve ser numerico") from exc
        if not math.isfinite(titulo) or not 0 <= titulo <= 1:
            raise ValueError("O titulo de saida deve estar entre 0 e 1")

        pressao = self.fluidinlet.state["P"]
        fluido = self.fluidinlet.fluidType
        temperatura = PropsSI("T", "P", pressao, "Q", titulo, fluido)

        self.fluidOutlet = fluidState(pressao, temperatura, fluido, titulo)
        return self.fluidOutlet

    def calor_no_fluido(self):
        if self.fluidOutlet is None:
            raise RuntimeError("Calcule o estado de saida antes do balanco de energia")
        h_entrada = self.fluidinlet.state["H"]  # J/kg
        h_saida = self.fluidOutlet.state["H"]  # J/kg
        return self.massflow * (h_saida - h_entrada)
