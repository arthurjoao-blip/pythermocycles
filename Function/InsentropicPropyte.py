#The isenctropicTrasformation using the Temperature target and incial entropy
from CoolProp.CoolProp import PropsSI
class isentropcicTrasformations:
    def __init__(self,entropy,fluid,Ttaget ):
        self.state=dict(self.creatingDictState(entropy,Ttaget,fluid))
    @staticmethod
    def creatingDictState(entropy,Ptaget,fluid):
                enthalpy=PropsSI("H","P",Ptaget,"S",entropy,fluid)
                Temperature=PropsSI("T","P",Ptaget,"S",entropy,fluid)
                specificVolume=PropsSI("D","S",entropy,"P",Ptaget,fluid)**(-1)
                X=PropsSI("Q","S",entropy,"P",Ptaget,fluid)
                return {"P":Ptaget, "T":Temperature, "V": specificVolume, "H":enthalpy, "S":entropy, "X": X}

#está sem problema, estou conseguindo calcular o estado final, com base em grandezas que não dão errado dentro do sino de saturação.