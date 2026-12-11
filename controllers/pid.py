import control as ct
import math

def criar_controlador_pid(Kp, Ki, Kd, Ts):
    if not all(math.isfinite(v) for v in (Kp, Ki, Kd, Ts)) or Ts <= 0:
        raise ValueError("Ganhos e Ts devem ser finitos; Ts deve ser positivo.")
    # Aqui monto o PID contínuo, separando as parcelas proporcional e integral.
    P_cont = ct.tf([Kp], [1])
    I_cont = ct.tf([Ki], [1, 0])

    # A parte derivativa usa um filtro de primeira ordem, com N = 10.
    N = 10.0
    Tf = (Kd / (Kp * N)) if abs(Kp) > 0.001 else 0.01
    if Kd and Tf <= 0:
        raise ValueError("Constante de filtragem derivativa não positiva.")
    Tf = max(Tf, 0.001)
    D_cont = ct.tf([Kd, 0], [Tf, 1])

    # Formo o PID completo e separo o PI usado no caminho da referência.
    controlador_cont = P_cont + I_cont + D_cont
    PI_cont = P_cont + I_cont

    # Discretização do controlador PID pelo método de Tustin.
    controlador_disc = ct.sample_system(controlador_cont, Ts, method='tustin')
    PI_disc = ct.sample_system(PI_cont, Ts, method='tustin')

    return controlador_disc, PI_disc