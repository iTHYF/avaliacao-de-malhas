import numpy as np

def calcular_indices_integrais(e, t, dt):
    # Nos índices com tempo, começo a contagem no início do degrau.
    t_relativo = t - t[0]
    
    # IAE: integral do erro absoluto.
    iae = np.sum(np.abs(e)) * dt
    # ISE: integral do erro ao quadrado.
    ise = np.sum(e**2) * dt
    # ITAE: erro absoluto ponderado pelo tempo.
    itae = np.sum(t_relativo * np.abs(e)) * dt
    # ITSE: erro ao quadrado ponderado pelo tempo.
    itse = np.sum(t_relativo * (e**2)) * dt
    
    return iae, ise, itae, itse