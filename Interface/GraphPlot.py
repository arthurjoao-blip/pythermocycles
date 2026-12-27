import numpy as np
import matplotlib.pyplot as plt
import CoolProp.CoolProp as CP 
class GraphPlot:
    def __init__(self, fluid,Pmap:list,vmap:list):
        self.fluid = fluid

        self.Tcrit = CP.PropsSI('Tcrit', self.fluid)
        self.T_limite_inf = max(CP.PropsSI('Ttriple', self.fluid), CP.PropsSI('Tmin', self.fluid)) + 0.1
        self.T_domo = np.linspace(self.T_limite_inf , self.Tcrit - 0.1, 200)
        self.p_domo = [CP.PropsSI('P', 'T', t, 'Q', 0, self.fluid) for t in self.T_domo]
        self.v_liq = [1 / CP.PropsSI('D', 'T', t, 'Q', 0, self.fluid) for t in self.T_domo]
        self.v_vap = [1 / CP.PropsSI('D', 'T', t, 'Q', 1, self.fluid) for t in self.T_domo]
        self.pmap = Pmap
        self.vmap = vmap

    def plot(self):
        plt.figure(figsize=(8, 5))
        plt.plot(self.v_liq, np.array(self.p_domo)/1e5, 'k--', alpha=0.5, label='Domo de saturação')
        plt.plot(self.v_vap, np.array(self.p_domo)/1e5, 'k--', alpha=0.5)
        
        p_bar = np.array(self.pmap) / 1e5
        plt.plot(self.vmap, p_bar, 'b-', lw=2, label='Ciclo')

        # Adiciona a seta indicando o sentido da transformação no meio da curva
        if len(self.vmap) > 1:
            idx = len(self.vmap) // 2
            plt.annotate(
                '',
                xy=(self.vmap[idx + 1], p_bar[idx + 1]),     # ponta da seta
                xytext=(self.vmap[idx], p_bar[idx]),         # base da seta
                arrowprops=dict(arrowstyle='->', color='blue', lw=2, mutation_scale=20)
            )

        plt.xscale('log')
        plt.xlabel('Volume específico $v$ [m³/kg]')
        plt.ylabel('Pressão $p$ [bar]')
        plt.title(f'Diagrama p-v ({self.fluid})')
        plt.grid(True, which="both", ls=":", alpha=0.6)
        plt.legend()
        plt.tight_layout()
        plt.show()