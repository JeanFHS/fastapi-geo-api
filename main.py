from fastapi import FastAPI, HTTPException, Query
from typing import List, Dict, Any
from countries_api_service import (
    fetch_all_countries, 
    get_country_by_code, 
    get_all_countries, 
    find_shortest_route
)
from models import (
    NeighborAnalysis, NeighborCountryDetail, RouteResponse, RegionalStats, 
    CountrySearchQuery, AdvancedSearchResult, SearchResultCountry
)
import math

app = FastAPI(title="API de Análisis Geográfico")

@app.on_event("startup")
async def startup_event():
    try:
        await fetch_all_countries() 
    except Exception as e:
        print(f"ERROR FATAL: Fallo al cargar el caché inicial: {e}")

@app.get("/countries/{code}/neighbors", response_model=NeighborAnalysis)
async def analyze_neighbors(code: str):
    country = await get_country_by_code(code)
    if not country:
        raise HTTPException(status_code=404, detail=f"País con código '{code}' no encontrado.")
    
    all_countries = await get_all_countries()
    country_map = {c.cca3: c for c in all_countries}
    
    neighbor_codes = country.borders
    neighbors_data: List[NeighborCountryDetail] = []
    total_population = country.population
    common_language_neighbors: List[str] = []
    
    official_languages = set(country.languages.values()) if country.languages else set()
    
    for neighbor_code in neighbor_codes:
        neighbor = country_map.get(neighbor_code)
        if neighbor:
            neighbors_data.append(NeighborCountryDetail(
                name=neighbor.name['common'],
                capital=neighbor.capital,
                population=neighbor.population
            ))
            total_population += neighbor.population
            
            neighbor_languages = set(neighbor.languages.values()) if neighbor.languages else set()
            if official_languages.intersection(neighbor_languages):
                common_language_neighbors.append(neighbor.name['common'])
                
    return NeighborAnalysis(
        neighbors=neighbors_data,
        total_border_population=total_population,
        common_language_neighbors=common_language_neighbors
    )

@app.get("/route", response_model=RouteResponse)
async def get_shortest_route(from_code: str = Query(..., min_length=3, max_length=3), 
                             to_code: str = Query(..., min_length=3, max_length=3)):
    
    all_countries = await get_all_countries()
    
    if not await get_country_by_code(from_code):
        raise HTTPException(status_code=404, detail=f"País de origen '{from_code}' no encontrado.")
    if not await get_country_by_code(to_code):
        raise HTTPException(status_code=404, detail=f"País de destino '{to_code}' no encontrado.")
    
    shortest_path = await find_shortest_route(from_code, to_code, all_countries)
    
    if shortest_path:
        return RouteResponse(
            connection_exists=True,
            shortest_path=shortest_path
        )
    else:
        return RouteResponse(
            connection_exists=False,
            shortest_path=[]
        )

@app.get("/regions/{region}/stats", response_model=RegionalStats)
async def get_regional_stats(region: str):
    all_countries = await get_all_countries()
    
    region_lower = region.lower()
    region_countries = [c for c in all_countries if c.region.lower() == region_lower]
    
    if not region_countries:
        raise HTTPException(status_code=404, detail=f"Región '{region}' no encontrada o sin países.")
    
    total_countries = len(region_countries)
    
    total_population = sum(c.population for c in region_countries)
    average_population = total_population / total_countries if total_countries > 0 else 0
    
    unique_languages = set()
    for c in region_countries:
        if c.languages:
            unique_languages.update(c.languages.values())
    total_unique_languages = len(unique_languages)
    
    sorted_by_pop = sorted(
        region_countries, 
        key=lambda c: c.population, 
        reverse=True
    )
    top_5 = [
        {"name": c.name['common'], "population": c.population} 
        for c in sorted_by_pop[:5]
    ]
    
    return RegionalStats(
        total_countries=total_countries,
        total_population=total_population,
        average_population=round(average_population),
        total_unique_languages=total_unique_languages,
        top_5_by_population=top_5
    )

@app.post("/countries/search", response_model=AdvancedSearchResult)
async def advanced_search(query: CountrySearchQuery):
    all_countries = await get_all_countries()
    filtered_countries = all_countries
    
    if query.minPopulation is not None:
        filtered_countries = [
            c for c in filtered_countries 
            if c.population >= query.minPopulation
        ]

    if query.maxPopulation is not None:
        filtered_countries = [
            c for c in filtered_countries 
            if c.population <= query.maxPopulation
        ]

    if query.region:
        region_lower = query.region.lower()
        filtered_countries = [
            c for c in filtered_countries 
            if c.region.lower() == region_lower
        ]

    if query.languages:
        required_languages_lower = {lang.lower() for lang in query.languages}
        
        def has_at_least_one_language(country):
            if not country.languages:
                return False
            country_languages_lower = {lang.lower() for lang in country.languages.values()}
            return bool(country_languages_lower.intersection(required_languages_lower))
        
        filtered_countries = [c for c in filtered_countries if has_at_least_one_language(c)]

    results = [
        SearchResultCountry(name=c.name['common'], code=c.cca3)
        for c in filtered_countries
    ]
    
    return AdvancedSearchResult(
        total_results=len(results),
        countries=results
    )