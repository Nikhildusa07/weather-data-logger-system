# Build a Python application that retrieves weather information from a Weather API and stores the weather details in a MySQL database using PDBC.
import mysql.connector
import os
import re
import logging
from dotenv import load_dotenv
load_dotenv()
import requests

logging.basicConfig(filename="weather_app.log", level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"))

if conn.is_connected():
    print("Connected to MySQL database")
    logging.info("Connected to MySQL database successfully.")
else:   
    print("Failed to connect to MySQL database")
    logging.error("Failed to connect to MySQL database.")

class Weather:
    def __init__(self,city,country,temperature,humidity,wind_speed,search_date,search_time):
        self.city = city
        self.country = country
        self.temperature = temperature
        self.humidity = humidity
        self.wind_speed = wind_speed
        self.search_date = search_date
        self.search_time = search_time

def validate_city(city):
    return bool(re.fullmatch(r"[A-Za-z ]+",city))
def validate_country(country):
    return bool(re.fullmatch(r"[A-Za-z ]+",country))
def validate_temperature(temp):
    return bool(re.fullmatch(r"-?\d+(\.\d+)?",str(temp)))
def validate_humidity(humidity):
    return bool(re.fullmatch(r"\d+",str(humidity)))
def validate_wind_speed(speed):
    return bool(re.fullmatch(r"\d+(\.\d+)?",str(speed)))
def validate_weather_data(city,country,temperature,humidity,wind_speed):
    return (validate_city(city)and validate_country(country)and validate_temperature(temperature)and validate_humidity(humidity)
        and validate_wind_speed(wind_speed))

while True: 
    print("_________________________________________________________")
    print("WEATHER REPORT")
    print("_________________________________________________________")
    print("1. Get weather by city name")
    print("2. Get weather by city id")
    print("3. View last weather search")
    print("4. display hottest city")
    print("5. display coldest city")
    print("6. total weather search count")
    print("7. Delete weather history")
    print("8. export data")
    print("9. Exit")
    print("_________________________________________________________")

    try:
        choice = int(input("Enter your choice: "))
    except ValueError:
        print("Invalid input. Please enter a number.")
        logging.warning("user entered invalid menu choice.")
        continue 
    print("_________________________________________________________")
    if choice == 1:
        city = input("Enter city name: ")
        print("_________________________________________________________")
        url = f"http://api.weatherapi.com/v1/current.json?key={os.getenv('API_KEY')}&q={city}"
        response = requests.get(url)
        data = response.json()
        if "error" not in data:
            city = data["location"]["name"]
            country = data["location"]["country"]
            temperature = data["current"]["temp_c"]
            humidity = data["current"]["humidity"]
            wind_speed = data["current"]["wind_kph"]
            search_date = data["location"]["localtime"].split(" ")[0]
            search_time = data["location"]["localtime"].split(" ")[1]
            weather = Weather(city,country,temperature,humidity,wind_speed,search_date,search_time)
            print(f"City: {weather.city}")
            print(f"Country: {weather.country}")
            print(f"Temperature: {weather.temperature}")
            print(f"Humidity: {weather.humidity}%")
            print(f"Wind Speed: {weather.wind_speed}")
            print(f"Search Date: {weather.search_date}")
            print(f"Search Time: {weather.search_time}")
            print("_________________________________________________________")
            print("Validation Report")
            print("_________________________________________________________")
            print("City Validation :", "Passed" if validate_city(weather.city) else "Failed")
            print("Country Validation :","Passed" if validate_country(weather.country) else "Failed")
            print("Temperature Validation :", "Passed" if validate_temperature(weather.temperature) else "Failed")
            print("Humidity Validation :","Passed" if validate_humidity(weather.humidity) else "Failed")
            print("Wind Speed Validation :",  "Passed" if validate_wind_speed(weather.wind_speed) else "Failed")       
            if validate_weather_data(weather.city,weather.country,weather.temperature,weather.humidity,weather.wind_speed):
                cursor = conn.cursor()
                cursor.execute( """INSERT INTO weather_reports(city,country,temperature,humidity,wind_speed,search_date,search_time)
                    VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                    (weather.city,weather.country,weather.temperature,weather.humidity,weather.wind_speed,weather.search_date,weather.search_time))
                conn.commit()
                print("Validation Passed")
                print("Weather Report Saved Successfully")
                logging.info(f"Weather report for {weather.city} saved successfully.")
            else:
                print("Validation Failed")
                print("Record Not Saved")
                logging.error(f"Validation failed for weather report of {weather.city}. Record not saved.")
        else:
            print(f"City  not found : {city}")
            logging.error(f"City not found: {city}")
    elif choice == 2 :
        while True:
            city_id = input("Enter city id: ")
            print("_________________________________________________________")
            if city_id.lower() == 'q':
                break
            cursor = conn.cursor()
            cursor.execute("select * from weather_reports where id = %s", (city_id,))
            result = cursor.fetchall()
            if result:
                for row in result:
                    print(f"City: {row[1]}")
                    print(f"Country: {row[2]}")
                    print(f"Temperature: {row[3]} ")
                    print(f"Humidity: {row[4]}%")
                    print(f"Wind Speed: {row[5]} m/s")
                    print(f"Search Date: {row[6]}")
                    print(f"Search Time: {row[7]}")
            else:
                print(f"No weather report found for city id {city_id}.")
    elif choice == 3:
        cursor = conn.cursor()
        cursor.execute("select * from weather_reports order by id desc limit 1")
        row = cursor.fetchone()
        print("Last weather Search :")
        if row:
                print(f"City: {row[1]}")
                print(f"Country: {row[2]}")
                print(f"Temperature: {row[3]} ")
                print(f"Humidity: {row[4]}%")
                print(f"Wind Speed: {row[5]} m/s")
                print(f"Search Date: {row[6]}")
                print(f"Search Time: {row[7]}")
        else:
            print("No weather report found.")
    elif choice == 4:
        cursor = conn.cursor()
        cursor.execute("select * from weather_reports order by temperature desc limit 1")
        row = cursor.fetchone()
        print("Hottest City : ")
        if row:
            print(f"City: {row[1]}")
            print(f"Temperature: {row[3]} ")
        else:
            print("No weather report found.")
    elif choice == 5:
        cursor = conn.cursor()
        cursor.execute("select * from weather_reports order by temperature asc limit 1")
        row = cursor.fetchone()
        print("Coldest City : ")
        if row:
                print(f"City: {row[1]}")
                print(f"Temperature: {row[3]}")         
        else:
            print("No weather report found.")
    elif choice == 6:
        cursor=conn.cursor()
        cursor.execute(" select count(*) from weather_reports")
        total = cursor.fetchone()
        print(f"total count:{total[0]}")
    elif choice == 7 : 
        weather_id = int(input("enter the id to delete :"))
        print("_________________________________________________________")
        cursor=conn.cursor()
        cursor.execute("delete from weather_reports where id=%s",(weather_id,))
        conn.commit()
        print(f"{weather_id} deleted succcessfully!!!")
        logging.info(f"Weather report with id {weather_id} deleted successfully.")
    elif choice == 8:
        cursor=conn.cursor()
        cursor.execute("select city,temperature from weather_reports ")
        rows=cursor.fetchall()
        print("Exporting the data : ")
        with open("export.txt","w") as file:
            for row in rows:
                file.write(
                    f"{row[0]} | "
                    f"{row[1]}\n"
                )
            print("weather data exported successfully")
            logging.info("Weather data exported successfully.")
    elif choice == 9:
        print("Thank you!!!!!!")
        logging.info("Application exited by user.")
        break
conn.close()