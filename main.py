"""
HomeLift Market Desirability Map
================================
Deployed at: desirability.homelift.online

URLs:
- Brian (Columbus): https://desirability.homelift.online/?city=Columbus&state=OH
- Colorado: https://desirability.homelift.online/?city=Colorado%20Springs&state=CO
"""

import os
from typing import Dict, Any, List, Optional
from pathlib import Path

from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

# Supabase
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    print("Warning: supabase-py not installed. Using mock data.")

app = FastAPI(
    title="HomeLift Market Desirability",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Supabase client
supabase: Optional[Client] = None
if SUPABASE_AVAILABLE:
    supabase_url = os.getenv("SUPABASE_URL", os.getenv("NEXT_PUBLIC_SUPABASE_URL", ""))
    supabase_key = os.getenv("SUPABASE_KEY", os.getenv("SUPABASE_SERVICE_KEY", ""))
    if supabase_url and supabase_key:
        supabase = create_client(supabase_url, supabase_key)


# Static files
BASE_DIR = Path(__file__).resolve().parent
static_dir = BASE_DIR / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the market desirability map"""
    html_path = BASE_DIR / "static" / "index.html"
    if html_path.exists():
        return FileResponse(html_path)
    return HTMLResponse("<h1>HomeLift Market Desirability - Setup static/index.html</h1>")


@app.get("/api/heat-map/desirability")
async def get_desirability(
    city: str = Query("Columbus", description="City name"),
    state: str = Query("OH", description="State code (2 letters)")
) -> List[Dict[str, Any]]:
    """
    Get market desirability data for ZIP codes in a city.

    Example:
    - /api/heat-map/desirability?city=Columbus&state=OH
    - /api/heat-map/desirability?city=Colorado%20Springs&state=CO
    """
    if supabase:
        try:
            response = supabase.table("heat_map_desirability") \
                .select("*") \
                .eq("city", city) \
                .eq("state", state) \
                .order("score_present", desc=True) \
                .execute()

            data = response.data or []

            return [
                {
                    "zip": row.get("zip_code"),
                    "location": row.get("location"),
                    "municipality": row.get("municipality"),
                    "buyers": row.get("buyers"),
                    "sellers": row.get("sellers"),
                    "median_home_value": row.get("median_home_value"),
                    "median_rent": row.get("median_rent"),
                    "price_trend_6mo": row.get("price_trend_6mo"),
                    "rto_ratio": row.get("rto_ratio"),
                    "ownership_pressure": row.get("ownership_pressure"),
                    "school_rating": row.get("school_rating"),
                    "crime_index": row.get("crime_index"),
                    "development_index": row.get("development_index"),
                    "walkability_score": row.get("walkability_score"),
                    "transit_score": row.get("transit_score"),
                    "civic_amenity_score": row.get("civic_amenity_score"),
                    "parks_rec_count": row.get("parks_rec_count"),
                    "community_events_score": row.get("community_events_score"),
                    "timelines": {
                        "present": {
                            "score": row.get("score_present"),
                            "rec": row.get("rec_present"),
                            "appreciation": row.get("appreciation_forecast"),
                        },
                        "mo18": {
                            "score": row.get("score_18mo"),
                            "rec": row.get("rec_18mo"),
                            "appreciation": row.get("appreciation_forecast"),
                        },
                        "yr3": {
                            "score": row.get("score_3yr"),
                            "rec": row.get("rec_3yr"),
                            "appreciation": row.get("appreciation_forecast"),
                        },
                        "yr5": {
                            "score": row.get("score_5yr"),
                            "rec": row.get("rec_5yr"),
                            "appreciation": row.get("appreciation_forecast"),
                        },
                    },
                }
                for row in data
            ]
        except Exception as e:
            print(f"Supabase error: {e}")
            # Fall through to mock data

    # Mock data for demo/testing
    return generate_mock_data(city, state)


def generate_mock_data(city: str, state: str) -> List[Dict[str, Any]]:
    """Generate realistic mock data for any city"""
    import random

    # ZIP code ranges by state
    zip_ranges = {
        "OH": (43000, 43299),
        "CO": (80900, 80999),
        "TX": (75000, 75299),
        "TN": (37000, 37299),
        "NC": (27000, 27299),
        "GA": (30000, 30399),
        "FL": (32000, 32399),
        "CA": (90000, 90399),
        "NY": (10000, 10299),
    }

    start, end = zip_ranges.get(state, (10000, 10099))

    # Generate 30-50 ZIP codes
    num_zips = random.randint(30, 50)
    zips = random.sample(range(start, end), min(num_zips, end - start))

    neighborhoods = [
        "Downtown", "Midtown", "Old Town", "University District", "Arts District",
        "Historic District", "Riverside", "Highlands", "North End", "South Side",
        "West Village", "East End", "Garden District", "Capitol Hill", "Park Place",
        "Lakeside", "Mountain View", "Valley View", "Forest Hills", "Meadowbrook"
    ]

    recs = ["Strong Buy", "Buy", "Hold", "Caution", "Watch", "Generational", "Legacy Wealth"]

    data = []
    for i, zip_code in enumerate(sorted(zips)):
        base_score = random.randint(45, 95)

        # Score trends
        present = base_score
        mo18 = min(100, present + random.randint(-5, 10))
        yr3 = min(100, mo18 + random.randint(-3, 12))
        yr5 = min(100, yr3 + random.randint(-2, 15))

        def get_rec(score):
            if score >= 90: return random.choice(["Strong Buy", "Generational"])
            if score >= 80: return "Buy"
            if score >= 65: return "Hold"
            if score >= 50: return "Watch"
            return "Caution"

        data.append({
            "zip": str(zip_code),
            "location": f"{random.choice(neighborhoods)}, {city}",
            "municipality": city,
            "buyers": random.randint(5, 50),
            "sellers": random.randint(3, 35),
            "median_home_value": random.randint(180000, 650000),
            "median_rent": random.randint(1200, 3500),
            "price_trend_6mo": round(random.uniform(-2, 12), 1),
            "rto_ratio": round(random.uniform(150, 450), 2),
            "ownership_pressure": random.choice(["High", "Medium", "Low"]),
            "school_rating": round(random.uniform(4, 10), 1),
            "crime_index": random.randint(10, 70),
            "development_index": random.randint(20, 95),
            "walkability_score": random.randint(15, 90),
            "transit_score": random.randint(10, 75),
            "civic_amenity_score": random.randint(30, 95),
            "parks_rec_count": random.randint(2, 15),
            "community_events_score": random.randint(20, 90),
            "timelines": {
                "present": {"score": present, "rec": get_rec(present), "appreciation": round(random.uniform(2, 8), 1)},
                "mo18": {"score": mo18, "rec": get_rec(mo18), "appreciation": round(random.uniform(3, 10), 1)},
                "yr3": {"score": yr3, "rec": get_rec(yr3), "appreciation": round(random.uniform(4, 12), 1)},
                "yr5": {"score": yr5, "rec": get_rec(yr5), "appreciation": round(random.uniform(5, 15), 1)},
            },
        })

    return sorted(data, key=lambda x: x["timelines"]["present"]["score"], reverse=True)


@app.get("/healthz")
async def health():
    return {
        "status": "ok",
        "service": "homelift-desirability-map",
        "supabase": "connected" if supabase else "mock_data",
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
