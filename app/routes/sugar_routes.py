# app/routes/sugar_routes.py - Updated for agricultural data
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List, Dict, Optional
import csv
import os
from datetime import datetime

router = APIRouter(prefix="/api/sugar", tags=["sugar"])

class SugarData(BaseModel):
    entity: str
    metric: str
    year: int
    value: float
    entity_type: str

def load_csv_data(csv_path=None):
    """Load sugar production data from CSV file. Try common filenames if not provided."""
    data = []

    # Support both possible filenames found in the workspace
    candidates = [csv_path] if csv_path else ["data/sugar_data.csv", "data/sugar_data.csv.csv"]
    chosen = None
    for c in candidates:
        if c and os.path.exists(c):
            chosen = c
            break

    if not chosen:
        print(f"⚠ CSV file not found. Tried: {candidates}")
        return []

    try:
        with open(chosen, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for row in reader:
                try:
                    data.append({
                        "entity": row.get("Entity", ""),
                        "metric": row.get("Metric", ""),
                        "year": int(row.get("Year", 0)),
                        "value": float(row.get("Value", 0)),
                        "entity_type": row.get("Entity_Type", "")
                    })
                except (ValueError, KeyError) as e:
                    print(f"⚠ Skipping row due to error: {e}")
                    continue

        print(f"✓ Loaded {len(data)} records from {chosen}")
        return data

    except Exception as e:
        print(f"✗ Error reading CSV ({chosen}): {e}")
        return []

# Load data from CSV
sugar_data = load_csv_data()

@router.get("/all", response_model=List[SugarData])
def get_all_data():
    """Get all sugar production data"""
    return sugar_data

@router.get("/entities")
def get_entities():
    """Get unique entities/regions"""
    if not sugar_data:
        return []
    entities = sorted(set(item["entity"] for item in sugar_data))
    return entities

@router.get("/metrics")
def get_metrics():
    """Get unique metrics (Area, Production, etc.)"""
    if not sugar_data:
        return []
    metrics = sorted(set(item["metric"] for item in sugar_data))
    return metrics

@router.get("/years")
def get_years():
    """Get unique years"""
    if not sugar_data:
        return []
    years = sorted(set(item["year"] for item in sugar_data))
    return years

@router.get("/filter")
def filter_data(
    entity: Optional[str] = None,
    metric: Optional[str] = None,
    year: Optional[int] = None,
    entity_type: Optional[str] = None
):
    """Filter data by various criteria"""
    filtered = sugar_data
    
    if entity:
        filtered = [item for item in filtered if item["entity"] == entity]
    if metric:
        filtered = [item for item in filtered if item["metric"] == metric]
    if year:
        filtered = [item for item in filtered if item["year"] == year]
    if entity_type:
        filtered = [item for item in filtered if item["entity_type"] == entity_type]
    
    return filtered

@router.get("/summary")
def get_summary():
    """Get summary statistics"""
    if not sugar_data:
        return {"error": "No data available"}
    
    # Group by metric for summary
    metrics_summary = {}
    for item in sugar_data:
        metric = item["metric"]
        if metric not in metrics_summary:
            metrics_summary[metric] = {
                "total": 0.0,
                "count": 0,
                "min": float('inf'),
                "max": float('-inf'),
                "years": set(),
                "entities": set()
            }
        
        summary = metrics_summary[metric]
        summary["total"] += item["value"]
        summary["count"] += 1
        summary["min"] = min(summary["min"], item["value"])
        summary["max"] = max(summary["max"], item["value"])
        summary["years"].add(item["year"])
        summary["entities"].add(item["entity"])
    
    # Calculate averages and format
    result = {}
    for metric, stats in metrics_summary.items():
        result[metric] = {
            "average": round(stats["total"] / stats["count"], 2),
            "total": round(stats["total"], 2),
            "count": stats["count"],
            "min": stats["min"],
            "max": stats["max"],
            "years_count": len(stats["years"]),
            "entities_count": len(stats["entities"])
        }
    
    # Overall stats
    values = [item["value"] for item in sugar_data]
    result["overall"] = {
        "total_records": len(sugar_data),
        "total_value": round(sum(values), 2),
        "average_value": round(sum(values) / len(values), 2),
        "min_value": min(values),
        "max_value": max(values),
        "unique_entities": len(set(item["entity"] for item in sugar_data)),
        "unique_metrics": len(set(item["metric"] for item in sugar_data)),
        "years_range": f"{min(item['year'] for item in sugar_data)}-{max(item['year'] for item in sugar_data)}"
    }
    
    return result

@router.get("/production/trend")
def get_production_trend():
    """Get sugar production trend over years for Kenya"""
    kenya_production = [
        item for item in sugar_data 
        if item["entity"] == "Kenya" and item["metric"] == "Sugar production (mt)"
    ]
    
    # Sort by year
    kenya_production.sort(key=lambda x: x["year"])
    
    return {
        "entity": "Kenya",
        "metric": "Sugar production (mt)",
        "trend": kenya_production,
        "latest_year": kenya_production[-1] if kenya_production else None,
        "growth_rate": calculate_growth_rate(kenya_production) if len(kenya_production) > 1 else None
    }

@router.get("/imports/trend")
def get_imports_trend():
    """Get sugar imports trend over years for Kenya"""
    kenya_imports = [
        item for item in sugar_data 
        if item["entity"] == "Kenya" and item["metric"] == "Sugar imports (mt)"
    ]
    
    # Sort by year
    kenya_imports.sort(key=lambda x: x["year"])
    
    return {
        "entity": "Kenya",
        "metric": "Sugar imports (mt)",
        "trend": kenya_imports,
        "latest_year": kenya_imports[-1] if kenya_imports else None,
        "growth_rate": calculate_growth_rate(kenya_imports) if len(kenya_imports) > 1 else None
    }

@router.get("/top/producers")
def get_top_producers(year: int = 2024):
    """Get top sugar producers by area or production"""
    # Get area under sugarcane for specified year
    area_data = [
        item for item in sugar_data 
        if item["metric"] == "Area under sugarcane (Ha)" 
        and item["year"] == year
        and item["entity_type"] == "Sugar Zone"
    ]
    
    # Sort by value (descending)
    area_data.sort(key=lambda x: x["value"], reverse=True)
    
    # Get sugarcane delivered for specified year
    production_data = [
        item for item in sugar_data 
        if item["metric"] == "Sugarcane delivered (Tonnes)" 
        and item["year"] == year
        and item["entity_type"] == "Sugar Zone"
    ]
    
    production_data.sort(key=lambda x: x["value"], reverse=True)
    
    return {
        "year": year,
        "top_by_area": area_data[:10],
        "top_by_production": production_data[:10],
        "total_area": sum(item["value"] for item in area_data),
        "total_production": sum(item["value"] for item in production_data)
    }


@router.get("/values")
def get_values(limit: int = 50):
    """Return recent 'readings' for the front-end. Creates a timestamp from the Year field."""
    if not sugar_data:
        return []

    # Sort by year (desc) and map to front-end format
    sorted_data = sorted(sugar_data, key=lambda x: x.get("year", 0), reverse=True)
    readings = []
    for item in sorted_data[:limit]:
        year = item.get("year", 0)
        # Use Jan 1 of the year as a timestamp if no precise timestamp available
        timestamp = f"{year}-01-01T00:00:00Z" if year else datetime.utcnow().isoformat() + "Z"
        readings.append({"timestamp": timestamp, "value": item.get("value", 0)})

    return readings


@router.get("/stats")
def get_stats():
    """Return simple stats expected by the front-end: count, average, min, max."""
    if not sugar_data:
        return {"count": 0, "average": 0, "min": 0, "max": 0}

    values = [item["value"] for item in sugar_data]
    return {
        "count": len(values),
        "average": round(sum(values) / len(values), 2) if values else 0,
        "min": min(values) if values else 0,
        "max": max(values) if values else 0
    }

def calculate_growth_rate(data):
    """Calculate average growth rate"""
    if len(data) < 2:
        return None
    
    sorted_data = sorted(data, key=lambda x: x["year"])
    first_value = sorted_data[0]["value"]
    last_value = sorted_data[-1]["value"]
    years_diff = sorted_data[-1]["year"] - sorted_data[0]["year"]
    
    if first_value == 0:
        return None
    
    growth_rate = ((last_value / first_value) ** (1/years_diff) - 1) * 100
    return round(growth_rate, 2)