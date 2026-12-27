from CoolProp.CoolProp import PropsSI
import math
'''
A classe Estado_do_fluido é responsável por representar o estado de um fluido 
com base em diferentes tipos de entradas, como pressão, temperatura e titulo (Q). Ela utiliza a biblioteca CoolProp para calcular propriedades termodinâmicas do fluido, como entalpia, entropia e volume específico. A função creatingDictState é usada para criar um dicionário contendo essas propriedades com base nos parâmetros fornecidos.
A classe é inicializada com quais quer dois tipos de entradas, com base nisso pode-se determianr as ourtas propriedades do fluido,
com tudo, ao se ter casos onde o fluido está em estado bifásico, é necessario fornecer o titulo (q) para terminar as restantes propriedades, com o q estando entre 0 e 1, e -1 quando não está nessa configuração
na qual é setada como default -1, para quando não se tem o titulo do fluido.
'''
from CoolProp.CoolProp import PropsSI

class Estado_do_fluido:
    def __init__(self,tipo_de_entrada_1,valor_entrada_1,tipo_de_entrada_2,valor_entrada_2,fluido,q=-1):
        self.estado=dict(self.Criando_dicionario_de_estado(fluido,valor_entrada_1,valor_entrada_2,q,tipo_de_entrada_1,tipo_de_entrada_2))


    @staticmethod
    def Criando_dicionario_de_estado(fluid : str, valor_entrada_1: float, valor_entrada_2: float,q: float, tipo_entrada_1: str, tipo_entrada_2: str):
        pressao=0
        temperatura=0
        entalpia=0
        entropia=0
        volume_especifico=0
        if q ==-1:
            pressao=PropsSI("P", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
            entalpia=PropsSI("H", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
            entropia=PropsSI("S", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
            temperatura=PropsSI("T", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
            volume_especifico=PropsSI("D", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)**-1
            validade=True
        else: 
            #verifica se o titulo está entre 0 e 1
            if {tipo_entrada_1, tipo_entrada_2} == {"T", "P"}:
                valor_real_de_entrada_1_saturada=PropsSI(tipo_entrada_1,tipo_entrada_2,valor_entrada_2,"Q",0,fluid)
                #verifica se está na temperatura de saturação para dada pressão, ou pressão de saturação para dada temperatura
                #Nesse caso precisa informar o titulo, pois somente pressão e temperatura não são suficientes 
                validade = math.isclose(valor_real_de_entrada_1_saturada, valor_entrada_1, rel_tol=1e-3)
                if validade:
                    entalpia=PropsSI("H", tipo_entrada_1, valor_entrada_1, "Q", q, fluid)
                    pressao=PropsSI("P", tipo_entrada_1, valor_entrada_1, "Q", q, fluid)
                    entropia=PropsSI("S", tipo_entrada_1, valor_entrada_1, "Q", q, fluid)
                    temperatura=PropsSI("T", tipo_entrada_1, valor_entrada_1, "Q", q, fluid)
                    volume_especifico=PropsSI("D", tipo_entrada_1, valor_entrada_1, "Q", q, fluid)**-1
            
            else:
                #nesse caso é possivel determinar o estado, pois as informações não são combinação de pressão e temperatura
                Qreal=PropsSI("Q", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
                validade = math.isclose(Qreal, q, rel_tol=1e-3)
                if validade:
                    pressao=PropsSI("P", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
                    entalpia=PropsSI("H", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
                    entropia=PropsSI("S", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
                    temperatura=PropsSI("T", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)
                    volume_especifico=PropsSI("D", tipo_entrada_1, valor_entrada_1, tipo_entrada_2, valor_entrada_2, fluid)**-1
        return {"P":pressao, "T":temperatura, "V": volume_especifico, "H":entalpia, "S":entropia, "Q": q, "validade":validade}

