# Real-Time Solar Energy Estimation Tool

## Overview
The **Solar Energy Estimation Tool** is a Python-based utility designed to calculate potential solar energy generation and utility cost savings based on geographical location and rooftop area. It integrates with NASA's POWER API to retrieve location-specific Direct Normal Irradiance (DNI) data to perform realistic solar insolation estimates.

## Features
- **Real-Time Data Integration**: Dynamically queries hourly solar irradiance data from the NASA POWER API using geographical coordinates.
- **Solar Energy Quantification**: Computes daily solar energy potential based on rooftop area, geographic DNI profiles, and PV panel efficiency factors.
- **Financial Savings Projection**: Estimates local currency cost savings on electricity bills using user-provided utility tariff rates.
- **Interactive UI**: Features a modern, styled PyQt5 desktop wizard interface for location input, area inputs, and instant visual reporting.

## Future Roadmap
- **System Optimization**: Integration of `gurobipy` to optimize the exact number of solar panels required to satisfy user-specific consumption loads under cost constraints.
- **EV & Utility Budgeting**: Extended budgeting tool for Electric Vehicles (EV) and LPG to minimize household energy expenditures.

## Technologies & Dependencies
- **Core Language**: Python
- **GUI Framework**: PyQt5
- **Data Science**: numpy, pandas, scipy, matplotlib
- **APIs & Geocoding**: requests, geopy (Nominatim)
- **Data Source**: NASA POWER API

## Installation & Usage

1. Clone the repository:
```bash
git clone https://github.com/VaibhavGupta26/Real-time-solar-energy-estimation-tool.git
```

2. Install the required Python packages:
```bash
pip install numpy pandas requests geopy PyQt5 scipy matplotlib
```

3. Launch the desktop GUI:
```bash
python gui.py
```

4. Follow the interactive steps:
   - Enter your city name to fetch solar data.
   - Enter your rooftop area and select the appropriate units.
   - Enter your local electricity tariff rate to see daily energy outputs and financial savings.

---
Developed by [Vaibhav Gupta](https://github.com/VaibhavGupta26)
