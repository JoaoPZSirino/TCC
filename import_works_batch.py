import json
from db import get_connection

BATCH_SIZE = 1000

def import_works_batch(json_file):
    try:
        with open(json_file, "r", encoding="utf-8") as f:
            works = json.load(f)
    except FileNotFoundError:
        print(f"Erro: Arquivo '{json_file}' não encontrado.")
        return
    except json.JSONDecodeError:
        print(f"Erro: Não foi possível decodificar o JSON do arquivo '{json_file}'.")
        return

    conn = get_connection()
    if conn is None:
        return

    cursor = conn.cursor()

    institutions_data = {}
    works_data = []
    authors_data = {}
    works_authors_data = []
    concepts_data = {}
    works_concepts_data = []

    for work in works:
        try:
            # Dados da Instituição
            institution_id = None
            institutions_list = work.get("institutions", [])
            if institutions_list:
                inst = institutions_list[0]
                institution_id = inst.get("id")
                if institution_id:
                    inst_name = inst.get("display_name", "")
                    country_code = inst.get("country_code", "")
                    institutions_data[institution_id] = (institution_id, inst_name, country_code)

            # Dados do Trabalho
            work_id = work.get("id", "")
            title = work.get("title") or ""
            publication_year = work.get("publication_year", 0)
            doi = work.get("doi", "")
            work_type = work.get("type", "")
            openalex_url = work.get("id", "")

            # Tratamento de ISSN
            issn = ""
            primary_location = work.get("primary_location")
            if primary_location:
                source = primary_location.get("source")
                if source:
                    issn_list = source.get("issn")
                    if isinstance(issn_list, list) and len(issn_list) > 0:
                        issn = issn_list[0]

            # Removi os prints de depuração para limpar o código final
            works_data.append((work_id, title, publication_year, doi, work_type, openalex_url, issn, institution_id))

            # Dados dos Autores e afiliações
            for position, auth in enumerate(work.get("authorships", []), start=1):
                author = auth.get("author", {})
                author_id = author.get("id", "")
                if author_id:
                    display_name = author.get("display_name", "")
                    orcid = author.get("orcid", "")
                    authors_data[author_id] = (author_id, display_name, orcid)
                    works_authors_data.append((work_id, author_id, position))

            # Dados dos Conceitos
            for concept in work.get("concepts", []):
                concept_id = concept.get("id", "")
                if concept_id:
                    name = concept.get("display_name", "")
                    level = concept.get("level", 0)
                    score = concept.get("score", 0.0)
                    concepts_data[concept_id] = (concept_id, name, level)
                    works_concepts_data.append((work_id, concept_id, score))

        except Exception as e:
            print(f"Erro ao processar um trabalho. Ignorando e continuando: {e}")
            continue

    # --- 2. Inserção em Lote ---
    def batch_insert(data_list, query):
        if not data_list:
            return
        
        if isinstance(data_list, dict):
            data_list = list(data_list.values())

        for i in range(0, len(data_list), BATCH_SIZE):
            batch = data_list[i:i + BATCH_SIZE]
            try:
                cursor.executemany(query, batch)
                conn.commit()
            except Exception as e:
                print(f"Erro no lote {i}-{i+len(batch)}: {e}")
                conn.rollback()

    # --- 3. Execução das inserções ---

    # Query para a tabela 'works' que ATUALIZA em caso de conflito de chave primária
    works_insert_query = """
        INSERT INTO works (work_id, title, publication_year, doi, type, openalex_url, issn, institution_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            title = VALUES(title),
            publication_year = VALUES(publication_year),
            doi = VALUES(doi),
            type = VALUES(type),
            openalex_url = VALUES(openalex_url),
            issn = VALUES(issn),
            institution_id = VALUES(institution_id)
    """

    # Execução das inserções em lote para cada tabela
    batch_insert(institutions_data, "INSERT IGNORE INTO institution (institution_id, name, country_code) VALUES (%s, %s, %s)")
    batch_insert(works_data, works_insert_query) # <-- ALTERAÇÃO APLICADA AQUI
    batch_insert(authors_data, "INSERT IGNORE INTO authors (author_id, display_name, orcid) VALUES (%s, %s, %s)")
    batch_insert(works_authors_data, "INSERT IGNORE INTO works_authors (work_id, author_id, position) VALUES (%s, %s, %s)")
    batch_insert(concepts_data, "INSERT IGNORE INTO concepts (concept_id, name, level) VALUES (%s, %s, %s)")
    batch_insert(works_concepts_data, "INSERT IGNORE INTO works_concepts (work_id, concept_id, score) VALUES (%s, %s, %s)")

    cursor.close()
    conn.close()
    print(f"{len(works)} trabalhos processados com sucesso!")

if __name__ == "__main__":
    import_works_batch("works.json")