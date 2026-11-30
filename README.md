# Pluto — orientation universitaire tunisienne

Guide complet pas-à-pas : [`docs/GUIDE_PAS_A_PAS.md`](docs/GUIDE_PAS_A_PAS.md)

Version imprimable sur le Bureau : `C:\Users\ASUS\Desktop\Pluto_Guide_Pas_A_Pas.pdf`

## Démarrage rapide

```powershell
cd C:\Users\ASUS\Desktop\pluto-orientation
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn apps.api.main:app --reload --port 8000
```

Dans une seconde fenêtre :

```powershell
cd C:\Users\ASUS\Desktop\pluto-orientation\apps\web
npm run dev
```

Site : http://localhost:3000 — API : http://localhost:8000/health

## Règle d'or

Le code calcule le score et fournit les liens. Pluto explique, mais n'invente ni chiffres ni URLs.
