from CoolProp.CoolProp import PropsSI
def Creating_Pmap_Vmap_Isentropic(fluidtype,pressureinitial,pressurefinal,S):
        vmap=[]
        pmap=[]
        for i in range(1,101):
            pressure=pressureinitial+(pressurefinal-pressureinitial)*i/100
            pmap.append(pressure)
            v=PropsSI("D","P",pressure,"S",S,fluidtype)**(-1)
            vmap.append(v)
        return{"Pmap":pmap,"Vmap":vmap}

    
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