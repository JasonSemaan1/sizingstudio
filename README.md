# Sizing Studio

Sizing Studio is a Streamlit-based live requirements impact simulator using a
deterministic fake audience of 50,000 customer records.

## Run the app

```powershell
python -m streamlit run app.py
```

## Run tests

```powershell
python -m pytest -q
```

## Deploy

The app is ready for Streamlit Community Cloud:

1. Push this repository to GitHub.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create an app.
3. Select the GitHub repository and use `app.py` as the entrypoint.
4. Deploy and share the generated `streamlit.app` URL.

No secrets or external data sources are required.
