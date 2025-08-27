from db import get_connection

def create_tables():
    conn = get_connection()
    if conn is None:
        print("Não foi possível conectar ao banco.")
        return
    
    cursor = conn.cursor()

    tables = {}

    tables['institution'] = """
    CREATE TABLE IF NOT EXISTS institution (
        institution_id VARCHAR(50) PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        country_code VARCHAR(10)
    ) ENGINE=InnoDB;
    """

    tables['works'] = """
    CREATE TABLE IF NOT EXISTS works (
        work_id VARCHAR(50) PRIMARY KEY,
        title TEXT NOT NULL,
        publication_year INT,
        doi VARCHAR(100),
        type VARCHAR(50),
        openalex_url VARCHAR(255),
        issn VARCHAR(50),
        institution_id VARCHAR(50),
        FOREIGN KEY (institution_id) REFERENCES institution(institution_id)
    ) ENGINE=InnoDB;
    """

    tables['authors'] = """
    CREATE TABLE IF NOT EXISTS authors (
        author_id VARCHAR(50) PRIMARY KEY,
        display_name VARCHAR(255) NOT NULL,
        orcid VARCHAR(50)
    ) ENGINE=InnoDB;
    """

    tables['works_authors'] = """
    CREATE TABLE IF NOT EXISTS works_authors (
        work_id VARCHAR(50),
        author_id VARCHAR(50),
        position INT,
        PRIMARY KEY (work_id, author_id),
        FOREIGN KEY (work_id) REFERENCES works(work_id),
        FOREIGN KEY (author_id) REFERENCES authors(author_id)
    ) ENGINE=InnoDB;
    """

    tables['concepts'] = """
    CREATE TABLE IF NOT EXISTS concepts (
        concept_id VARCHAR(50) PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        level INT
    ) ENGINE=InnoDB;
    """

    tables['works_concepts'] = """
    CREATE TABLE IF NOT EXISTS works_concepts (
        work_id VARCHAR(50),
        concept_id VARCHAR(50),
        score FLOAT,
        PRIMARY KEY (work_id, concept_id),
        FOREIGN KEY (work_id) REFERENCES works(work_id),
        FOREIGN KEY (concept_id) REFERENCES concepts(concept_id)
    ) ENGINE=InnoDB;
    """

    for name, ddl in tables.items():
        try:
            cursor.execute(ddl)
            print(f"Tabela '{name}' criada com sucesso!")
        except Exception as e:
            print(f"Erro ao criar tabela {name}: {e}")

    cursor.close()
    conn.close()
    print("Conexão encerrada.")

if __name__ == "__main__":
    create_tables()
