from CoolProp.CoolProp import PropsSI

class FluidState:
    def __init__(self,pressure,temperature,fluid, X ):
        self.pressure= float(pressure)
        self.temperature= float(temperature)
        self.fluidType=str(fluid)
        self.X= float(X)
        self.state= dict(self.creatingDictState(self.fluidType,pressure,temperature,self.X))

    @staticmethod
    def creatingDictState(fluid : str, pressure: float, temperature: float,X: float):
                #in this case, we can representation the state with the pressure and temperature
                if X==-1:
                    enthalpy=PropsSI("H","T",temperature,"P",pressure,fluid)
                    entropy=PropsSI("S","T",temperature,"P",pressure,fluid)
                    specificVolume=PropsSI("D","T",temperature,"P",pressure,fluid)**(-1)
                    return {"P":pressure, "T":temperature, "V": specificVolume, "H":enthalpy, "S":entropy}
                else:
                    enthalpy=PropsSI("H","Q",X,"P",pressure,fluid)
                    entropy=PropsSI("S","Q",X,"P",pressure,fluid)
                    specificVolume=PropsSI("D","Q",X,"P",pressure,fluid)**(-1)
                    return {"P":pressure, "T":temperature, "V": specificVolume, "H":enthalpy, "S":entropy, "X": X}
