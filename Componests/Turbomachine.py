from Function.FluidState import FluidState as fluid
from Function.InsentropicPropyte import isentropcicTrasformations as Insentropic
from CoolProp.CoolProp import PropsSI
from Interface.GraphPlot import GraphPlot
from Function.Percas_isentropicas import entropia_gerada_componentes_isentropicos,entalpia_real_componentes_geradores_de_potencia
from Interface.auxiliar_de_grafico import Creating_Pmap_Vmap_Isentropic, Creating_Pmap_Vmap_Real

class Turbo_machine:
    def __init__(self,
             massflow,
             pressureInlet,temperatureinlet,xInlet,
             pressureFinal,fluidtype,isentropicEfficiency ):   
        self.massflow=float(massflow) # [kg/s]

        self.fluidinlet=fluid(float(pressureInlet),float(temperatureinlet),str(fluidtype),float(xInlet)) # [Pa], [K],[ex: "Water"] ,[Title]

        self.fluidIsentropic=Insentropic(self.fluidinlet.state["S"],fluidtype,pressureFinal) 

        efficiency_relative=self.efficiency_conversion(pressureInlet,self.fluidIsentropic.state["P"],isentropicEfficiency)

        entalpia_real=entalpia_real_componentes_geradores_de_potencia(efficiency_relative,self.fluidinlet.state["H"], self.fluidIsentropic.state["H"])

        temperatura_final_real=PropsSI("T","P",self.fluidIsentropic.state["P"],"H",entalpia_real,fluidtype)

        titulo_final=PropsSI("Q","P",self.fluidIsentropic.state["P"],"H",entalpia_real,fluidtype)

        self.fluidOutlet=fluid(self.fluidIsentropic.state["P"],temperatura_final_real,fluidtype,titulo_final)

        self.Sger=float(entropia_gerada_componentes_isentropicos(self.fluidinlet,self.fluidOutlet,self.massflow))

        self.power=float( self.PowerUsing (self.fluidinlet,self.fluidOutlet,massflow)) #[W]

        self.Pmap_Vmap_Isentropic= Creating_Pmap_Vmap_Isentropic(self.fluidinlet.fluidType,self.fluidinlet.state["P"],
                                                                self.fluidOutlet.state["P"],self.fluidinlet.state["S"])
        self.Pmap_Vmap_Real= Creating_Pmap_Vmap_Real(self.fluidinlet.state["S"],
                                                                   self.fluidOutlet.state["S"],self.fluidinlet.fluidType,
                                                                     self.fluidinlet.state["P"],self.fluidOutlet.state["P"])

    @staticmethod
    def efficiency_conversion(pressureinitial, pressurefinal,ef):
        if pressurefinal> pressureinitial:
            return ef**-1
        else: 
            return ef
    @staticmethod
    def PowerUsing(FluidInlet: fluid,FluidOutlet : fluid ,massflow):
        return (massflow*( FluidInlet.state["H"]-FluidOutlet.state["H"])) 

    
    def information(self):
            print(f"Power using [W]: {self.power:.4f}")
            print(f"Sger [W/K]: {self.Sger:.6f}")
            print("Inlet fluid state:", self.fluidinlet.state)
            print("Isentropic outlet state:", self.fluidIsentropic.state)
            print("Outlet fluid state:", self.fluidOutlet.state)

    def graph_creating_PVreal(self):
        graphPlot=GraphPlot(self.fluidinlet.fluidType,self.Pmap_Vmap_Real["Pmap"],self.Pmap_Vmap_Real["Vmap"])
        graphPlot.plot()

    def graph_creating_PV_Isentropic(self):
        graphPlot=GraphPlot(self.fluidinlet.fluidType,self.Pmap_Vmap_Isentropic["Pmap"],self.Pmap_Vmap_Isentropic["Vmap"])   
        graphPlot.plot()