# Correções da auditoria técnica

## O que foi alterado

- `metrics/ranking.py`: centraliza os critérios de bloqueio, Min-Max e Score para CLI e API. Controladores bloqueados ficam após os aprovados; score 1.0 continua sendo penalidade convencional. Há tolerância numérica para indicadores quase idênticos.
- `simulation/closed_loop_simulator.py`: rejeita parâmetros inválidos; verifica polos do fechamento linear discreto, remove a regra arbitrária de amplitude `>100`; não transforma janelas parciais em completas; informa `Segmentos_Sem_Subida`; elimina simulações determinísticas repetidas sem informação adicional.
- `metrics/temporal_indices.py`: se não atingir 10% ou 90%, sinaliza `subida_observada=False` e usa penalidade numérica explícita `duração da janela + Ts` para manter o Score finito. Esse valor **não é um tempo de subida medido**, e sua escolha é provisória até decisão metodológica do grupo.
- `models/delay_models.py`: exige atraso múltiplo de Ts, em vez de perder a parte fracionária silenciosamente; não implementa aproximação fracionária.
- `controllers/pid.py`: valida ganhos e Ts e não mascara constante de filtragem não positiva.
- `api/schemas.py`: limites de operação e entradas são validados; pelo menos dois PIDs com IDs únicos.
- `requirements.txt`: registra as bibliotecas usadas pelo projeto.
- `reports/pdf_report.py`: mantém o relatório existente e reconhece o status explícito de instabilidade.
- `tests/test_regressoes.py`: verifica indicadores temporais, ranking e entradas da API.

## Hipóteses e decisões que NÃO foram mudadas

1. Banda de acomodação = tolerância vezes módulo do SP final, não da amplitude do degrau.
2. Saturação da MV é somente verificada após simulação: **não** há saturação física nem anti-windup na dinâmica.
3. A matriz W e o questionário permanecem intactos; AHP/BWM não foram implementados.
4. Não foi introduzido ruído ou Monte Carlo; `num_repeticoes` preserva a interface, mas a execução determinística é feita apenas uma vez.
5. Não foi introduzida aproximação para atrasos fracionários; estes produzem erro claro.
6. O status de estabilidade dos polos representa estabilidade linear da transferência fechada simulada; não substitui comprovação formal de estabilidade interna nem robustez paramétrica.
7. A penalidade por tempo de subida não observado e a tolerância Min-Max constituem escolhas explicitamente marcadas, sujeitas à revisão científica.

## Limite da verificação neste ambiente

O pacote `python-control` não estava disponível e sua instalação falhou por indisponibilidade de rede. Assim, **o estudo G22 não foi reexecutado integralmente nesta versão**. Sintaxe, testes unitários sem `control` e validações foram verificados. Executar os testes completos e comparar as curvas com a versão original em um PC com dependências instaladas antes de usar em resultados científicos.

## Para testar no Windows

```powershell
py -m pip install -r requirements.txt
py -m unittest discover -s tests -p "test_regressoes.py" -v
py run_auto.py
```

Escolha a planta 5 e o conjunto 2 para comparar o caso Wood-Berry G22. As curvas, os indicadores e o ranking devem ser confrontados com a versão anterior e qualquer diferença deve ser registrada.
