import sympy as sp
import numpy as np

def executar_otimizacao(params: dict) -> dict:
    # Extração de parâmetros
    area = float(params["area_m2"])
    delta_t = float(params["delta_t"])
    horas_ano = float(params["horas_ano"])
    tarifa_kwh = float(params["tarifa_kwh"])
    cop = float(params["cop"])
    r_paredes = float(params["r_paredes"])
    k_isolante = float(params["k_isolante"])
    custo_m3 = float(params["custo_m3"])
    taxa_juros = float(params["taxa_juros"])
    vida_util = int(params["vida_util"])
    x_max = float(params.get("x_max", 0.30))

    # 1. Definição Simbólica no SymPy
    x = sp.Symbol('x', real=True, positive=True)
    A_s, B_s, R_s, k_s = sp.symbols('A B R_paredes k', real=True, positive=True)

    # Função Objetivo por m²: C_total(x) = A / (R_paredes + x/k) + B * x
    C_sym = A_s / (R_s + x / k_s) + B_s * x

    # Primeira e Segunda Derivadas
    d1_sym = sp.simplify(sp.diff(C_sym, x))
    d2_sym = sp.simplify(sp.diff(C_sym, x, 2))

    # 2. Cálculo dos Coeficientes Físico-Econômicos A e B
    A_val = (delta_t * horas_ano * tarifa_kwh) / (1000.0 * cop)
    crf = (taxa_juros * (1 + taxa_juros) ** vida_util) / (((1 + taxa_juros) ** vida_util) - 1)
    B_val = custo_m3 * crf

    # 3. Substituição numérica nas expressões simbólicas
    subs_map = {A_s: A_val, B_s: B_val, R_s: r_paredes, k_s: k_isolante}
    C_num = C_sym.subs(subs_map)
    d1_num = d1_sym.subs(subs_map)
    d2_num = d2_sym.subs(subs_map)

    # 4. Resolução de C'(x) = 0 via SymPy
    solucoes = sp.solve(sp.Eq(d1_num, 0), x)
    raizes_reais_pos = [float(s) for s in solucoes if s.is_real and float(s) > 0]

    # 5. Análise de Domínio e Fronteira
    if not raizes_reais_pos:
        x_otimo = 0.0
        d2_val = float(d2_num.subs(x, 0.001))
        regra_decisao = (
            "A raiz analítica da primeira derivada é menor ou igual a zero (x* <= 0). "
            "Isso indica que a resistência térmica atual da parede já é economicamente suficiente "
            "para o custo energético informado."
        )
    else:
        x_critico = raizes_reais_pos[0]
        d2_val = float(d2_num.subs(x, x_critico))
        if x_critico > x_max:
            x_otimo = x_max
            regra_decisao = (
                f"O ponto crítico irrestrito ({x_critico*100:.2f} cm) ultrapassa o limite físico máximo "
                f"estabelecido ({x_max*100:.2f} cm). Pela monotonicidade decrescente no intervalo (0, x_max], "
                f"a solução ótima recomendada é a fronteira x = {x_max*100:.2f} cm."
            )
        else:
            x_otimo = x_critico
            regra_decisao = (
                f"O ponto crítico interior x* = {x_critico*100:.2f} cm pertence ao domínio (0, {x_max*100:.2f} cm] "
                f"e satisfaz o critério da segunda derivada C''(x*) = {d2_val:.2f} > 0, "
                "garantindo tratar-se de um ponto de mínimo global estrito."
            )

    # 6. Métricas Financeiras Totais (multiplicadas pela área)
    custo_energia_0 = float((A_val / r_paredes) * area)
    custo_energia_otimo = float((A_val / (r_paredes + (x_otimo / k_isolante))) * area)
    custo_material_anual = float((B_val * x_otimo) * area)
    
    custo_total_0 = custo_energia_0
    custo_total_otimo = custo_energia_otimo + custo_material_anual
    economia_anual = custo_total_0 - custo_total_otimo
    
    investimento_inicial = custo_m3 * x_otimo * area
    economia_operacional_bruta = custo_energia_0 - custo_energia_otimo
    payback = (investimento_inicial / economia_operacional_bruta) if economia_operacional_bruta > 0 else 0.0

    # 7. Análise de Sensibilidade (+20% na tarifa de energia)
    A_sens = A_val * 1.20
    d1_sens = d1_sym.subs({A_s: A_sens, B_s: B_val, R_s: r_paredes, k_s: k_isolante})
    sol_sens = [float(s) for s in sp.solve(sp.Eq(d1_sens, 0), x) if s.is_real and float(s) > 0]
    x_sens_cm = min(sol_sens[0], x_max) * 100 if sol_sens else 0.0

    # 8. Geração de pontos para o gráfico (de 0 até x_max)
    limite_plot = max(x_max, x_otimo * 1.5, 0.15)
    eixo_x = np.linspace(0.0, limite_plot, 60)
    curva_energia = [round(float((A_val / (r_paredes + xi / k_isolante)) * area), 2) for xi in eixo_x]
    curva_material = [round(float((B_val * xi) * area), 2) for xi in eixo_x]
    curva_total = [round(e + m, 2) for e, m in zip(curva_energia, curva_material)]

    return {
        "x_otimo_m": round(x_otimo, 4),
        "x_otimo_cm": round(x_otimo * 100, 2),
        "custo_total_otimo_anual": round(custo_total_otimo, 2),
        "custo_sem_isolamento_anual": round(custo_total_0, 2),
        "economia_anual": round(economia_anual, 2),
        "investimento_inicial": round(investimento_inicial, 2),
        "payback_anos": round(payback, 2),
        "coeficiente_A": round(A_val, 4),
        "coeficiente_B": round(B_val, 4),
        "segunda_derivada_val": round(d2_val, 2),
        "regra_decisao": regra_decisao,
        "sensibilidade": {
            "cenario": "Aumento de 20% na tarifa de energia elétrica",
            "nova_espessura_cm": round(x_sens_cm, 2),
            "variacao_cm": round(x_sens_cm - (x_otimo * 100), 2)
        },
        "latex": {
            "funcao_objetivo": sp.latex(C_sym),
            "primeira_derivada": sp.latex(d1_sym),
            "segunda_derivada": sp.latex(d2_sym),
            "formula_x_otimo": r"x^* = \sqrt{\frac{A \cdot k}{B}} - k \cdot R_{\text{paredes}}"
        },
        "grafico": {
            "espessuras_cm": [round(xi * 100, 2) for xi in eixo_x],
            "custo_energia": curva_energia,
            "custo_material": curva_material,
            "custo_total": curva_total
        }
    }