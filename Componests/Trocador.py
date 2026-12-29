"""Infraestrutura compartilhada de trocadores de calor para pythermocycles.

Convenções: P [Pa], T [K], h [J/kg], vazão [kg/s], potência [W].
Calor positivo em `calor_no_fluido` significa energia recebida pelo fluido.
Hipóteses dos modelos: regime permanente, sem perdas para o ambiente,
pressão constante no refrigerante, sem trabalho e sem variações de EC/EP.
"""

import math
from CoolProp.CoolProp import PropsSI
from Function.FluidState import FluidState


class Trocador:
    def __init__(self, massflow, fluidinlet, fluidtype=None):
        self.massflow = self._positivo(massflow, "massflow")
        self.fluidinlet = self._normalizar_entrada(fluidinlet, fluidtype)
        self.fluidOutlet = None
        self.saida_inversa = None

    @staticmethod
    def _numero(valor, nome):
        if isinstance(valor, bool):
            raise TypeError(f"{nome} deve ser numerico")
        try:
            numero = float(valor)
        except (ValueError, TypeError) as exc:
            raise TypeError(f"{nome} deve ser numerico") from exc
        if not math.isfinite(numero):
            raise ValueError(f"{nome} deve ser finito")
        return numero

    @classmethod
    def _positivo(cls, valor, nome):
        numero = cls._numero(valor, nome)
        if numero <= 0:
            raise ValueError(f"{nome} deve ser positivo")
        return numero

    @classmethod
    def _nao_negativo(cls, valor, nome):
        numero = cls._numero(valor, nome)
        if numero < 0:
            raise ValueError(f"{nome} nao pode ser negativo")
        return numero

    @staticmethod
    def _normalizar_entrada(entrada, fluidtype):
        """Aceita FluidState ou Estado_do_fluido (neste, indicar fluidtype).

        A classe Estado_do_fluido usa `.estado` e nao armazena o nome do fluido.
        Converte-se para FluidState para preservar a API usada no restante dos
        trocadores. O objeto original nao e alterado.
        """
        if hasattr(entrada, "state") and hasattr(entrada, "fluidType"):
            if fluidtype is not None and str(fluidtype) != entrada.fluidType:
                raise ValueError("fluidtype diverge do fluido do estado de entrada")
            estado = entrada
        elif hasattr(entrada, "estado"):
            if not fluidtype:
                raise ValueError(
                    "Para Estado_do_fluido, informe fluidtype (ex.: 'R134a')"
                )
            dados = entrada.estado
            if dados.get("validade", True) is False:
                raise ValueError("O Estado_do_fluido de entrada foi marcado como invalido")
            x = dados.get("Q", -1)
            if x is None or x < 0:
                x = -1
            estado = FluidState(dados["P"], dados["T"], str(fluidtype), x)
            if not math.isclose(
                float(dados["H"]), float(estado.state["H"]),
                rel_tol=1e-6, abs_tol=1e-2
            ):
                raise ValueError("Conversao de Estado_do_fluido gerou entalpias diferentes")
        else:
            raise TypeError(
                "Entrada deve ser FluidState (state/fluidType) "
                "ou Estado_do_fluido (estado + fluidtype)"
            )

        valores = estado.state
        for nome in ("P", "T", "H"):
            if nome not in valores or not math.isfinite(float(valores[nome])):
                raise ValueError(f"Propriedade de entrada invalida: {nome}")
        if valores["P"] <= 0 or valores["T"] <= 0:
            raise ValueError("Pressao e temperatura devem ser positivas")

        # A classe FluidState original aceita P, T e X sem checar coerencia.
        # Checamos apenas quando o proprio estado declara estar saturado.
        if "X" in valores:
            x = float(valores["X"])
            if not 0 <= x <= 1:
                raise ValueError("Titulo do estado de entrada invalido")
            t_sat = PropsSI("T", "P", valores["P"], "Q", x, estado.fluidType)
            if not math.isclose(valores["T"], t_sat, rel_tol=0, abs_tol=0.02):
                raise ValueError("Pressao, temperatura e titulo de entrada inconsistentes")
        return estado

    def criar_saida_saturada(self, titulo):
        x = self._numero(titulo, "titulo")
        if not 0 <= x <= 1:
            raise ValueError("O titulo de saida deve estar entre 0 e 1")
        p = self.fluidinlet.state["P"]
        fluido = self.fluidinlet.fluidType
        t = PropsSI("T", "P", p, "Q", x, fluido)
        saida = FluidState(p, t, fluido, x)
        self.fluidOutlet = saida
        return saida

    def criar_estado_por_ph(self, pressao, entalpia):
        """Constroi FluidState a partir de pressao e entalpia (sem alterar saídas)."""
        p = self._positivo(pressao, "pressao")
        h = self._numero(entalpia, "entalpia")
        fluido = self.fluidinlet.fluidType
        t = PropsSI("T", "P", p, "H", h, fluido)
        x = PropsSI("Q", "P", p, "H", h, fluido)
        # CoolProp utiliza Q=-1 para estado monofasico.
        if not math.isfinite(x) or not 0 <= x <= 1:
            x = -1
        saida = FluidState(p, t, fluido, x)
        if not math.isclose(saida.state["H"], h, rel_tol=1e-6, abs_tol=1e-2):
            raise ValueError("Estado reconstruido nao reproduz a entalpia desejada")
        return saida

    def calor_no_fluido(self, saida=None):
        """Potencia [W] recebida (+) ou rejeitada (-) pelo fluido."""
        if saida is None:
            saida = self.fluidOutlet
        if saida is None:
            raise RuntimeError("Estado de saida ainda nao definido")
        return self.massflow * (
            saida.state["H"] - self.fluidinlet.state["H"]
        )

    @classmethod
    def calcular_lmtd(cls, dt1, dt2):
        """Diferenca de temperatura media logaritmica [K]."""
        d1 = cls._positivo(dt1, "delta_t1")
        d2 = cls._positivo(dt2, "delta_t2")
        if math.isclose(d1, d2, rel_tol=1e-12, abs_tol=1e-12):
            return (d1 + d2) / 2
        return (d1 - d2) / math.log(d1 / d2)

    @classmethod
    def _validar_fonte(cls, u, area, t_in, t_out=None):
        cls._positivo(u, "U")
        cls._positivo(area, "area")
        cls._positivo(t_in, "temperatura de entrada")
        if t_out is not None:
            cls._positivo(t_out, "temperatura de saida")
