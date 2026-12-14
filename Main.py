from Componests.Turbomachine import Turbo_machine  # Ajuste o nome do arquivo/pasta se necessário

# Simulação de expansão (ex: lado de alta para baixa pressão em ciclo com R134a)
turb = Turbo_machine(
    massflow=0.05,              # [kg/s]
    pressureInlet=1200000,      # [Pa] (12 bar - alta pressão na entrada)
    temperatureinlet=340.15,    # [K] (~67 °C - vapor superaquecido na entrada)
    temperatureOutlet=285.15,   # [K] (~12 °C - temperatura isentrópica de saída)
    fluidtype="R134a",
    isentropicEfficiency=0.80,
)

turb.information()