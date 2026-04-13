"""
Abstract base adapter for rail data sources.
Defines the contract that all adapters must implement.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import date


class BaseRailAdapter(ABC):
    """
    Abstract base class for rail data adapters.
    
    Implementations can be:
    - MockUKRailAdapter: Simulated data for demonstration
    - UKRailAdapter: Real UK National Rail / Transport API integration
    - EURailAdapter: Future European rail integration
    """
    
    @abstractmethod
    async def search_journeys(
        self,
        origin: str,
        destination: str,
        travel_date: date,
        time_preference: str = "any"
    ) -> List[Dict[str, Any]]:
        """
        Search for available train journeys.
        
        Args:
            origin: Departure station/city
            destination: Arrival station/city
            travel_date: Date of travel
            time_preference: "morning", "afternoon", "evening", or "any"
            
        Returns:
            List of journey dictionaries with schedule information
        """
        pass
    
    @abstractmethod
    async def get_punctuality_data(
        self,
        operator: str,
        route: str,
        months: int = 3
    ) -> Dict[str, Any]:
        """
        Get historical punctuality metrics for an operator/route.
        
        Args:
            operator: Train operator name
            route: Route identifier (e.g., "London-Manchester")
            months: Number of months of historical data
            
        Returns:
            Punctuality metrics dictionary
        """
        pass
    
    @abstractmethod
    async def get_satisfaction_data(
        self,
        operator: str
    ) -> Dict[str, Any]:
        """
        Get customer satisfaction data for an operator.
        
        Args:
            operator: Train operator name
            
        Returns:
            Satisfaction metrics dictionary
        """
        pass
    
    @abstractmethod
    async def get_environmental_data(
        self,
        operator: str,
        train_type: str
    ) -> Dict[str, Any]:
        """
        Get environmental impact data.
        
        Args:
            operator: Train operator name
            train_type: Type of train (e.g., "electric", "diesel")
            
        Returns:
            Environmental metrics dictionary
        """
        pass
    
    @abstractmethod
    def get_data_source_info(self) -> Dict[str, Any]:
        """
        Get information about the data source for provenance.
        
        Returns:
            Dictionary with source name, type, last_updated, etc.
        """
        pass
