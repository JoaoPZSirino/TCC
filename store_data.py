from db import get_connection
import json

def store_work(cursor, work):
    # Insere ou ignora dados duplicados usando INSERT IGNORE
    venue = work.get('host_venue', {})
    cursor.execute("""
        INSERT IGNORE INTO Venues (venue_id, name, issn, publisher, wos_indexer)
        VALUES (%s, %s, %s, %s, NULL)
    """, (
        venue.get('id'),
        venue.get('display_name'),
        venue.get('issn_l'),
        venue.get('publisher')
    ))

    cursor.execute("""
        INSERT IGNORE INTO Works (work_id, title, publication_year, venue_id)
        VALUES (%s, %s, %s, %s)
    """, (
        work.get('id'),
        work.get('display_name'),
        work.get('publication_year'),
        venue.get('id')
    ))

    # Inserir autores e relacionamentos
    authorships = work.get('authorships', [])
    for auth in authorships:
        author = auth.get('author', {})
        institutions = auth.get('institutions', [])
        institution_id = institutions[0]['id'] if institutions else None

        cursor.execute("""
            INSERT IGNORE INTO Authors (author_id, name, gender, institution_id)
            VALUES (%s, %s, NULL, %s)
        """, (
            author.get('id'),
            author.get('display_name'),
            institution_id
        ))

        cursor.execute("""
            INSERT IGNORE INTO Work_Authors (work_id, author_id)
            VALUES (%s, %s)
        """, (
            work.get('id'),
            author.get('id')
        ))

def store_works(works):
    conn = get_connection()
    cursor = conn.cursor()
    
    for work in works:
        store_work(cursor, work)
    
    conn.commit()
    cursor.close()
    conn.close()
    print("Dados armazenados com sucesso.")

# Exemplo de execução
if __name__ == "__main__":
    # Exemplo: carregar dados de um arquivo JSON gerado pela fetch_openalex.py
    with open("works.json", "r", encoding="utf-8") as f:
        works = json.load(f)
    
    store_works(works)
