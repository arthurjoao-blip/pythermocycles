"""Testes de regressao e consistencia para os trocadores atualizados.

Executar da raiz do pythermocycles:
    python -m pytest -q test_trocadores_atualizados.py
Requer CoolProp, SciPy e pytest instalados.
"""
import math

import pytest
from CoolProp.CoolProp import PropsSI

from Function.FluidState import FluidState
from Componests.Trocador import Trocador
from Componests.Trocadores_Folder.Evaporador import Evaporador
from Componests.Trocadores_Folder.Condensador import Condensador


def entrada_saturada(p, x, fluido="R134a"):
    t = PropsSI("T", "P", p, "Q", x, fluido)
    return FluidState(p, t, fluido, x)


def entrada_evaporador():
    p = PropsSI("P", "T", 273.15, "Q", 0.25, "R134a")
    return entrada_saturada(p, 0.25)


def test_lmtd_e_validacoes():
    assert Trocador.calcular_lmtd(20, 12) == pytest.approx(15.6609215)
    assert Trocador.calcular_lmtd(10, 10) == pytest.approx(10)
    with pytest.raises(ValueError):
        Trocador.calcular_lmtd(0, 12)
    with pytest.raises(ValueError):
        Trocador.calcular_lmtd(float("nan"), 12)


def test_evaporador_inverso_3000_e_independencia():
    ev = Evaporador(0.05, entrada_evaporador())
    h_sat = ev.fluidOutlet.state["H"]
    estado = ev.processo_inverso(3000)
    assert estado is ev.saida_inversa
    assert estado.state["X"] == pytest.approx(0.5521095, abs=2e-5)
    assert estado.state["T"] == pytest.approx(273.15, abs=1e-5)
    assert ev.calor_no_fluido(ev.saida_inversa) == pytest.approx(3000, rel=1e-7)
    assert ev.fluidOutlet.state["X"] == 1
    assert ev.fluidOutlet.state["H"] == pytest.approx(h_sat)
    assert ev.heatAbsorbed == pytest.approx(ev.calor_no_fluido())


def test_evaporador_lmtd_e_solver_bifasico():
    ev = Evaporador(0.05, entrada_evaporador())
    q_lmtd = ev.estimar_calor_lmtd(500, 0.4, 293.15, 285.15)
    assert q_lmtd == pytest.approx(3132.18430235, rel=1e-8)
    t_agua, q = ev.resolver_trocador(500, 0.4, 293.15, 0.10)
    assert t_agua == pytest.approx(285.544630740, abs=1e-5)
    assert q == pytest.approx(3179.04435, abs=0.1)
    ev.processo_inverso(q)
    assert q == pytest.approx(0.10 * 4180 * (293.15 - t_agua), abs=1e-6)
    assert q == pytest.approx(ev.calor_no_fluido(ev.saida_inversa), abs=1e-5)
    with pytest.raises(ValueError, match="superaquecimento"):
        ev.resolver_trocador(500, 3.0, 293.15, 0.10)


@pytest.mark.parametrize("q,ref_bi,ref_sup", [
    (3000, 0.33063965, 0.0),
    (8000, 1.03227918, 0.21983156),
])
def test_evaporador_dimensionamento(q, ref_bi, ref_sup):
    ev = Evaporador(0.05, entrada_evaporador())
    a_bi, a_sup = ev.dimensionar_areas(q, 0.20, 293.15, 500, 200)
    assert a_bi == pytest.approx(ref_bi, rel=2e-4, abs=1e-7)
    assert a_sup == pytest.approx(ref_sup, rel=2e-4, abs=1e-7)
    assert ev.calor_no_fluido(ev.saida_inversa) == pytest.approx(q, rel=1e-7)
    assert ev.fluidOutlet.state["X"] == 1


def test_evaporador_rejeicao_nao_altera_saida_anterior():
    ev = Evaporador(0.05, entrada_evaporador())
    ev.processo_inverso(3000)
    saida_anterior = ev.saida_inversa
    with pytest.raises(ValueError, match="A agua sairia"):
        ev.dimensionar_areas(20000, 0.20, 293.15, 500, 200)
    assert ev.saida_inversa is saida_anterior


def test_condensador_saturado_e_inverso():
    p = 800_000
    cond = Condensador(0.05, entrada_saturada(p, 1))
    assert cond.fluidOutlet.state["X"] == 0
    assert cond.heatRejected > 0
    h_v = PropsSI("H", "P", p, "Q", 1, "R134a")
    h_l = PropsSI("H", "P", p, "Q", 0, "R134a")
    assert cond.heatRejected == pytest.approx(0.05 * (h_v - h_l))
    cond.processo_inverso(1000)
    assert cond.calor_no_fluido(cond.saida_inversa) == pytest.approx(-1000, abs=1e-5)
    assert cond.fluidOutlet.state["X"] == 0


def test_condensador_solver_balanco():
    cond = Condensador(0.05, entrada_saturada(800_000, 1))
    t_ref = cond.fluidinlet.state["T"]
    tag_in = t_ref - 20
    tag_out, calor = cond.resolver_trocador(300, 0.2, tag_in, 0.2)
    assert tag_in < tag_out < t_ref
    assert calor > 0
    assert calor == pytest.approx(0.2 * 4180 * (tag_out - tag_in), rel=1e-8)
    cond.processo_inverso(calor)
    assert -cond.calor_no_fluido(cond.saida_inversa) == pytest.approx(calor, rel=1e-8)


def test_estado_do_fluido_compatibilidade_explicita():
    # A nova classe de estado guarda .estado e nao guarda o nome do fluido.
    from Function.Estado_do_fluido import Estado_do_fluido
    p = PropsSI("P", "T", 273.15, "Q", 0.25, "R134a")
    estado_novo = Estado_do_fluido("T", 273.15, "P", p, "R134a", q=0.25)
    ev = Evaporador(0.05, estado_novo, fluidtype="R134a")
    assert ev.fluidinlet.state["H"] == pytest.approx(estado_novo.estado["H"])
    with pytest.raises(ValueError, match="informe fluidtype"):
        Evaporador(0.05, estado_novo)

# Testes de regressao incorporados do roteiro basico anterior.
def test_saidas_saturadas_e_balanco_energetico_basico():
    m = 0.05
    p_cond = 800_000
    t_cond = PropsSI("T", "P", p_cond, "Q", 1, "R134a")
    cond = Condensador(m, entrada_saturada(p_cond, 1))
    assert cond.fluidOutlet.state["P"] == pytest.approx(p_cond)
    assert cond.fluidOutlet.state["T"] == pytest.approx(t_cond)
    assert cond.fluidOutlet.state["X"] == pytest.approx(0)

    p_evap = 300_000
    x_in = 0.25
    t_evap = PropsSI("T", "P", p_evap, "Q", x_in, "R134a")
    evap = Evaporador(m, entrada_saturada(p_evap, x_in))
    assert evap.fluidOutlet.state["P"] == pytest.approx(p_evap)
    assert evap.fluidOutlet.state["T"] == pytest.approx(t_evap)
    assert evap.fluidOutlet.state["X"] == pytest.approx(1)

    h_in = PropsSI("H", "P", p_evap, "Q", x_in, "R134a")
    h_out = PropsSI("H", "P", p_evap, "Q", 1, "R134a")
    assert evap.heatAbsorbed == pytest.approx(m * (h_out - h_in), rel=1e-7)


def test_potencia_dobra_ao_dobrar_vazao_massica():
    entrada_cond = entrada_saturada(800_000, 1)
    cond = Condensador(0.05, entrada_cond)
    cond_dobro = Condensador(0.10, entrada_cond)
    assert cond_dobro.heatRejected == pytest.approx(2 * cond.heatRejected)

    entrada_evap = entrada_saturada(300_000, 0.25)
    evap = Evaporador(0.05, entrada_evap)
    evap_dobro = Evaporador(0.10, entrada_evap)
    assert evap_dobro.heatAbsorbed == pytest.approx(2 * evap.heatAbsorbed)


@pytest.mark.parametrize("vazao", [-0.05, 0, float("nan")])
def test_vazao_massica_invalida_e_rejeitada(vazao):
    entrada = entrada_saturada(800_000, 1)
    with pytest.raises(ValueError):
        Condensador(vazao, entrada)


def test_titulo_de_saida_invalido_e_rejeitado():
    entrada = entrada_saturada(300_000, 0.25)
    with pytest.raises(ValueError):
        Evaporador(0.05, entrada, xOutlet=1.5)
