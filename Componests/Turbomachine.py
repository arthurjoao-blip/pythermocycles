from Function.FluidState import FluidState as fluid
from Function.InsentropicPropyte import isentropcicTrasformations as Insentropic
from CoolProp.CoolProp import PropsSI
from Interface.GraphPlot import GraphPlot
from Function.Percas_isentropicas import entropia_gerada_componentes_isentropicos,entalpia_real_componentes_geradores_de_potencia
class Turbo_machine:
        def __init__(self,
                 massflow,
                  pressureInlet,temperatureinlet,xInlet,
                  pressureFinal,fluidtype,isentropicEfficiency ):   
         self.massflow=float(massflow) # [kg/s]
         
         self.fluidinlet=fluid(float(pressureInlet),float(temperatureinlet),str(fluidtype),float(xInlet)) # [Pa], [K],[ex: "Water"] ,[Title]

         self.fluidIsentropic=Insentropic(self.fluidinlet.state["S"],fluidtype,pressureFinal)