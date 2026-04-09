"""
Mock UK Rail Adapter

Provides simulated train data for the demonstrator.
Data is realistic and based on typical UK intercity rail patterns.

SECURITY NOTE: This adapter uses Python's `random` module for generating
mock/demo data only. This is NOT cryptographically secure random.
Do NOT use this adapter or its patterns for any security-sensitive
operations. For production security needs, use `secrets.SystemRandom()`.
"""

import random
from datetime import date, datetime, timedelta
from typing import List, Dict, Any
from .base_adapter import BaseRailAdapter


class MockUKRailAdapter(BaseRailAdapter):
    """
    Mock adapter providing simulated UK rail data.
    
    NOTE: Uses `random` module for demo data generation only.
    Not suitable for security-sensitive operations.
    
    Simulates three operators on the London-Manchester route:
    - Avanti West Coast: Premium service, generally reliable
    - CrossCountry: Cross-country routes, moderate performance
    - Northern: Regional service, variable performance
    """
    
    def __init__(self):
        self.source_info = {
            "name": "Mock UK Rail Data",
            "type": "simulated",
            "version": "1.0.0",
            "last_updated": datetime.now().isoformat(),
            "disclaimer": "Simulated data for demonstration purposes"
        }
        
        # Operator profiles with realistic characteristics
        self.operators = {
            "Avanti West Coast": {
                "code": "AV",
                "train_type": "electric_pendolino",
                "typical_duration_minutes": 127,
                "base_punctuality": 88.5,
                "base_satisfaction": 4.1,
                "co2_per_km": 14.2,
                "positive_themes": ["speed", "comfort", "onboard_wifi", "first_class"],
                "negative_themes": ["pricing", "crowding_peak"],
                "service_frequency": "every 20 mins",
                "stations": ["London Euston", "Manchester Piccadilly"]
            },
            "CrossCountry": {
                "code": "XC",
                "train_type": "diesel_voyager",
                "typical_duration_minutes": 145,
                "base_punctuality": 82.3,
                "base_satisfaction": 3.7,
                "co2_per_km": 28.5,
                "positive_themes": ["route_coverage", "staff_helpful"],
                "negative_themes": ["delays", "overcrowding", "no_wifi"],
                "service_frequency": "hourly",
                "stations": ["Birmingham New Street", "Manchester Piccadilly"]
            },
            "Northern": {
                "code": "NT",
                "train_type": "diesel_regional",
                "typical_duration_minutes": 195,
                "base_punctuality": 75.8,
                "base_satisfaction": 3.2,
                "co2_per_km": 32.1,
                "positive_themes": ["affordable", "local_connections"],
                "negative_themes": ["old_trains", "cancellations", "no_catering"],
                "service_frequency": "every 2 hours",
                "stations": ["Manchester Victoria", "Leeds"]
            }
        }
        
        # Supported routes
        self.routes = {
            "London-Manchester": {
                "distance_km": 296,
                "operators": ["Avanti West Coast", "CrossCountry"],
                "origin_stations": {
                    "Avanti West Coast": "London Euston",
                    "CrossCountry": "London Euston"
                },
                "destination_stations": {
                    "Avanti West Coast": "Manchester Piccadilly",
                    "CrossCountry": "Manchester Piccadilly"
                }
            },
            "London-Birmingham": {
                "distance_km": 163,
                "operators": ["Avanti West Coast", "CrossCountry"],
                "origin_stations": {
                    "Avanti West Coast": "London Euston",
                    "CrossCountry": "London Euston"
                },
                "destination_stations": {
                    "Avanti West Coast": "Birmingham New Street",
                    "CrossCountry": "Birmingham New Street"
                }
            },
            "Manchester-Leeds": {
                "distance_km": 64,
                "operators": ["Northern", "CrossCountry"],
                "origin_stations": {
                    "Northern": "Manchester Victoria",
                    "CrossCountry": "Manchester Piccadilly"
                },
                "destination_stations": {
                    "Northern": "Leeds",
                    "CrossCountry": "Leeds"
                }
            }
        }
    
    def _normalize_location(self, location: str) -> str:
        """Normalize location names to match our route keys."""
        location = location.strip().title()
        # Handle common variations
        mappings = {
            "London": "London",
            "Manchester": "Manchester",
            "Birmingham": "Birmingham",
            "Leeds": "Leeds",
            "London Euston": "London",
            "Manchester Piccadilly": "Manchester",
            "Manchester Victoria": "Manchester"
        }
        return mappings.get(location, location)
    
    def _get_route_key(self, origin: str, destination: str) -> str:
        """Get the route key for origin-destination pair."""
        o = self._normalize_location(origin)
        d = self._normalize_location(destination)
        
        # Try both directions
        if f"{o}-{d}" in self.routes:
            return f"{o}-{d}"
        if f"{d}-{o}" in self.routes:
            return f"{d}-{o}"
        
        # Default to London-Manchester for demo
        return "London-Manchester"
    
    def _generate_departure_times(self, time_preference: str, count: int = 4) -> List[str]:
        """Generate realistic departure times based on preference."""
        time_ranges = {
            "morning": (6, 11),
            "afternoon": (12, 17),
            "evening": (18, 22),
            "any": (6, 22)
        }
        
        start_hour, end_hour = time_ranges.get(time_preference, (6, 22))
        times = []
        
        for _ in range(count):
            hour = random.randint(start_hour, end_hour)
            minute = random.choice([0, 15, 30, 45])
            times.append(f"{hour:02d}:{minute:02d}")
        
        return sorted(set(times))
    
    def _add_duration(self, departure_time: str, duration_minutes: int) -> str:
        """Calculate arrival time."""
        dep_hour, dep_min = map(int, departure_time.split(":"))
        total_minutes = dep_hour * 60 + dep_min + duration_minutes
        arr_hour = (total_minutes // 60) % 24
        arr_min = total_minutes % 60
        return f"{arr_hour:02d}:{arr_min:02d}"
    
    def _format_duration(self, minutes: int) -> str:
        """Format duration as human-readable string."""
        hours = minutes // 60
        mins = minutes % 60
        if hours > 0:
            return f"{hours}h {mins}m"
        return f"{mins}m"
    
    async def search_journeys(
        self,
        origin: str,
        destination: str,
        travel_date: date,
        time_preference: str = "any"
    ) -> List[Dict[str, Any]]:
        """Search for available train journeys."""
        
        route_key = self._get_route_key(origin, destination)
        route_info = self.routes.get(route_key, self.routes["London-Manchester"])
        
        journeys = []
        journey_id = 1000
        
        for operator_name in route_info["operators"]:
            operator = self.operators[operator_name]
            departure_times = self._generate_departure_times(time_preference, count=3)
            
            for dep_time in departure_times:
                # Add some variation to duration
                duration_var = random.randint(-5, 10)
                actual_duration = operator["typical_duration_minutes"] + duration_var
                
                # Generate a realistic price
                base_price = 45 if operator_name == "Avanti West Coast" else (35 if operator_name == "CrossCountry" else 25)
                price_var = random.uniform(0.8, 1.3)
                price = round(base_price * price_var, 2)
                
                journey_id += 1
                
                journeys.append({
                    "id": f"journey_{journey_id}",
                    "operator": operator_name,
                    "operator_code": operator["code"],
                    "origin": route_info["origin_stations"].get(operator_name, origin),
                    "destination": route_info["destination_stations"].get(operator_name, destination),
                    "departure_time": dep_time,
                    "arrival_time": self._add_duration(dep_time, actual_duration),
                    "duration_minutes": actual_duration,
                    "duration_formatted": self._format_duration(actual_duration),
                    "travel_date": travel_date.isoformat(),
                    "train_type": operator["train_type"],
                    "price_gbp": price,
                    "service_frequency": operator["service_frequency"],
                    "route_distance_km": route_info["distance_km"]
                })
        
        # Sort by departure time
        journeys.sort(key=lambda x: x["departure_time"])
        
        return journeys
    
    async def get_punctuality_data(
        self,
        operator: str,
        route: str,
        months: int = 3
    ) -> Dict[str, Any]:
        """Get historical punctuality metrics."""
        
        op_data = self.operators.get(operator, self.operators["Avanti West Coast"])
        
        # Add realistic variation
        punctuality = op_data["base_punctuality"] + random.uniform(-3, 3)
        punctuality = max(60, min(98, punctuality))  # Clamp to realistic range
        
        # Calculate average delay - initialize with default
        avg_delay = random.uniform(8, 15)  # Default for low punctuality
        if punctuality > 90:
            avg_delay = random.uniform(2, 5)
        elif punctuality > 80:
            avg_delay = random.uniform(5, 10)
        
        # Cancellation rate inversely related to punctuality
        cancellation_rate = max(0.5, 100 - punctuality - 85 + random.uniform(0, 3))
        
        return {
            "operator": operator,
            "route": route,
            "period_months": months,
            "metrics": {
                "on_time_percentage": round(punctuality, 1),
                "average_delay_minutes": round(avg_delay, 1),
                "cancellation_rate_percentage": round(cancellation_rate, 1),
                "services_measured": random.randint(800, 1500)
            },
            "trend": random.choice(["improving", "stable", "declining"]),
            "data_quality": "good",
            "last_updated": (datetime.now() - timedelta(days=random.randint(1, 7))).isoformat()
        }
    
    async def get_satisfaction_data(self, operator: str) -> Dict[str, Any]:
        """Get customer satisfaction data."""
        
        op_data = self.operators.get(operator, self.operators["Avanti West Coast"])
        
        # Add variation
        satisfaction = op_data["base_satisfaction"] + random.uniform(-0.3, 0.3)
        satisfaction = max(2.0, min(5.0, satisfaction))
        
        # Generate review counts
        total_reviews = random.randint(2000, 8000)
        
        return {
            "operator": operator,
            "metrics": {
                "overall_rating": round(satisfaction, 1),
                "total_reviews": total_reviews,
                "would_recommend_percentage": round(satisfaction * 18 + random.uniform(-5, 5), 0),
                "nps_score": round((satisfaction - 3) * 30 + random.uniform(-10, 10), 0)
            },
            "themes": {
                "positive": op_data["positive_themes"],
                "negative": op_data["negative_themes"]
            },
            "sentiment_breakdown": {
                "positive": round(satisfaction * 15 + random.uniform(5, 15), 0),
                "neutral": round(100 - satisfaction * 15 - (5 - satisfaction) * 10, 0),
                "negative": round((5 - satisfaction) * 10 + random.uniform(0, 10), 0)
            },
            "data_source": "Aggregated passenger surveys and online reviews",
            "last_updated": (datetime.now() - timedelta(days=random.randint(5, 14))).isoformat()
        }
    
    async def get_environmental_data(
        self,
        operator: str,
        train_type: str
    ) -> Dict[str, Any]:
        """Get environmental impact data."""
        
        op_data = self.operators.get(operator, self.operators["Avanti West Coast"])
        
        co2 = op_data["co2_per_km"]
        
        # Determine if electric or diesel
        is_electric = "electric" in op_data["train_type"]
        
        return {
            "operator": operator,
            "train_type": op_data["train_type"],
            "metrics": {
                "co2_grams_per_passenger_km": co2,
                "energy_source": "electric (grid)" if is_electric else "diesel",
                "renewable_percentage": 45 if is_electric else 0,
                "comparison_to_car": round(co2 / 120 * 100, 0),  # Avg car ~120g/km
                "comparison_to_flight": round(co2 / 255 * 100, 0)  # Avg flight ~255g/km
            },
            "environmental_rating": "A" if co2 < 20 else ("B" if co2 < 30 else "C"),
            "last_updated": (datetime.now() - timedelta(days=random.randint(30, 90))).isoformat()
        }
    
    def get_data_source_info(self) -> Dict[str, Any]:
        """Get information about the data source."""
        return self.source_info
