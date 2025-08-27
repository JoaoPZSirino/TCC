import requests
import json

def fetch_all_works(institution_id, start_year=2019, end_year=2022):
    """
    Busca todos os trabalhos de uma instituição no OpenAlex no período especificado.
    """
    works = []
    cursor = "*"
    
    while cursor:
        url = "https://api.openalex.org/works"
        params = {
            "filter": f"institutions.id:{institution_id},publication_year:{start_year}-{end_year}",
            "per_page": 200,
            "cursor": cursor
        }
        response = requests.get(url, params=params)
        if response.status_code != 200:
            print("Erro na API:", response.status_code, response.text)
            break
        
        data = response.json()
        works.extend(data.get("results", []))
        cursor = data.get("meta", {}).get("next_cursor")  # Próxima página
    
    return works

def save_works_to_json(works, filename="works.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(works, f, ensure_ascii=False, indent=2)
    print(f"{len(works)} trabalhos salvos em {filename}")

# Exemplo de uso 
if __name__ == "__main__":
    institution_id = "I123443094"  # substitua pelo ID real
    all_works = fetch_all_works(institution_id, start_year=2019, end_year=2022)
    save_works_to_json(all_works, "works.json")
