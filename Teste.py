from Componests.MaquinasTurbo import Maquina_turbo as Mt

print("T=== TESTE DE TURBINA NOVA ===")
Turbina=Mt("R134a",1200000,"P",(350.15-7),"T",320000,"P",0.8,0.05)
Turbina.informacao_do_componente()
Turbina.gerador_de_grafico_PV_real()

print("T=== TESTE DE COMPRESSOR NOVA ===")
Compressor=Mt("R134a",200000,"P",(285.15-7),"T",1000000,"P",0.8,0.05)
Compressor.informacao_do_componente()
Compressor.gerador_de_grafico_PV_real()

