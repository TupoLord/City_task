from typing import List
from fastapi import APIRouter, HTTPException, Query

from .models import CityCreateRequest, City, NearestCity
from .storage import CityStorage
from .provider import GeoProvider, GeoProviderError
from .distance import sort_cities_by_distance

router = APIRouter(tags=["cities"])

_storage = CityStorage()
_provider = GeoProvider()

@router.get("/cities", response_model=List[City])
def list_cities():
    return _storage.list_cities()

@router.post("/cities", response_model=City, status_code=201)
def create_city(payload: CityCreateRequest):
    try:
        lat, lon = _provider.get_coords(payload.name)
    except GeoProviderError as e:
        raise HTTPException(status_code=404, detail=str(e))
    try:
        return _storage.add_city(payload.name, lat, lon)
    except ValueError:
        raise HTTPException(status_code=409, detail="City already exists")

@router.get("/cities/{city_id}", response_model=City)
def get_city(city_id: int):
    city = _storage.get_by_id(city_id)
    if not city:
        raise HTTPException(status_code=404, detail="City not found")
    return city

@router.delete("/cities/{city_id}", status_code=204)
def delete_city(city_id: int):
    if not _storage.delete_city(city_id):
        raise HTTPException(status_code=404, detail="City not found")
    return

@router.get("/nearest", response_model=List[NearestCity], tags=["nearest"])
def nearest_cities(
    lat: float = Query(..., ge=-90, le=90, description="Latitude"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude"),
    limit: int = Query(2, ge=1, le=50, description="How many nearest cities to return"),
):
    cities = _storage.list_cities()
    if not cities:
        raise HTTPException(status_code=404, detail="No cities in storage")
    pairs = sort_cities_by_distance(lat, lon, cities)
    return [NearestCity(city=c, distance_km=d) for d, c in pairs[:limit]]
