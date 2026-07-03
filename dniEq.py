import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline
from main import get_coordinates, fetch_and_save_dni_data, get_today_dni_profile

def fetch_city_dni_eqn_today(latitude: float, longitude: float, city_name: str) -> str:
    """
    Fetches DNI data, fits a polynomial model and a cubic spline interpolation
    over today's hourly profile, plots the comparison, and returns the polynomial equation.
    
    Args:
        latitude (float): Latitude of the target location.
        longitude (float): Longitude of the target location.
        city_name (str): Name of the city to fit the DNI data for.
        
    Returns:
        str: String representation of the fitted DNI polynomial equation.
    """
    # Fetch and save NASA API DNI hourly profile data locally
    fetch_success = fetch_and_save_dni_data(latitude, longitude, city_name)
    if fetch_success is None:
        raise RuntimeError(f"Could not retrieve DNI data for {city_name}.")

    # Load 24-hour DNI values for today
    day_data_array = get_today_dni_profile(city_name)
    hours = np.arange(24)
    
    # Perform a 4th-degree polynomial regression
    coefficients = np.polyfit(hours, day_data_array, deg=4)
    poly_func = np.poly1d(coefficients)
    
    # Construct a readable mathematical expression for the polynomial
    terms = []
    for i, coeff in enumerate(coefficients[::-1]):
        if i == 0:
            terms.append(f"{coeff:.5f}")
        else:
            terms.append(f"{coeff:.2f}*x^{i}")
    poly_eqn = " + ".join(terms)
    
    # Perform cubic spline interpolation for precise hourly fitting
    spline_func = CubicSpline(hours, day_data_array)

    # Plot the results
    plt.figure(figsize=(10, 6))
    plt.plot(hours, day_data_array, 'o', label='NASA Hourly DNI Data')
    plt.plot(hours, poly_func(hours), '-', label='Polynomial Fit (Deg 4)')
    plt.plot(hours, spline_func(hours), '--', label='Cubic Spline Interpolation')
    plt.xlabel('Hour of the Day (0-23)')
    plt.ylabel('Direct Normal Irradiance (Wh/m²)')
    plt.legend()
    plt.title(f'Hourly DNI Curve Fitting - {city_name}')
    plt.grid(True)
    plt.show()

    print(f"The DNI equation for today in {city_name} is: y = {poly_eqn}")
    return poly_eqn


if __name__ == '__main__':
    user_city = input("Enter your city: ").strip()
    if user_city:
        lat, lon = get_coordinates(user_city)
        if lat is not None and lon is not None:
            dni_eqn = fetch_city_dni_eqn_today(lat, lon, user_city)
        else:
            print("Failed to resolve coordinates. Exiting.")
    else:
        print("Invalid city name entered. Exiting.")
