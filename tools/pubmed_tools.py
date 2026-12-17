
import requests
import xml.etree.ElementTree as ET

BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


def search_pubmed(query, max_results=5):
    """
    Search PubMed and return matching paper IDs.
    """

    url = BASE_URL + "esearch.fcgi"

    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()

    paper_ids = data.get("esearchresult", {}).get("idlist", [])

    return paper_ids


def fetch_paper_details(paper_ids):
    """
    Retrieve research paper details and abstracts.
    """

    if not paper_ids:
        return []

    url = BASE_URL + "efetch.fcgi"

    params = {
        "db": "pubmed",
        "id": ",".join(paper_ids),
        "retmode": "xml"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    root = ET.fromstring(response.content)

    papers = []

    for article in root.findall(".//PubmedArticle"):

        pmid = article.findtext(".//PMID", default="")

        title = article.findtext(
            ".//ArticleTitle",
            default="No title available"
        )

        journal = article.findtext(
            ".//Journal/Title",
            default="Unknown journal"
        )

        year = article.findtext(
            ".//PubDate/Year",
            default="Unknown"
        )

        abstract_parts = []

        for section in article.findall(".//Abstract/AbstractText"):

            label = section.attrib.get("Label", "")
            text = "".join(section.itertext()).strip()

            if text:
                if label:
                    abstract_parts.append(f"{label}: {text}")
                else:
                    abstract_parts.append(text)

        abstract = "\n".join(abstract_parts)

        doi = ""

        for identifier in article.findall(".//ArticleId"):

            if identifier.attrib.get("IdType") == "doi":
                doi = identifier.text or ""
                break

        papers.append({
            "pmid": pmid,
            "title": title,
            "journal": journal,
            "year": year,
            "doi": doi,
            "abstract": abstract
        })

    return papers
