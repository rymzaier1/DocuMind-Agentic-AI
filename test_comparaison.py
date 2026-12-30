
import time
import csv
import uuid

from src.agents.agent import ask_agent

tests = [
    ("PDF", "Explique le RAG à partir de mes documents PDF."),
    ("SQL", "Combien de thèmes sont enregistrés dans la base de données ?"),
    ("WEB", "Trouve des publications récentes sur le Retrieval-Augmented Generation."),
    ("PDF + SQL", "Explique le RAG selon mes PDF et indique combien de thèmes sont enregistrés."),
    ("PDF + WEB", "Explique le RAG selon mes PDF et compare avec les informations récentes du Web."),
    ("SQL + WEB", "Combien de thèmes sont enregistrés et quelles sont les évolutions récentes du RAG ?"),
    ("PDF + SQL + WEB", "Présente le RAG selon mes PDF, indique le nombre de thèmes dans ma base SQL et donne des informations récentes du Web.")
]

results = []

for category, question in tests:
    print("\n" + "=" * 65)
    print("TEST :", category)
    print("QUESTION :", question)

    start = time.time()

    try:
        result = ask_agent(
            question,
            session_id=str(uuid.uuid4())
        )

        duration = round(time.time() - start, 2)

        tools = ", ".join(result.get("tools", []))

        answer = result.get("answer", "")

        print("OUTILS :", tools)
        print("DUREE :", duration, "secondes")
        print("REPONSE :", answer)

        results.append({
            "Test": category,
            "Question": question,
            "Outils": tools,
            "Durée (secondes)": duration,
            "Réponse": answer
        })

    except Exception as error:
        print("ERREUR :", error)

        results.append({
            "Test": category,
            "Question": question,
            "Outils": "Erreur",
            "Durée (secondes)": "",
            "Réponse": str(error)
        })

with open("resultats_agentic.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("\nTESTS TERMINÉS.")
print("Résultats enregistrés dans resultats_agentic.csv")
