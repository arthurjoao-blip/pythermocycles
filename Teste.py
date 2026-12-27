from Componests.Turbomachine import Turbo_machine
# 1. Teste de Turbina (expansão: R134a superaquecido de 12 bar para 3 bar)
print("=== TESTE DE TURBINA ===")
turbina = Turbo_machine(
    massflow=0.05,               # [kg/s]
    pressureInlet=1200000,       # 12 bar [Pa]
    temperatureinlet=350.15,     # 77 °C [K]
    xInlet=-1,                   # -1 ou valor ignorado fora do domo (superaquecido)
    pressureFinal=300000,        # 3 bar [Pa]
    fluidtype="R134a",
    isentropicEfficiency=0.80
)
turbina.information()
turbina.graph_creating_PVreal()


# 2. Teste de Compressor (compressão: R134a de 2 bar para 10 bar)
print("\n=== TESTE DE COMPRESSOR ===")
compressor = Turbo_machine(
    massflow=0.05,               # [kg/s]
    pressureInlet=200000,        # 2 bar [Pa]
    temperatureinlet=285.15,     # 12 °C [K]
    xInlet=-1,                   # superaquecido na entrada
    pressureFinal=1000000,       # 10 bar [Pa]
    fluidtype="R134a",
    isentropicEfficiency=0.80
)
compressor.information()
compressor.graph_creating_PVreal()