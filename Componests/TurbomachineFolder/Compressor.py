# W + Q = (h2-h1)mf, I want determinations the Final temperature
# valor = PropsSI(saida, nome_entrada1, valor1, nome_entrada2, valor2, fluido)
from Function.FluidState import fluidState as fluid
from Function.InsentropicPropyte import isentropcicTrasformations as Insentropic
from CoolProp.CoolProp import PropsSI
class compressor:
    def __init__(self,
                 massflow,
                  pressureInlet,temperatureinlet,
                  temperatureOutlet,fluidtype,isentropicEfficiency ):
        
        self.massflow=float(massflow) # [kg/s]
        self.fluidinlet=fluid(float(pressureInlet),float(temperatureinlet),str(fluidtype))
        self.fluidIsentropic=Insentropic(self.fluidinlet.state["S"],fluidtype,temperatureOutlet)
        Hreal=self.entalphyReal(isentropicEfficiency,self.fluidinlet.state["H"], self.fluidIsentropic.state["H"])
        Treal=PropsSI("T","P",self.fluidIsentropic.state["P"],"H",Hreal,fluidtype)
        self.fluidOutlet=fluid(self.fluidIsentropic.state["P"],Treal,fluidtype)
        self.Sger=float(self.EntropyGenerationFlow(self.fluidinlet,self.fluidOutlet,massflow))
        self.power=float( compressor.PowerUsing (self.fluidinlet,self.fluidOutlet,massflow))

 #Nc= (entalphyInsentropic-entalphyInlet)/(enthalpyOutlet-entalphyInlet)
    @staticmethod
    def entalphyReal(Nc,entalphyInlet,entalphyisentropic):
        return (((entalphyisentropic-entalphyInlet)/Nc) + entalphyInlet) 

#Sger=mf*(S2-S1)
    @staticmethod
    def EntropyGenerationFlow(FluidInlet: fluid,FluidOutlet : fluid ,massflow):
        return float((massflow*(FluidOutlet.state["S"]-FluidInlet.state["S"])))
    @staticmethod
    def PowerUsing(FluidInlet: fluid,FluidOutlet : fluid ,massflow):
        return (massflow*( FluidInlet.state["H"]-FluidOutlet.state["H"])) 
    def information(self):
        print(f"Power using [W]: {self.power:.4f}")
        print(f"Sger [W/K]: {self.Sger:.6f}")
        print("Inlet fluid state:", self.fluidinlet.state)
        print("Isentropic outlet state:", self.fluidIsentropic.state)
        print("Outlet fluid state:", self.fluidOutlet.state)