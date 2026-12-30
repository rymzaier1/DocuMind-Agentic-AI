
from ddgs import DDGS
from langchain_core.tools import tool


@tool
def search_web(query: str) -> str:
    """
    Recherche des informations récentes sur Internet.
    Privilégie les sources scientifiques et officielles
    et conserve les URL pour assurer la traçabilité.
    """

    if not query or not query.strip():
        return "Veuillez fournir une question de recherche."

    try:
        with DDGS() as ddgs:
            results = list(
                ddgs.text(
                    query.strip(),
                    max_results=10
                )
            )

        if not results:
            return "Aucun résultat Web trouvé."

        # Domaines à privilégier pour les recherches scientifiques
        preferred_domains = (
            "arxiv.org",
            "aclanthology.org",
            "openreview.net",
            "ieeexplore.ieee.org",
            "dl.acm.org",
            "nature.com",
            "sciencedirect.com",
            "springer.com",
            "ibm.com",
            "aws.amazon.com"
        )

        def is_relevant(result):
            text = (
                str(result.get("title", "")) + " " +
                str(result.get("body", ""))
            ).lower()

            keywords = [
                word.lower()
                for word in query.split()
                if len(word) > 2
            ]

            return any(word in text for word in keywords)

        relevant_results = [
            result for result in results
            if is_relevant(result)
        ]

        def source_priority(result):
            url = result.get("href", "").lower()
            return 0 if any(
                domain in url for domain in preferred_domains
            ) else 1

        relevant_results.sort(key=source_priority)

        if not relevant_results:
            return (
                "Des résultats ont été trouvés, "
                "mais aucun ne correspond suffisamment "
                "aux termes de la recherche."
            )

        formatted_results = []

        for index, result in enumerate(
            relevant_results[:5], start=1
        ):
            title = result.get("title", "Sans titre")
            body = result.get("body", "Aucune description")
            url = result.get("href", "URL indisponible")

            formatted_results.append(
                f"Résultat {index}\n"
                f"Titre : {title}\n"
                f"Description : {body}\n"
                f"Source : {url}\n"
            )

        return "\n--------------------\n".join(
            formatted_results
        )

    except Exception as error:
        return f"Erreur pendant la recherche Web : {error}"
