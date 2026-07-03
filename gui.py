import sys
import numpy as np
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QLineEdit, 
                             QPushButton, QVBoxLayout, QComboBox, QTextEdit)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont

from main import (get_coordinates, convert_area_to_square_meters, 
                  calculate_solar_energy, estimate_daily_usage, 
                  calculate_cost_savings, fetch_and_save_dni_data, 
                  get_today_dni_profile)

class App(QWidget):
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Real-time Solar Energy Estimator")
        self.setGeometry(100, 100, 700, 800)  # Standardized size for premium desktop feel
        self.init_ui()
        self.apply_premium_styling()

    def init_ui(self):
        self.layout = QVBoxLayout()
        self.layout.setSpacing(15)
        self.layout.setContentsMargins(25, 25, 25, 25)
        
        # Header Graphic Label
        self.image_label = QLabel(self)
        self.image_label.setAlignment(Qt.AlignCenter)
        
        pixmap = QPixmap('image.jpg')
        if pixmap.isNull():
            # Elegant text-based header if image is missing
            self.image_label.setText("☀️ SOLAR GENERATION ESTIMATOR")
            self.image_label.setObjectName("HeaderLabel")
        else:
            self.image_label.setPixmap(pixmap.scaled(500, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            
        self.layout.addWidget(self.image_label)

        # City input
        self.city_label = QLabel("Enter your city:")
        self.layout.addWidget(self.city_label)

        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("e.g. Mumbai, Delhi, New York")
        self.layout.addWidget(self.city_input)
        
        self.city_button = QPushButton("Fetch Location Data")
        self.city_button.clicked.connect(self.fetch_city_data_action)
        self.city_button.clicked.connect(self.show_result_output)
        self.layout.addWidget(self.city_button)

        # Unit input
        self.unit_label = QLabel("Select Rooftop Area Unit:")
        self.layout.addWidget(self.unit_label)
        self.unit_label.hide()

        self.unit_input = QComboBox()
        self.unit_input.addItems(['square meter', 'acre', 'yard'])
        self.layout.addWidget(self.unit_input)
        self.unit_input.hide()

        # Area input
        self.area_label = QLabel("Enter Rooftop Area:")
        self.layout.addWidget(self.area_label)
        self.area_label.hide()

        self.area_input = QLineEdit()
        self.area_input.setPlaceholderText("e.g. 150")
        self.layout.addWidget(self.area_input)
        self.area_input.hide()

        self.area_button = QPushButton("Calculate Energy Output")
        self.area_button.clicked.connect(self.calculate_area_and_energy)
        self.layout.addWidget(self.area_button)
        self.area_button.hide()

        # Rate input
        self.rate_label = QLabel("Enter Local Electricity Tariff (Rs/kWh):")
        self.layout.addWidget(self.rate_label)
        self.rate_label.hide()

        self.rate_input = QLineEdit()
        self.rate_input.setPlaceholderText("e.g. 8.50")
        self.layout.addWidget(self.rate_input)
        self.rate_input.hide()

        # Calculate button
        self.calculate_button = QPushButton("Calculate Financial Savings")
        self.calculate_button.clicked.connect(self.calculate_cost_savings_action)
        self.layout.addWidget(self.calculate_button)
        self.calculate_button.hide()

        # Result output (Console-style log)
        self.result_output = QTextEdit()
        self.result_output.setReadOnly(True)
        self.layout.addWidget(self.result_output)
        self.result_output.hide()
        
        # Restart button
        self.restart_button = QPushButton("Reset App")
        self.restart_button.setObjectName("RestartButton")
        self.restart_button.clicked.connect(self.restart_process)
        self.layout.addWidget(self.restart_button)
        self.restart_button.hide()

        self.setLayout(self.layout)

        # Initialize instance variables
        self.average_dni = 0.0
        self.solar_energy = 0.0

    def apply_premium_styling(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #121212;
                color: #E5E5E5;
                font-family: 'Segoe UI', Roboto, Helvetica, sans-serif;
            }
            QLabel {
                font-size: 13px;
                color: #AAAAAA;
                font-weight: 600;
                margin-top: 5px;
            }
            QLabel#HeaderLabel {
                font-size: 20px;
                color: #FFA500;
                font-weight: 800;
                letter-spacing: 1px;
                margin-bottom: 15px;
            }
            QLineEdit {
                background-color: #1E1E1E;
                border: 1px solid #333333;
                border-radius: 6px;
                padding: 10px 14px;
                color: #FFFFFF;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #FFA500;
                background-color: #242424;
            }
            QComboBox {
                background-color: #1E1E1E;
                border: 1px solid #333333;
                border-radius: 6px;
                padding: 8px 12px;
                color: #FFFFFF;
                font-size: 14px;
            }
            QComboBox:focus {
                border: 1px solid #FFA500;
            }
            QPushButton {
                background-color: #FFA500;
                color: #121212;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                margin-top: 5px;
            }
            QPushButton:hover {
                background-color: #FFB732;
            }
            QPushButton:pressed {
                background-color: #CC8400;
            }
            QPushButton#RestartButton {
                background-color: #2A2A2A;
                color: #E5E5E5;
                margin-top: 10px;
            }
            QPushButton#RestartButton:hover {
                background-color: #3A3A3A;
            }
            QTextEdit {
                background-color: #1A1A1A;
                border: 1px solid #2D2D2D;
                border-radius: 6px;
                padding: 12px;
                color: #00FF66; /* Terminal green */
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 13px;
                line-height: 1.5;
            }
        """)

    def show_result_output(self):
        self.result_output.show()
    
    def restart_process(self):
        self.city_input.clear()
        self.city_input.show()
        self.city_button.show()

        self.unit_input.setCurrentIndex(0)
        self.unit_input.hide()
        self.unit_label.hide()

        self.area_input.clear()
        self.area_input.hide()
        self.area_label.hide()
        self.area_button.hide()

        self.rate_input.clear()
        self.rate_input.hide()
        self.rate_label.hide()

        self.calculate_button.hide()
        self.restart_button.hide()

        self.result_output.clear()
        self.result_output.hide()
        
        self.average_dni = 0.0
        self.solar_energy = 0.0

    def fetch_city_data_action(self):
        city_name = self.city_input.text().strip()
        if not city_name:
            self.result_output.append("--> Please enter a city name.")
            return

        latitude, longitude = get_coordinates(city_name)
        if latitude is None or longitude is None:
            self.result_output.append(f"--> Unable to locate '{city_name}'. Please verify the spelling.")
            return

        self.result_output.append(f"--> Querying NASA POWER API for {city_name} ({latitude:.4f}, {longitude:.4f})...")
        QApplication.processEvents()

        # Fetch and save data via shared function
        dni_df = fetch_and_save_dni_data(latitude, longitude, city_name)
        if dni_df is None:
            self.result_output.append("--> Error connecting to NASA API. Check your internet connection.")
            return

        try:
            day_data_array = get_today_dni_profile(city_name)
        except Exception as e:
            self.result_output.append(f"--> Error loading data file: {e}")
            return

        # Calculate average DNI, ignoring non-sunlight hours (0 values)
        non_zero_values = day_data_array[day_data_array != 0]
        self.average_dni = np.mean(non_zero_values) if len(non_zero_values) > 0 else 0.0

        self.result_output.append(f"--> DNI data received.")
        self.result_output.append(f"--> Optimal solar insolation today: {self.average_dni:.2f} Wh/m²/day.\n")

        # Visual wizard progression
        self.city_button.hide()
        self.unit_label.show()
        self.unit_input.show()
        self.area_label.show()
        self.area_input.show()
        self.area_button.show()

    def calculate_area_and_energy(self):
        unit = self.unit_input.currentText()
        try:
            area = float(self.area_input.text().strip())
        except ValueError:
            self.result_output.append("--> Please enter a numeric rooftop area value.")
            return

        if area <= 0:
            self.result_output.append("--> Rooftop area must be greater than zero.")
            return

        area_in_square_meters = convert_area_to_square_meters(area, unit)
        
        if self.average_dni > 0:
            self.solar_energy = calculate_solar_energy(area_in_square_meters, self.average_dni)
            self.result_output.append(f"--> Area: {area} {unit} (~{area_in_square_meters:.2f} m²)")
            self.result_output.append(f"--> Daily solar energy generation: {self.solar_energy:.2f} kWh/day.\n")

            # Estimates list
            daily_usages = estimate_daily_usage(self.solar_energy)
            self.result_output.append("Equivalent Daily Runtimes:")
            for usage in daily_usages:
                self.result_output.append(f"  ▪ {usage}")
            self.result_output.append("")

            # Move to next phase
            self.area_button.hide()
            self.rate_label.show()
            self.rate_input.show()
            self.calculate_button.show()
        else:
            self.result_output.append("--> Solar insolation data is missing. Please restart.")

    def calculate_cost_savings_action(self):
        try:
            rate_per_kwh = float(self.rate_input.text().strip())
        except ValueError:
            self.result_output.append("--> Please enter a numeric electricity rate.")
            return

        if rate_per_kwh < 0:
            self.result_output.append("--> Rate cannot be negative.")
            return

        savings = calculate_cost_savings(self.solar_energy, rate_per_kwh)
        self.result_output.append(f"--> Savings: Rs {savings:.2f} per day.")
        self.result_output.append("--> Thank you for supporting clean energy!\n")
        
        self.calculate_button.hide()
        self.restart_button.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec_())
