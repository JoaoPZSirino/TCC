import json
from db import get_connection

def import_single_work_test(json_file):
    try:
        with open(json_file, "r", encoding="utf-8") as f:
            works = json.load(f)
            if not works:
                print("Arquivo JSON vazio.")
                return
            work = works[0] # Pega o primeiro e único trabalho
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

    try:
        # Extração de dados (semelhante ao seu código)
        work_id = work.get("id", "")
        title = work.get("title", "")
        publication_year = work.get("publication_year", 0)
        doi = work.get("doi", "")
        work_type = work.get("type", "")
        openalex_url = work.get("id", "")
        
        issn = ""
        primary_location = work.get("primary_location")
        if primary_location:
            source = primary_location.get("source")
            if source:
                issn_list = source.get("issn")
                if isinstance(issn_list, list) and len(issn_list) > 0:
                    issn = issn_list[0]

        # --- AQUI VEM A INSERÇÃO DE TESTE ---
        print("Tentando inserir o trabalho de teste...")
        print(f"Work ID: {work_id}")
        print(f"ISSN: {issn}")

        # Insere apenas o trabalho (work)
        # Remova o IGNORE para ver se a inserção falha
        query = "INSERT INTO works (work_id, title, publication_year, doi, type, openalex_url, issn) VALUES (%s, %s, %s, %s, %s, %s, %s)"
        cursor.execute(query, (work_id, title, publication_year, doi, work_type, openalex_url, issn))
        conn.commit()
        
        print("Trabalho de teste inserido com sucesso.")

    except Exception as e:
        print(f"Erro ao inserir o trabalho de teste: {e}")
        conn.rollback()

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    import_single_work_test("test_work.json")