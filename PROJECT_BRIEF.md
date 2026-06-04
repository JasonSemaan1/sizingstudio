# Sizing Studio MVP

Sizing Studio is a Streamlit-based Live Requirements Impact Simulator.

Goal:
Allow users to change business eligibility requirements and immediately see the impact on a fake customer audience.

MVP features:
- Generate fake customer dataset
- Show editable requirements in the sidebar
- Apply rules to the dataset
- Show eligible audience count
- Show before/after impact
- Show rule waterfall
- Generate SQL-like WHERE clause
- Show event log whenever requirements change

Stack:
- Python
- Streamlit
- Pandas
- Plotly optional

Non-goals for MVP:
- No login
- No real customer data
- No Kafka
- No React
- No cloud deployment
- No production security model
- No AI integration yet

Code style:
- Keep code simple and readable
- Separate rules logic from Streamlit UI
- Add tests for rule evaluation
- Avoid over-engineering
