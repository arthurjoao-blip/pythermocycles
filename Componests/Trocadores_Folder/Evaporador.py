"""Evaporador: saida saturada e modelos adicionais com saída independente.

- fluidOutlet: saida imposta com titulo xOutlet (modelo termodinamico simples).
- saida_inversa: saida por calor especificado, nao altera fluidOutlet.
- estimar_calor_lmtd/resolver_trocador: **somente** zona bifasica isotermica.
- dimensionar_areas: area requerida para uma potencia prescrita, com ate duas
  zonas (evaporacao e superaquecimento), em contracorrente ideal.
"""

from scipy.optimize import brentq
from CoolProp.CoolProp import PropsSI
from Componests.Trocador import Trocador


class Evaporador(Trocador):
    def __init__(self, massflow, fluidinlet, xOutlet=1, fluidtype=None):
        super().__init__(massflow, fluidinlet, fluidtype=fluidtype)
        self.criar_saida_saturada(xOutlet)
        self.heatAbsorbed = self.calor_no_fluido()
        if self.heatAbsorbed < 0:
            raise ValueError("Os estados implicam rejeicao, nao absorcao de calor")

    def processo_inverso(self, calor):
        """Cria saida_inversa para calor absorvido conhecido [W]."""
        q = self._nao_negativo(calor, "calor")
        p = self.fluidinlet.state["P"]
        h_in = self.fluidinlet.state["H"]
        estado = self.criar_estado_por_ph(p, h_in + q / self.massflow)
        self.saida_inversa = estado  # so atualiza quando o calculo terminou
        return estado

    def _limite_bifasico(self):
        dados = self.fluidinlet.state
        if "X" not in dados:
            raise ValueError("Este modelo isotermico exige entrada saturada/bifasica")
        h_g = PropsSI(
            "H", "P", dados["P"], "Q", 1, self.fluidinlet.fluidType
        )
        limite = self.massflow * (h_g - dados["H"])
        return max(0.0, limite)

    def validar_regime_bifasico(self, calor):
        q = self._nao_negativo(calor, "calor")
        limite = self._limite_bifasico()
        if q > limite + 1e-8 * max(1.0, limite):
            raise ValueError("Modelo isotermico nao contempla superaquecimento")

    def estimar_calor_lmtd(self, u, a, tag_in, tag_out):
        """Potencia [W] para agua quente e R134a bifasico a T constante."""
        self._limite_bifasico()  # verifica que entrada declara qualidade
        self._validar_fonte(u, a, tag_in, tag_out)
        t_ref = self.fluidinlet.state["T"]
        dt1 = tag_in - t_ref
        dt2 = tag_out - t_ref
        return self._positivo(u, "U") * self._positivo(a, "area") * self.calcular_lmtd(dt1, dt2)

    def processo_inverso_lmtd(self, u, a, tag_in, tag_out):
        calor = self.estimar_calor_lmtd(u, a, tag_in, tag_out)
        self.validar_regime_bifasico(calor)
        return self.processo_inverso(calor)

    def resolver_trocador(self, u, a, tag_in, ma, cp=4180):
        """Resolve [T_saida_agua (K), calor (W)] para evap. isotermica.

        A temperatura de saida esta limitada por T_ref < T_agua_out < T_agua_in.
        Para evitar um bracket arbitrario, o residuo utiliza os valores-limite
        exatos (a LMTD tende a zero quando uma diferenca tende a zero).
        """
        self._limite_bifasico()
        self._positivo(u, "U")
        self._positivo(a, "area")
        ma = self._positivo(ma, "vazao de agua")
        cp = self._positivo(cp, "cp")
        tag_in = self._positivo(tag_in, "temperatura de entrada da agua")
        t_ref = self.fluidinlet.state["T"]
        if tag_in <= t_ref:
            raise ValueError("Agua precisa entrar mais quente que o refrigerante")

        def residuo(tag_out):
            if tag_out <= t_ref:
                q_lmtd = 0.0  # limite quando delta T na saida tende a zero
            else:
                q_lmtd = self.estimar_calor_lmtd(u, a, tag_in, tag_out)
            q_agua = ma * cp * (tag_in - tag_out)
            return q_lmtd - q_agua

        tag_out = brentq(residuo, t_ref, tag_in)
        calor = ma * cp * (tag_in - tag_out)
        self.validar_regime_bifasico(calor)
        return tag_out, calor

    def separar_regioes(self, calor):
        """Potencia [W] bifasica e potencia [W] para superaquecimento."""
        q = self._nao_negativo(calor, "calor")
        q_sat = self._limite_bifasico()
        return min(q, q_sat), max(0.0, q - q_sat)

    def dimensionar_areas(self, calor, ma, tag_in, u_bi, u_sup, cp=4180):
        """Areas requeridas [m2] para potencia prescrita em contracorrente.

        NAO e previsao de potencia para uma area existente.
        Agua: calor especifico constante, sem mudanca de fase.
        """
        q = self._nao_negativo(calor, "calor")
        ma = self._positivo(ma, "vazao de agua")
        cp = self._positivo(cp, "cp")
        u_bi = self._positivo(u_bi, "U_bifasico")
        u_sup = self._positivo(u_sup, "U_superaquecimento")
        tag_in = self._positivo(tag_in, "temperatura da agua")

        q_bi, q_sup = self.separar_regioes(q)
        t_ref_bi = self.fluidinlet.state["T"]
        tag_out = tag_in - q / (ma * cp)
        tag_front = tag_in - q_sup / (ma * cp)
        if q > 0 and tag_out <= t_ref_bi:
            raise ValueError("A agua sairia com temperatura menor ou igual a temperatura de evaporacao")

        # Calcular primeiro sem alterar atributos: erro nao deve sobrescrever
        # uma saida_inversa previamente valida.
        h_out = self.fluidinlet.state["H"] + q / self.massflow
        t_ref_sup = PropsSI(
            "T", "P", self.fluidinlet.state["P"], "H", h_out,
            self.fluidinlet.fluidType
        )

        if q_bi > 0:
            lmtd_bi = self.calcular_lmtd(
                tag_front - t_ref_bi, tag_out - t_ref_bi
            )
            a_bi = q_bi / (u_bi * lmtd_bi)
        else:
            a_bi = 0.0

        if q_sup > 0:
            lmtd_sup = self.calcular_lmtd(
                tag_in - t_ref_sup, tag_front - t_ref_bi
            )
            a_sup = q_sup / (u_sup * lmtd_sup)
        else:
            a_sup = 0.0

        self.processo_inverso(q)
        return a_bi, a_sup

    def information(self):
        print(f"Calor absorvido ate fluidOutlet [W]: {self.heatAbsorbed:.4f}")
        print("Estado de entrada:", self.fluidinlet.state)
        print("Saida saturada/especificada:", self.fluidOutlet.state)
        if self.saida_inversa is not None:
            print("Saida calculada por calor:", self.saida_inversa.state)
