from Function.FluidState import FluidState as fluid
from Function.InsentropicPropyte import isentropcicTrasformations as Insentropic
from CoolProp.CoolProp import PropsSI
from Interface.GraphPlot import GraphPlot
class Turbo_machine:
    
    def __init__(self,
                 massflow,
                  pressureInlet,temperatureinlet,xInlet,
                  pressureFinal,fluidtype,isentropicEfficiency ):

        self.massflow=float(massflow) # [kg/s]

        #fluid instance
        self.fluidinlet=fluid(float(pressureInlet),float(temperatureinlet),str(fluidtype),float(xInlet)) # [Pa], [K],[ex: "Water"] ,[Title]
        #Insentropic trasformation in the started fluid
        self.fluidIsentropic=Insentropic(self.fluidinlet.state["S"],fluidtype,pressureFinal) 

        #Generalized efficiency for calculation within a single class, N_c = N_t^**-1; the actual Hreal is determined using turbine calculations.
        efficiency_relative=self.efficiency_conversion(pressureInlet,self.fluidIsentropic.state["P"],isentropicEfficiency)

        #Calculated the real entalphy that the isentropic efficiency
        Hreal=self.entalphyReal(efficiency_relative,self.fluidinlet.state["H"], self.fluidIsentropic.state["H"]) 

        #Calculated the real temperature with final pressure and final entalphy real 
        Treal=PropsSI("T","P",self.fluidIsentropic.state["P"],"H",Hreal,fluidtype)

        #stade of the final fluid 
        self.fluidOutlet=fluid(self.fluidIsentropic.state["P"],Treal,fluidtype,self.fluidIsentropic.state["X"])

        #Entropy generantion
        self.Sger=float(self.EntropyGenerationFlow(self.fluidinlet,self.fluidOutlet,massflow)) # [W/k]

        self.power=float( Turbo_machine.PowerUsing (self.fluidinlet,self.fluidOutlet,massflow)) #[W]

        self.Pmap_Vmap_Isentropic= Turbo_machine.Creating_Pmap_Vmap_Isentropic(self.fluidinlet.fluidType,self.fluidinlet.state["P"],
                                                                self.fluidOutlet.state["P"],self.fluidinlet.state["S"])
        self.Pmap_Vmap_Real= Turbo_machine.Creating_Pmap_Vmap_Real(self.fluidinlet.state["S"],
                                                                   self.fluidOutlet.state["S"],self.fluidinlet.fluidType,
                                                                   self.fluidinlet.state["P"],self.fluidOutlet.state["P"])


#Nt=Nc**-1
    #nt=(h1-h2r)/(h1-h2s), this calculations is determined with the turbine calculete
    @staticmethod
    def entalphyReal(nt,entalphyInlet,entalphyisentropic):
        return (entalphyInlet -nt*(entalphyInlet -entalphyisentropic))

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

    @staticmethod
    def efficiency_conversion(pressureinitial, pressurefinal,ef):
        if pressurefinal> pressureinitial:
            return ef**-1
        else: 
            return ef

        
    @staticmethod 
    def Creating_Pmap_Vmap_Isentropic(fluidtype,pressureinitial,pressurefinal,S):
        vmap=[]
        pmap=[]
        for i in range(1,101):
            pressure=pressureinitial+(pressurefinal-pressureinitial)*i/100
            pmap.append(pressure)
            v=PropsSI("D","P",pressure,"S",S,fluidtype)**(-1)
            vmap.append(v)
        return{"Pmap":pmap,"Vmap":vmap}

    
    @staticmethod 
    def Creating_Pmap_Vmap_Real(Si,Sf,fluidtype,pressureinitial,pressurefinal):
        vmap=[]
        pmap=[]
        for i in range(1,101):
            pressure=pressureinitial+(pressurefinal-pressureinitial)*i/100
            pmap.append(pressure)
            S=Si+(Sf-Si)*i/100
            v=PropsSI("D","P",pressure,"S",S,fluidtype)**(-1)
            vmap.append(v)
        return{"Pmap":pmap,"Vmap":vmap}


    def graph_creating_PVreal(self):
        graphPlot=GraphPlot(self.fluidinlet.fluidType,self.Pmap_Vmap_Real["Pmap"],self.Pmap_Vmap_Real["Vmap"])
        graphPlot.plot()

    def graph_creating_PV_Isentropic(self):
        graphPlot=GraphPlot(self.fluidinlet.fluidType,self.Pmap_Vmap_Isentropic["Pmap"],self.Pmap_Vmap_Isentropic["Vmap"])   
        graphPlot.plot()
