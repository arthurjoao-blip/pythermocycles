from Componests.Turbomachine import Turbo_machine

# Simulação de expansão (12 bar para 3 bar com R134a)
turb = Turbo_machine(
    massflow=0.05,              # [kg/s]
    pressureInlet=1200000,      # [Pa] (12 bar - alta pressão na entrada)
    temperatureinlet=340.15,    # [K] (~67 °C - vapor superaquecido na entrada)
    xInlet=-1,                # Ignorado quando P e T definem o estado monofásico, portanto colcado como -1 (Padrão do CoolProp)
    pressureFinal=300000,       # [Pa] (3 bar - baixa pressão na saída)
    fluidtype="R134a",
    isentropicEfficiency=0.80,
)

turb.information()
turb.graph_creating_PVreal()
turb.graph_creating_PV_Isentropic()