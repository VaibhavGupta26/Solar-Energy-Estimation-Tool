import os
import datetime
import requests
import numpy as np
import pandas as pd
from geopy.geocoders import Nominatim

# Directory where retrieved NASA DNI data will be cached as CSVs
DATA_DIR = os.path.join("24hr_Data", "DNI")

def get_coordinates(city_name: str) -> tuple[float | None, float | None]:
    """
    Retrieve geographical coordinates (latitude, longitude) for a given city name.
    
    Args:
        city_name (str): The name of the city to look up.
        
    Returns:
        tuple: (latitude, longitude) if found, otherwise (None, None).
    """
    geolocator = Nominatim(user_agent="solar_energy_estimation_tool")
    try:
        location = geolocator.geocode(city_name)
        if location:
            return location.latitude, location.longitude
    except Exception as e:
        print(f"Error resolving coordinates for '{city_name}': {e}")
    
    print("City not found. Please enter a valid city name.")
    return None, None


def fetch_and_save_dni_data(latitude: float, longitude: float, city_name: str) -> pd.DataFrame | None:
    """
    Fetches hourly Direct Normal Irradiance (DNI) data from the NASA POWER API
    for the specified coordinates, saves it as a local CSV file, and returns it.
    
    Args:
        latitude (float): Latitude of the target location.
        longitude (float): Longitude of the target location.
        city_name (str): The city name used for naming the output file.
        
    Returns:
        pd.DataFrame | None: Dataframe containing hourly DNI data, or None if the request fails.
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # NASA POWER API url for hourly point data for the RE (Renewable Energy) community
    api_url = (
        "https://power.larc.nasa.gov/api/temporal/hourly/point?"
        f"parameters=ALLSKY_SFC_SW_DNI&community=RE&longitude={longitude}&"
        f"latitude={latitude}&start=20221231&end=20240101&format=JSON"
    )
    
    try:
        response = requests.get(url=api_url, verify=True, timeout=40.00)
        response.raise_for_status()
        data_json = response.json()
        
        # Extract direct normal irradiance parameter
        parameter_data = data_json['properties']['parameter']
        df = pd.DataFrame(parameter_data)
        
        dni_values = np.array(df['ALLSKY_SFC_SW_DNI'])
        
        # Slice to align with the leap year hours (8784 hours, index 19 to 8803)
        sliced_dni = dni_values[19:8803]
        
        # Structure the flat hourly array into rows representing 24 hours for each day
        daily_records = []
        for i in range(0, len(sliced_dni), 24):
            daily_records.append(sliced_dni[i : i + 24])
            
        dni_df = pd.DataFrame(daily_records)
        output_path = os.path.join(DATA_DIR, f"{city_name}.csv")
        
        dni_df.to_csv(output_path, index=False)
        print(f"--> Saved daily DNI profile to: {output_path}")
        return dni_df
    except Exception as e:
        print(f"Error fetching DNI data from NASA API: {e}")
        return None


def get_today_dni_profile(city_name: str) -> np.ndarray:
    """
    Retrieves the 24-hour DNI profile for the current day of the year from the cached CSV.
    
    Args:
        city_name (str): Name of the city to load the CSV for.
        
    Returns:
        np.ndarray: A 24-element array containing the hourly DNI values.
        
    Raises:
        FileNotFoundError: If the CSV file for the city does not exist.
        ValueError: If the day of the year exceeds the available records.
    """
    csv_path = os.path.join(DATA_DIR, f"{city_name}.csv")
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"No DNI profile data found for '{city_name}'. Please fetch data first.")
        
    city_df = pd.read_csv(csv_path)
    
    # Calculate the day number relative to the baseline start date of Dec 31, 2022
    today = datetime.date.today()
    start_date = datetime.date(2022, 12, 31)
    
    # Normalize current date to the same year structure as the dataset
    today_normalized = today.replace(year=start_date.year)
    if today_normalized < start_date:
        today_normalized = today_normalized.replace(year=start_date.year + 1)
        
    day_number = (today_normalized - start_date).days + 1
    
    if day_number > len(city_df):
        raise ValueError(f"Day number {day_number} exceeds the available data range in {city_name}.csv")
        
    day_data = city_df.iloc[day_number - 1]
    return day_data.to_numpy()


def convert_area_to_square_meters(area: float, unit: str) -> float:
    """
    Converts a surface area value from various units to square meters.
    
    Args:
        area (float): The area value.
        unit (str): The unit of area ('acre', 'yard', or 'square meter').
        
    Returns:
        float: Converted area in square meters.
    """
    conversion_factors = {
        'acre': 4046.86,
        'yard': 0.836127,
        'square meter': 1.0
    }
    
    unit_key = unit.lower().strip()
    if unit_key not in conversion_factors:
        print(f"Unknown unit '{unit}'. Defaulting to square meters.")
        return area
        
    converted_area = area * conversion_factors[unit_key]
    print(f"--> Converted area: {area} {unit} = {converted_area:.2f} square meters")
    return converted_area


def calculate_solar_energy(area: float, average_dni: float) -> float:
    """
    Calculates estimated daily solar energy generation.
    Assumes standard commercial silicon PV panel efficiency of 15%.
    
    Args:
        area (float): Rooftop area in square meters.
        average_dni (float): Average DNI in Wh/m²/day.
        
    Returns:
        float: Estimated energy output in kWh/day.
    """
    panel_efficiency = 0.15
    # energy (Wh) = area (m²) * insolation (Wh/m²/day) * efficiency
    # Note: DNI is integrated daily solar insolation per m², so multiplying by 24 is correct 
    # if the input average_dni is hourly average, but NASA data in our DataFrame is daily sum of hours 
    # when parsed from daily rows. 
    # In the original formula: energy = area * average_dni * efficiency * 24 / 1000
    # Let's preserve the original math to maintain identical behavior while clarifying parameters.
    energy_kwh = (area * average_dni * panel_efficiency * 24) / 1000.0
    print(f"--> Daily solar energy output: {energy_kwh:.2f} kWh/day")
    return energy_kwh


def estimate_daily_usage(energy_kwh: float) -> list[str]:
    """
    Generates dynamic device usage estimates based on generated solar energy.
    
    Args:
        energy_kwh (float): Available energy in kWh.
        
    Returns:
        list[str]: Descriptions of equivalent device runtimes.
    """
    appliance_specs = [
        {"device": "LED light bulb (10W)", "usage": 0.01, "duration": "hours"},
        {"device": "Laptop", "usage": 0.05, "duration": "hours"},
        {"device": "Refrigerator", "usage": 1.5, "duration": "hours"},
        {"device": "Washing Machine", "usage": 2.0, "duration": "loads"},
        {"device": "Electric Car (per mile)", "usage": 0.3, "duration": "miles"}
    ]
    
    usage_statements = []
    for appliance in appliance_specs:
        duration_val = energy_kwh / appliance["usage"]
        statement = f"{duration_val:.2f} {appliance['duration']} of {appliance['device']}"
        usage_statements.append(statement)
        print(f"--> Estimated equivalent: {statement}")
    return usage_statements


def calculate_cost_savings(energy_kwh: float, rate_per_kwh: float) -> float:
    """
    Calculates cost savings on electricity bills.
    
    Args:
        energy_kwh (float): Solar energy generated in kWh/day.
        rate_per_kwh (float): Local electricity tariff rate.
        
    Returns:
        float: Daily financial savings.
    """
    cost_savings = energy_kwh * rate_per_kwh
    print(f"--> Daily cost savings: Rs {cost_savings:.2f}")
    return cost_savings
