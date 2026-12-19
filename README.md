# MetaSphere Demo 0.2

Démonstrateur Python/Streamlit du noyau MetaSphere : modèles, éléments typés, relations, visualisation de graphe, validation structurelle et import/export JSON.

## Déployer gratuitement sur Streamlit Community Cloud

1. Créez un compte GitHub si nécessaire : https://github.com/
2. Créez un dépôt GitHub nommé `metasphere-demo` (public pour le partage public).
3. Décompressez cette archive et ajoutez **tout le contenu du dossier `metasphere/`** à la racine du dépôt.
4. Sur https://share.streamlit.io/, connectez-vous avec GitHub et autorisez l'accès au dépôt.
5. Cliquez sur **Create app**, choisissez le dépôt, la branche `main` et le fichier `streamlit_app.py`.
6. Dans **Advanced settings**, choisissez Python 3.12 si l'option est proposée, puis cliquez sur **Deploy**.
7. Streamlit fournit une URL publique de type `https://nom-choisi.streamlit.app`.

La documentation officielle : https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app

## Lancer localement

Python 3.10+ recommandé.

```bash
python -m venv .venv
# Windows PowerShell : .venv\Scripts\Activate.ps1
# macOS/Linux : source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Fonctionnalités de la démo

- Noyau universel amorcé avec les primitives de base.
- Modèles à niveaux d'abstraction configurables.
- Éléments, types et relations sémantiques.
- Visualisation du graphe du projet.
- Validation de cohérence structurelle.
- Import et export JSON.

## Important : limites du cloud gratuit

Cette version est un démonstrateur, pas un service de production. Les données de travail sont conservées dans la session Streamlit et **ne bénéficient pas d'une base de données persistante**. Exportez le JSON avant de fermer la session ou de laisser l'application redémarrer. L'application n'intègre ni comptes utilisateurs, ni droits d'accès, ni sauvegardes automatiques, ni collaboration simultanée. Ne déposez pas de données confidentielles.

Streamlit Community Cloud est annoncé gratuit et déploie depuis un dépôt GitHub. Les ressources et limites d'usage peuvent évoluer : consultez les pages officielles avant une diffusion importante.

## Structure

```text
metasphere/
├── streamlit_app.py          # point d'entrée cloud
├── requirements.txt
├── packages.txt
├── .streamlit/config.toml
├── src/metasphere/           # moteur et interface
├── data/demo_project.json
└── tests/
```
