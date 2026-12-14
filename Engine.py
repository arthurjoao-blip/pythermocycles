class Maquina: 
    def __init__(self,temperature,entropy,massFlow,CiclyType,components):
        self.massFlow=massFlow
        self.Temperature=temperature
        self.Entropy= entropy
        self.Cicly= CiclyType
        self.components=components

