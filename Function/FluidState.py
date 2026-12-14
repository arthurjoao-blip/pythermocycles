from CoolProp.CoolProp import PropsSI
#Criar uma condição para ver o X
class fluidState:
    def __init__(self,pressure,temperature,fluid, X ):
        self.pressure= float(pressure)
        self.temperature= float(temperature)
        self.fluidType=str(fluid)
        self.state= dict(self.creatingDictState(self.fluidType,pressure,temperature))

    @staticmethod
    def creatingDictState(fluid : str, pressure: float, temperature: float):
                enthalpy=PropsSI("H","T",temperature,"P",pressure,fluid)
                entropy=PropsSI("S","T",temperature,"P",pressure,fluid)
                specificVolume=PropsSI("D","T",temperature,"P",pressure,fluid)**(-1)
                return {"P":pressure, "T":temperature, "V": specificVolume, "H":enthalpy, "S":entropy}
