"""Condensador simplificado com saida bifasica/saturada especificada."""

from Componests.Trocador import Trocador


class Condensador(Trocador):
    def __init__(self, massflow, fluidinlet, xOutlet=0):
        super().__init__(massflow, fluidinlet)

        # Padrao: liquido saturado (x = 0)
        self.criar_saida_saturada(xOutlet)
        self.heatRejected = -self.calor_no_fluido()

        if self.heatRejected < 0:
            raise ValueError("Os estados informados implicam absorcao, nao rejeicao de calor")

    def information(self):
        print(f"Calor rejeitado [W]: {self.heatRejected:.4f}")
        print("Inlet fluid state:", self.fluidinlet.state)
        print("Outlet fluid state:", self.fluidOutlet.state)
