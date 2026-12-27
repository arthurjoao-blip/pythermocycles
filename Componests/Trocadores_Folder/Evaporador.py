"""Evaporador simplificado com saida bifasica/saturada especificada."""

from Componests.Trocador import Trocador


class Evaporador(Trocador):
    def __init__(self, massflow, fluidinlet, xOutlet=1):
        super().__init__(massflow, fluidinlet)

        # Padrao: vapor saturado (x = 1)
        self.criar_saida_saturada(xOutlet)
        self.heatAbsorbed = self.calor_no_fluido()

        if self.heatAbsorbed < 0:
            raise ValueError("Os estados informados implicam rejeicao, nao absorcao de calor")

    def information(self):
        print(f"Calor absorvido [W]: {self.heatAbsorbed:.4f}")
        print("Inlet fluid state:", self.fluidinlet.state)
        print("Outlet fluid state:", self.fluidOutlet.state)
