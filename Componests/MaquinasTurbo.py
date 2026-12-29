from Function.Estado_do_fluido import Estado_do_fluido as fluido
from Function.InsentropicPropyte import isentropcicTrasformations as Insentropic
from CoolProp.CoolProp import PropsSI
from Interface.GraphPlot import GraphPlot
from Function.Percas_isentropicas import entropia_gerada_componentes_isentropicos,entalpia_real_componentes_geradores_de_potencia
from Interface.auxiliar_de_grafico import Creating_Pmap_Vmap_Isentropic, Creating_Pmap_Vmap_Real

class Maquina_turbo:
    def __init__(self,fluido_de_trabalho,
                 entrada_1_estado_inicial,tipo_entrada_1_estado_inicial,
                 entrada_2_estado_inicial,tipo_entrada_2_estado_inicial,
                 entrada_1_estado_final,tipo_entrada_1_estado_final,
                 eficiencia_isentropica, fluxo_massa):
                 self.fluido_de_trabalho=fluido_de_trabalho
                 self.mass_flow=float(fluxo_massa) # [kg/s]
                 self.fluido_de_entrada=fluido(tipo_entrada_1_estado_inicial,entrada_1_estado_inicial,tipo_entrada_2_estado_inicial,entrada_2_estado_inicial,fluido_de_trabalho)
                 self.fluido_de_saida_isentropico=Insentropic(self.fluido_de_entrada.estado["S"],fluido_de_trabalho,entrada_1_estado_final)
                 eficiencia_equivalente=self.eficiencia_equivalente(self.fluido_de_entrada.estado["P"],self.fluido_de_saida_isentropico.state["P"],eficiencia_isentropica)
                 entalpia_real=entalpia_real_componentes_geradores_de_potencia(eficiencia_equivalente,self.fluido_de_entrada.estado["H"],self.fluido_de_saida_isentropico.state["H"])
                 self.fluido_de_saida_real=fluido("H",entalpia_real,tipo_entrada_1_estado_final,entrada_1_estado_final,fluido_de_trabalho)
                 self.entropia_gerada=float(entropia_gerada_componentes_isentropicos(self.fluido_de_entrada,self.fluido_de_saida_real,self.mass_flow))
                 self.Potencial_gerada=float(self.mass_flow*(self.fluido_de_entrada.estado["H"]-self.fluido_de_saida_real.estado["H"]))
                 self.mapa_de_pressao_volume_especifico_isentropico=Creating_Pmap_Vmap_Isentropic (fluido_de_trabalho,self.fluido_de_entrada.estado["P"],self.fluido_de_saida_real.estado["P"],self.fluido_de_entrada.estado["S"])
                 self.mapa_de_pressao_volume_especifico_real=Creating_Pmap_Vmap_Real(self.fluido_de_entrada.estado["S"],self.fluido_de_saida_real.estado["S"],fluido_de_trabalho,self.fluido_de_entrada.estado["P"],self.fluido_de_saida_real.estado["P"])
    @staticmethod
    def eficiencia_equivalente(pressao_inicial, pressao_final,eficiencia_isentropica):
        if pressao_final> pressao_inicial:
            return eficiencia_isentropica**-1
        else: 
            return eficiencia_isentropica

    def informacao_do_componente(self):
          print(f"Potencia Gerada [W]: {self.Potencial_gerada:.4f}")
          print(f"Entropia Gerada [W/k]: {self.entropia_gerada:.6f}")
          print("Fluido de entrada: ",self.fluido_de_entrada.estado)
          print("Fluido de saida isentropico: ",self.fluido_de_saida_isentropico.state)
          print("Fluido de saida Real: ",self.fluido_de_saida_real.estado)

    def gerador_de_grafico_PV_real(self):
          graphPlot=GraphPlot(self.fluido_de_trabalho,self.mapa_de_pressao_volume_especifico_real["Pmap"],self.mapa_de_pressao_volume_especifico_real["Vmap"])
          graphPlot.plot()
          pass

    def gerador_de_grafico_PV_isentropico(self):
          graphPlot=GraphPlot(self.fluido_de_trabalho,self.mapa_de_pressao_volume_especifico_isentropico["Pmap"],self.mapa_de_pressao_volume_especifico_isentropico["Vmap"])
          graphPlot.plot()
          pass