# DocuMind Agentic AI

## 1. Présentation

DocuMind Agentic AI est un assistant intelligent capable de répondre aux questions en utilisant trois sources d'information :

- **Documents PDF** : recherche sémantique avec RAG.
- **Base de données SQL** : recherche dynamique dans une base SQLite.
- **Web Search** : recherche d'informations externes sur Internet.

Le système utilise un agent intelligent qui choisit les outils adaptés à la question et peut combiner plusieurs sources.

## 2. Architecture

Le projet utilise une architecture à agent unique avec trois outils :

1. `search_documents` : recherche dans les documents PDF.
2. `search_sql_database` : interrogation de la base SQLite.
3. `search_web` : recherche sur Internet.

L'agent utilise LangChain et LangGraph pour orchestrer les outils et conserver le contexte conversationnel.

## 3. Technologies utilisées

- Python 3.10
- Streamlit
- LangChain
- LangGraph
- Ollama
- Qwen 2.5
- Llama 3.1
- PyMuPDF
- Sentence Transformers
- ChromaDB
- SQLite
- DDGS

## 4. Installation

Cloner le projet :

```bash
git clone https://github.com/rymzaier1/ProjetPrompt.git
cd ProjetPrompt
```

Créer un environnement virtuel :

```bash
python -m venv venv
```

Activer l'environnement sous Windows :

```powershell
.\venv\Scripts\Activate.ps1
```

Installer les dépendances :

```bash
pip install -r requirements.txt
pip install langchain langgraph langchain-ollama langchain-community ddgs
```

Installer et démarrer Ollama, puis télécharger les modèles nécessaires :

```bash
ollama pull llama3.1:8b
ollama pull qwen2.5:1.5b
```

## 5. Base de données

La base SQLite est située dans :

`database/sql/documind.db`

Pour initialiser la base :

```bash
python -m src.database.init_db
```

## 6. Lancement

Démarrer l'application :

```bash
streamlit run app.py
```

Ouvrir ensuite l'adresse locale affichée par Streamlit.

## 7. Fonctionnalités

- Recherche documentaire avec RAG.
- Génération dynamique de requêtes SQL.
- Recherche Web.
- Sélection automatique des outils.
- Combinaison de plusieurs sources.
- Mémoire conversationnelle par session.
- Vérification des réponses.
- Affichage des outils utilisés et des résultats récupérés.

## 8. Tests et évaluation

Les tests doivent couvrir :

- Chaque outil séparément.
- Les combinaisons PDF + SQL, PDF + Web et SQL + Web.
- L'utilisation des trois sources.
- Les questions sans réponse disponible.
- La mémoire conversationnelle.
- La comparaison entre RAG classique et Agentic RAG.

Les résultats mesurés et les limites doivent être présentés dans le rapport final.

## 9. Auteur

Projet académique : DocuMind Agentic AI.