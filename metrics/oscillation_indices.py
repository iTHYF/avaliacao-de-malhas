import numpy as np


def calcular_indices_oscilacao(y, setpoint, u_unit):
    # Cruzamentos do SP: conto as vezes em que a PV muda de lado da referência.
    sinais = np.sign(y - setpoint)
    sinais = sinais[sinais != 0] 
    cruzamentos = np.count_nonzero(np.diff(sinais) != 0)
    # Variância da PV ao longo da janela analisada.
    var_saida = np.var(y)
    # Variância da MV ao longo da mesma janela.
    var_controle = np.var(u_unit)

    return var_saida, var_controle, cruzamentos
