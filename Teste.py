import numpy as np
import matplotlib.pyplot as plt
import CoolProp.CoolProp as CP

fluido = 'R134a' # ou 'Water', 'Air', 'CO2'

# Exemplo: Ciclo Rankine / Refrigeração simples (4 estados)
# Estado 1: Vapor saturado a 270 K
T1 = 270.0
p1 = CP.PropsSI('P', 'T', T1, 'Q', 1, fluido)
v1 = 1 / CP.PropsSI('D', 'T', T1, 'Q', 1, fluido)
s1 = CP.PropsSI('S', 'T', T1, 'Q', 1, fluido)

# Estado 2: Compressão isentrópica até p2 = 10 bar
p2 = 10e5
s2 = s1
v2 = 1 / CP.PropsSI('D', 'P', p2, 'S', s2, fluido)

# Estado 3: Líquido saturado a p2
p3 = p2
v3 = 1 / CP.PropsSI('D', 'P', p3, 'Q', 0, fluido)
h3 = CP.PropsSI('H', 'P', p3, 'Q', 0, fluido)

# Estado 4: Expansão isentálpica até p1
p4 = p1
h4 = h3
v4 = 1 / CP.PropsSI('D', 'P', p4, 'H', h4, fluido)

# Traçando a curva de saturação (domo de vapor)
T_crit = CP.PropsSI('Tcrit', fluido)
T_domo = np.linspace(230, T_crit - 0.1, 200)
p_domo = [CP.PropsSI('P', 'T', t, 'Q', 0, fluido) for t in T_domo]
v_liq = [1 / CP.PropsSI('D', 'T', t, 'Q', 0, fluido) for t in T_domo]
v_vap = [1 / CP.PropsSI('D', 'T', t, 'Q', 1, fluido) for t in T_domo]

# Curva isentrópica 1 -> 2 (interpolada em pressão)
p_12 = np.linspace(p1, p2, 50)
v_12 = [1 / CP.PropsSI('D', 'P', p, 'S', s1, fluido) for p in p_12]

# Curva isentálpica 3 -> 4
p_34 = np.linspace(p3, p4, 50)
v_34 = [1 / CP.PropsSI('D', 'P', p, 'H', h3, fluido) for p in p_34]

plt.figure(figsize=(8, 5))
plt.plot(v_liq, np.array(p_domo)/1e5, 'k--', alpha=0.5, label='Domo de saturação')
plt.plot(v_vap, np.array(p_domo)/1e5, 'k--', alpha=0.5)

# Plotando o ciclo
plt.plot(v_12, p_12/1e5, 'b-', lw=2)
plt.plot([v2, v3], [p2/1e5, p3/1e5], 'b-', lw=2)
plt.plot(v_34, p_34/1e5, 'b-', lw=2)
plt.plot([v4, v1], [p4/1e5, p1/1e5], 'b-', lw=2)

plt.xscale('log') # Escala logarítmica facilita ver a região bifásica
plt.xlabel('Volume específico $v$ [m³/kg]')
plt.ylabel('Pressão $p$ [bar]')
plt.title(f'Diagrama p-v ({fluido})')
plt.grid(True, which="both", ls=":", alpha=0.6)
plt.legend()
plt.show()