import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.optimizer import executar_otimizacao

cenarios = [
    {"nome": "Poliuretano (PU)", "k_isolante": 0.024, "custo_m3": 850.0},
    {"nome": "EPS Alta Densidade", "k_isolante": 0.035, "custo_m3": 420.0},
    {"nome": "Lã de Rocha", "k_isolante": 0.040, "custo_m3": 680.0},
]

base_params = {
    "area_m2": 500.0, "delta_t": 12.0, "horas_ano": 4380.0,
    "tarifa_kwh": 0.88, "cop": 3.2, "r_paredes": 0.45,
    "taxa_juros": 0.10, "vida_util": 15, "x_max": 0.30
}

print("=== EXPERIMENTO COMPARATIVO SYMPY: ESPESSURA ÓTIMA DE ISOLAMENTO ===\n")
for c in cenarios:
    p = {**base_params, "k_isolante": c["k_isolante"], "custo_m3": c["custo_m3"]}
    res = executar_otimizacao(p)
    print(f"Material: {c['nome']}")
    print(f"  -> Espessura Ótima (x*): {res['x_otimo_cm']} cm")
    print(f"  -> Custo Total Ótimo: R$ {res['custo_total_otimo_anual']}/ano")
    print(f"  -> Economia Líquida: R$ {res['economia_anual']}/ano | Payback: {res['payback_anos']} anos")
    print(f"  -> Teste 2ª Derivada C''(x*): {res['segunda_derivada_val']} (> 0: Mínimo Global)\n")