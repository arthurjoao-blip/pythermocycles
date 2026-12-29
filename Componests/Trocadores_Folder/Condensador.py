"""Condensador simplificado e modelo isotermico de uma zona.

Calor rejeitado e positivo (`heatRejected`), enquanto `calor_no_fluido`
retorna sinal negativo para a condensacao. Condensador isotermico com agua
admite apenas entrada saturada/bifasica; desuperaquecimento e sub-resfriamento
exigem zonas adicionais e nao sao contemplados aqui.
"""

from scipy.optimize import brentq
from CoolProp.CoolProp import PropsSI
from Componests.Trocador import Trocador


class Condensador(Trocador):
    def __init__(self, massflow, fluidinlet, xOutlet=0, fluidtype=None):
        super().__init__(massflow, fluidinlet, fluidtype=fluidtype)
        self.criar_saida_saturada(xOutlet)
        self.heatRejected = -self.calor_no_fluido()
        if self.heatRejected < 0:
            raise ValueError("Os estados implicam absorcao, nao rejeicao de calor")

    def processo_inverso(self, calor_rejeitado):
        """Cria saida_inversa para potencia rejeitada positiva [W]."""
        q = self._nao_negativo(calor_rejeitado, "calor_rejeitado")
        p = self.fluidinlet.state["P"]
        h = self.fluidinlet.state["H"] - q / self.massflow
        estado = self.criar_estado_por_ph(p, h)
        self.saida_inversa = estado
        return estado

    def _limite_bifasico(self):
        dados = self.fluidinlet.state
        if "X" not in dados:
            raise ValueError("Modelo isotermico exige entrada saturada/bifasica")
        h_f = PropsSI(
            "H", "P", dados["P"], "Q", 0, self.fluidinlet.fluidType
        )
        return max(0.0, self.massflow * (dados["H"] - h_f))

    def validar_regime_bifasico(self, calor_rejeitado):
        q = self._nao_negativo(calor_rejeitado, "calor_rejeitado")
        limite = self._limite_bifasico()
        if q > limite + 1e-8 * max(1.0, limite):
            raise ValueError("Modelo isotermico nao contempla sub-resfriamento")

    def estimar_calor_lmtd(self, u, a, tag_in, tag_out):
        """Calor rejeitado [W] para refrigerante saturado e agua mais fria."""
        self._limite_bifasico()
        self._validar_fonte(u, a, tag_in, tag_out)
        t_ref = self.fluidinlet.state["T"]
        dt1 = t_ref - tag_in
        dt2 = t_ref - tag_out
        return self._positivo(u, "U") * self._positivo(a, "area") * self.calcular_lmtd(dt1, dt2)

    def processo_inverso_lmtd(self, u, a, tag_in, tag_out):
        calor = self.estimar_calor_lmtd(u, a, tag_in, tag_out)
        self.validar_regime_bifasico(calor)
        return self.processo_inverso(calor)

    def resolver_trocador(self, u, a, tag_in, ma, cp=4180):
        """Resolve [T_saida_agua (K), calor_rejeitado (W)] em regime bifasico."""
        self._limite_bifasico()
        self._positivo(u, "U")
        self._positivo(a, "area")
        ma = self._positivo(ma, "vazao de agua")
        cp = self._positivo(cp, "cp")
        tag_in = self._positivo(tag_in, "temperatura da agua")
        t_ref = self.fluidinlet.state["T"]
        if tag_in >= t_ref:
            raise ValueError("Agua precisa entrar mais fria que o refrigerante")

        def residuo(tag_out):
            if tag_out >= t_ref:
                q_lmtd = 0.0
            else:
                q_lmtd = self.estimar_calor_lmtd(u, a, tag_in, tag_out)
            q_agua = ma * cp * (tag_out - tag_in)
            return q_lmtd - q_agua

        tag_out = brentq(residuo, tag_in, t_ref)
        calor = ma * cp * (tag_out - tag_in)
        self.validar_regime_bifasico(calor)
        return tag_out, calor

    def information(self):
        print(f"Calor rejeitado ate fluidOutlet [W]: {self.heatRejected:.4f}")
        print("Estado de entrada:", self.fluidinlet.state)
        print("Saida saturada/especificada:", self.fluidOutlet.state)
        if self.saida_inversa is not None:
            print("Saida calculada por calor:", self.saida_inversa.state)
