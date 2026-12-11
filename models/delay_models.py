"""Atraso puro representado exatamente por um número inteiro de amostras."""
import math
import control as ct


def obter_atraso_discreto(atraso, Ts):
    if not math.isfinite(atraso) or atraso < 0 or not math.isfinite(Ts) or Ts <= 0:
        raise ValueError("Atraso deve ser não negativo e Ts deve ser positivo e finito.")
    # Represento o atraso em amostras; aqui ele precisa ser múltiplo de Ts.
    razao = atraso / Ts
    d = round(razao)
    if not math.isclose(razao, d, rel_tol=1e-10, abs_tol=1e-10):
        raise ValueError("Atraso não é múltiplo inteiro de Ts; aproximação fracionária não implementada.")
    return ct.tf([1], [1] + [0] * d, Ts)
