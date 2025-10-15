from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional


class CountryExternal(BaseModel):
    
    cca3: str # Código de 3 letras como CHL
    name: Dict[str, Any]
    capital: Optional[List[str]] = None
    population: int
    borders: Optional[List[str]] = Field(default_factory=list) 
    region: str
    languages: Optional[Dict[str, str]] = None # Ej: spa



# Vecinos
class NeighborCountryDetail(BaseModel):
    name: str
    capital: Optional[List[str]] = None
    population: int

class NeighborAnalysis(BaseModel):
    neighbors: List[NeighborCountryDetail]
    total_border_population: int
    common_language_neighbors: List[str]

# Rutas Terrestres
class RouteResponse(BaseModel):
    connection_exists: bool
    shortest_path: List[str]

# Estadísticas Regionales
class RegionalStats(BaseModel):
    total_countries: int
    total_population: int
    average_population: float
    total_unique_languages: int
    top_5_by_population: List[Dict[str, Any]]

# Búsqueda Avanzada
class CountrySearchQuery(BaseModel):
    minPopulation: Optional[int] = None
    maxPopulation: Optional[int] = None
    languages: Optional[List[str]] = None
    region: Optional[str] = None

# Salida de Búsqueda Avanzada
class SearchResultCountry(BaseModel):
    name: str
    code: str

class AdvancedSearchResult(BaseModel):
    total_results: int
    countries: List[SearchResultCountry]