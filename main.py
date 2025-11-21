import pandas as pd
import geopandas
import matplotlib.pyplot as plt
from shapely.geometry import Point
import numpy as np

# --- Synthetic Data Generation ---
# Number of potential locations
num_locations = 20

# Generate random coordinates within a bounding box (e.g., a city)
min_lat, max_lat = 34.0, 34.2  # Example latitude range
min_lon, max_lon = -118.3, -118.1 # Example longitude range

latitude = np.random.uniform(min_lat, max_lat, num_locations)
longitude = np.random.uniform(min_lon, max_lon, num_locations)

# Create a GeoDataFrame
data = {'location_id': range(num_locations),
        'latitude': latitude,
        'longitude': longitude,
        'population_density': np.random.randint(1000, 10000, num_locations), # People per sq km
        'avg_income': np.random.randint(30000, 100000, num_locations), # USD
        'existing_restaurants': np.random.randint(0, 5, num_locations), # Number of restaurants within 1km
        'traffic_volume': np.random.randint(500, 5000, num_locations)} # Cars per hour

gdf = geopandas.GeoDataFrame(
    data, geometry=[Point(xy) for xy in zip(data['longitude'], data['latitude'])], crs="EPSG:4326")

# --- Analysis ---
# Define weights for each factor (adjust based on importance)
weights = {
    'population_density': 0.3,
    'avg_income': 0.25,
    'existing_restaurants': -0.35, # Negative weight because we want fewer restaurants
    'traffic_volume': 0.1
}

# Normalize the data (important for weighted sums)
for col in ['population_density', 'avg_income', 'traffic_volume', 'existing_restaurants']:
    gdf[col + '_norm'] = (gdf[col] - gdf[col].min()) / (gdf[col].max() - gdf[col].min())

# Calculate a weighted score for each location
gdf['score'] = (
    gdf['population_density_norm'] * weights['population_density'] +
    gdf['avg_income_norm'] * weights['avg_income'] +
    gdf['existing_restaurants_norm'] * weights['existing_restaurants'] +
    gdf['traffic_volume_norm'] * weights['traffic_volume']
)

# Identify the best location
best_location = gdf.loc[gdf['score'].idxmax()]

# --- Visualization ---
# Create a simple map
fig, ax = plt.subplots(figsize=(10, 8))
gdf.plot(ax=ax, column='score', legend=True, cmap='viridis')
ax.set_title('Restaurant Location Suitability')
ax.set_xlabel('Longitude')
ax.set_ylabel('Latitude')

# Highlight the best location
ax.plot(best_location.geometry.x, best_location.geometry.y, marker='*', color='red', markersize=12, label='Best Location')
ax.legend()

# Annotate the best location with its score
ax.annotate(f"Best Location (Score: {best_location['score']:.2f})",
            xy=(best_location.geometry.x, best_location.geometry.y),
            xytext=(best_location.geometry.x + 0.005, best_location.geometry.y + 0.005),
            arrowprops=dict(facecolor='black', shrink=0.05))

plt.show()

print("Best Location ID:", best_location['location_id'])
print("Best Location Coordinates:", best_location.geometry)
print("Best Location Score:", best_location['score'])