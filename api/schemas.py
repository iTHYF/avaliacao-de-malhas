from enum import IntEnum
from pydantic import BaseModel, Field, model_validator
from typing import List

class TipoPlanta(IntEnum):
    FOPDT = 1
    SOPDT = 2

class SentidoTeste(IntEnum):
    SUBIDA = 1
    DESCIDA = 2
    AMBOS = 3

class CriterioParada(IntEnum):
    ACOMODACAO = 1
    TEMPO_MAXIMO = 2

class MalhaInfo(BaseModel):
    nome_malha: str
    var_controlada: str
    var_manipulada: str
    unidade_engenharia: str
    responsavel_tecnico: str

class LimitesOperacionais(BaseModel):
    f_op_min: float = Field(..., allow_inf_nan=False)
    f_op_max: float = Field(..., allow_inf_nan=False)
    l_sp_min: float = Field(..., allow_inf_nan=False)
    l_sp_max: float = Field(..., allow_inf_nan=False)
    l_mv_min: float = Field(..., allow_inf_nan=False)
    l_mv_max: float = Field(..., allow_inf_nan=False)
    limite_overshoot: float = Field(..., ge=0, allow_inf_nan=False)
    limite_esforco: float = Field(..., gt=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def verificar_faixas(self):
        for a, b in ((self.f_op_min, self.f_op_max), (self.l_sp_min, self.l_sp_max),
                     (self.l_mv_min, self.l_mv_max)):
            if not a < b:
                raise ValueError("Os limites inferiores devem ser menores que os superiores.")
        return self

# Regras de entrada dos parâmetros da planta.
class PlantaFisica(BaseModel):
    tipo_planta: TipoPlanta
    K: float = Field(..., allow_inf_nan=False)
    tau: float = Field(..., gt=0, allow_inf_nan=False)
    zeta: float = Field(1.0, gt=0, allow_inf_nan=False)
    T: float = Field(..., ge=0, allow_inf_nan=False)
    SP: float = Field(..., allow_inf_nan=False)
    MV0: float = Field(..., allow_inf_nan=False)

# Regras de entrada dos parâmetros de simulação.
class ConfiguracaoEnsaio(BaseModel):
    amp_degrau: float = Field(..., gt=0, allow_inf_nan=False)
    sentido_teste: SentidoTeste
    t_estabilizacao: float = Field(..., ge=0, allow_inf_nan=False)
    t_duracao_max: float = Field(..., gt=0.0, allow_inf_nan=False)
    criterio_parada: CriterioParada
    num_repeticoes: int = Field(1, ge=1)
    intervalo_testes: float = Field(..., gt=0, allow_inf_nan=False)
    tolerancia_rp: float = Field(..., gt=0.0, lt=100.0, allow_inf_nan=False)
    tempo_amostragem: float = Field(..., gt=0.0, allow_inf_nan=False)

class QuestionarioRestricoes(BaseModel):
    ov: int = Field(..., ge=1, le=3)
    comp: int = Field(..., ge=1, le=3)
    atu: int = Field(..., ge=0, le=1)
    trans: int = Field(..., ge=1, le=3)
    perm: int = Field(..., ge=1, le=3)

class PIDConfig(BaseModel):
    id: int
    Kp: float = Field(..., allow_inf_nan=False)
    Ki: float = Field(..., allow_inf_nan=False)
    Kd: float = Field(..., allow_inf_nan=False)

# Dados completos recebidos pela API, incluindo a lista de PIDs.
class AvaliacaoRequest(BaseModel):
    malha: MalhaInfo
    limites: LimitesOperacionais
    planta: PlantaFisica
    ensaio: ConfiguracaoEnsaio
    restricoes: QuestionarioRestricoes
    controladores: List[PIDConfig] = Field(..., min_length=2)

    @model_validator(mode="after")
    def verificar_controladores(self):
        ids = [pid.id for pid in self.controladores]
        if len(set(ids)) != len(ids):
            raise ValueError("Os IDs dos controladores devem ser únicos.")
        return self

class PIDRanking(BaseModel):
    id: int
    score: float
    status: str

class PIDMetricas(BaseModel):
    id: int
    IAE: float
    ISE: float
    ITAE: float
    ITSE: float
    Overshoot: float
    Tempo_Acomodacao: float
    Tempo_Subida: float
    Erro_Regime: float
    Var_Saida: float
    Var_Controle: float
    Cruzamentos_SP: float
    Esforco_Maximo: float
    PV_Max: float
    PV_Min: float
    MV_Max: float
    MV_Min: float

class AvaliacaoResponse(BaseModel):
    ranking: List[PIDRanking]
    metricas: List[PIDMetricas]