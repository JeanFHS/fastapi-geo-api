import httpx
from typing import List, Dict, Any, Optional
from collections import deque
from models import CountryExternal

client = httpx.AsyncClient(base_url="https://restcountries.com/v3.1", timeout=10.0)

countries_cache: Dict[str, CountryExternal] = {}
all_countries_list: Optional[List[CountryExternal]] = None

async def fetch_all_countries():
    """Obtiene y cachea todos los países al iniciar el servidor."""
    global all_countries_list, countries_cache
    if all_countries_list:
        return all_countries_list

    print("Cargando datos de países desde la API externa (REST Countries)...")
    try:
        response = await client.get("/all?fields=cca3,name,capital,population,borders,region,languages")
        response.raise_for_status()
        data = response.json()
        
        countries_data = [CountryExternal(**item) for item in data]
        all_countries_list = countries_data
        
        countries_cache = {country.cca3: country for country in countries_data} 
        print(f"¡Datos de {len(countries_data)} países cargados y listos!")
        return countries_data
    except httpx.HTTPError as e:
        print(f"¡Oops! Error al obtener datos iniciales: {e}")
        raise RuntimeError("No se pudieron cargar los datos de la API externa. ¿Está la red activa?")

async def get_country_by_code(code: str) -> Optional[CountryExternal]:
    """Busca un país en el caché por su código (CCA3)."""
    if not countries_cache:
        await fetch_all_countries()
    
    return countries_cache.get(code.upper())

async def get_all_countries() -> List[CountryExternal]:
    """Devuelve la lista completa de países desde el caché."""
    if not all_countries_list:
        await fetch_all_countries()
    return all_countries_list

async def find_shortest_route(from_code: str, to_code: str, all_countries: List[CountryExternal]) -> Optional[List[str]]:
    """Encuentra la ruta terrestre más corta entre dos países usando BFS."""
    
    from_code = from_code.upper()
    to_code = to_code.upper()
    
    if from_code == to_code:
        return [from_code]
    
    
    adjacency_list: Dict[str, List[str]] = {c.cca3: c.borders for c in all_countries if c.borders}
    
    
    queue = deque([from_code])       
    visited = {from_code}            
    parent_map = {from_code: None}   

    
    while queue:
        current_code = queue.popleft()
        
        
        for neighbor_code in adjacency_list.get(current_code, []):
            if neighbor_code not in visited:
                visited.add(neighbor_code)
                parent_map[neighbor_code] = current_code
                if neighbor_code == to_code:
                    path = []
                    at = to_code
                    while at is not None:
                        path.append(at)
                        at = parent_map.get(at)
                    return path[::-1] 
                
                queue.append(neighbor_code)
    return None 
init_cache = fetch_all_countries