"""Testes de indicadores, ranking e validação sem simulações dependentes de control."""
import unittest
import numpy as np
from metrics.temporal_indices import calcular_indices_temporais
from metrics.ranking import avaliar_ranking
from api.schemas import PlantaFisica, LimitesOperacionais, AvaliacaoRequest


# Testes dos índices, incluindo subida não atingida e degrau negativo.
class TesteIndicadores(unittest.TestCase):
    def test_subida_atingida(self):
        t = np.arange(5., dtype=float)
        y = np.array([0., .2, .5, .9, 1.])
        o = calcular_indices_temporais(y, 0., 1., 1.-y, t, .02,
                                       retornar_acomodacao=True, retornar_subida=True)
        self.assertTrue(o[-1])
        self.assertEqual(o[2], 2.)

    def test_subida_nao_atingida(self):
        t = np.arange(5., dtype=float)
        y = np.array([0., .1, .2, .3, .4])
        o = calcular_indices_temporais(y, 0., 1., 1.-y, t, .02,
                                       retornar_acomodacao=True, retornar_subida=True)
        self.assertFalse(o[-1])
        self.assertEqual(o[2], 5.)  # Penalidade convencionada: janela + Ts

    def test_degrau_negativo(self):
        t = np.arange(5., dtype=float)
        y = np.array([1., .8, .5, .1, 0.])
        o = calcular_indices_temporais(y, 1., 0., -y, t, .02,
                                       retornar_subida=True)
        self.assertTrue(o[-1])
        self.assertEqual(o[2], 3.)


# Testes da normalização, do Score e dos bloqueios.
class TesteRanking(unittest.TestCase):
    def setUp(self):
        self.pids = [dict(id=i, Kp=1., Ki=0., Kd=0.) for i in (1, 2, 3)]
        self.ind = [dict(IAE=x, Overshoot_Seguranca=0, Esforco_Maximo=0,
                         PV_Max=.6, PV_Min=.4, MV_Max=.2, MV_Min=-.2)
                    for x in (20., 30., 40.)]

    def ranking(self):
        return avaliar_ranking(self.pids, self.ind, {'IAE': 1.0}, 15., 1.,
                               [0., 1.], [-1., 1.])

    def test_ranking(self):
        ranking, norm = self.ranking()
        self.assertEqual([x['id'] for x in ranking], [1, 2, 3])
        self.assertEqual([v['IAE'] for v in norm], [0, .5, 1.])

    def test_bloqueio_priorizado(self):
        self.ind[0]['Overshoot_Seguranca'] = 25
        ranking, norm = self.ranking()
        self.assertEqual(ranking[-1]['id'], 1)
        self.assertEqual(ranking[-1]['status'], 'Bloq. (Overshoot)')
        self.assertEqual(norm[0]['IAE'], 1.)

    def test_um_aprovado(self):
        self.ind[1]['PV_Max'] = self.ind[2]['PV_Max'] = 2.
        ranking, _ = self.ranking()
        self.assertEqual(ranking[0]['score'], 0.)

    def test_ids_duplicados(self):
        self.pids[1]['id'] = 1
        with self.assertRaises(ValueError): self.ranking()


# Testes para impedir parâmetros inválidos na API.
class TesteAPISchemas(unittest.TestCase):
    def test_tempo_negativo(self):
        with self.assertRaises(ValueError):
            PlantaFisica(tipo_planta=1, K=2., tau=-2., T=0., SP=0., MV0=0.)

    def test_limites_invertidos(self):
        with self.assertRaises(ValueError):
            LimitesOperacionais(f_op_min=2, f_op_max=1, l_sp_min=0, l_sp_max=1,
                l_mv_min=0, l_mv_max=1, limite_overshoot=10, limite_esforco=10)


if __name__ == '__main__':
    unittest.main()
