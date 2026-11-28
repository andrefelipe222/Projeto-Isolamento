# IsolaOpt — Otimização Econômica de Espessura de Isolamento Térmico

Sistema Full Stack de apoio à decisão para **Engenharia Térmica e Construção Sustentável**. A aplicação utiliza **Cálculo Diferencial Simbólico (SymPy)** para determinar a espessura ótima ($x^*$) de materiais isolantes (Poliuretano, EPS ou Lã de Rocha) em edificações climatizadas, equilibrando o investimento inicial (CAPEX) e o gasto contínuo com refrigeração (OPEX).

---

## 📋 Funcionalidades Principais

* **Otimização Matemática via SymPy:** Dedução simbólica da primeira derivada ($C'_{\text{total}}(x) = 0$) e verificação formal do critério da segunda derivada ($C''_{\text{total}}(x^*) > 0$) para garantia de mínimo global.
* **Análise de Domínio e Fronteira:** Tratamento automático de restrições físicas construtivas $x \in (0, x_{\max}]$.
* **Auditoria Transparente ("Como a solução foi escolhida"):** Exibição passo a passo das equações em LaTeX, classificação do ponto crítico e análise de sensibilidade tarifária (+20% no custo do kWh).
* **Visualização Interativa:** Gráfico dinâmico (Chart.js) ilustrando o *trade-off* entre o custo energético decrescente, o custo do isolante crescente e a curva de custo total.
* **Persistência e Portabilidade:** Armazenamento automático em banco relacional (**SQLite**) com suporte a **importação (JSON)** e **exportação (CSV)**.

---

## 🛠️ Arquitetura e Tecnologias

* **Back-end:** Python 3.10+, FastAPI, SymPy, SQLAlchemy, Pydantic, Uvicorn.
* **Banco de Dados:** SQLite (`isolamento.db`).
* **Front-end:** HTML5, Tailwind CSS, Chart.js, MathJax (renderização LaTeX).

### Estrutura do Projeto

```text
otimizacao-isolamento-termico/
├── backend/
│   ├── main.py              # API REST, validação Pydantic, logs e rotas de import/export
│   ├── optimizer.py         # Motor simbólico SymPy e análise de sensibilidade
│   └── database.py          # Conexão SQLite e modelo ORM (tabela 'simulacoes')
├── frontend/
│   └── index.html           # Dashboard interativo e seção de auditoria matemática
├── experimentos/
│   └── reproducao_sympy.py  # Script CLI para reprodução dos experimentos científicos
├── requirements.txt         # Dependências do projeto
└── README.md                # Documentação oficial

Comandos para rodar o projeto localmente:
 pip install -r requirements.txt

Inicie o servidor Full Stack (Front-end + API + SQLite):
 uvicorn backend.main:app --reload

Acesse no navegador:
 [http://127.0.0.1:8000](http://127.0.0.1:8000)

documentação automática Swagger da API em:
 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Para rodar os experimentos simbólicos no terminal:
 python experimentos/reproducao_sympy.py