import os
import django
import json
from django.utils import timezone
from msp_backend.models import Location, PandemicData

# -----------------------------
# Configurations
# -----------------------------

BATCH_SIZE = 10000  # Number of lines inserted by batch
JSON_FILE = "covid_19.json"

# -----------------------------
# Load all locations into memory
# -----------------------------

print("Préchargement des locations existantes...")
locations_map = {
    (loc.country, loc.province_state, loc.admin2_USA): loc
    for loc in Location.objects.all()
}
print(f"{len(locations_map)} locations chargées.")

# -----------------------------
# Prepare import
# -----------------------------

batch = []
missing_locations = []

now = timezone.now()

with open(JSON_FILE) as f:
    data_list = json.load(f)
print(f"{len(data_list)} lignes dans le JSON.")

for idx, data in enumerate(data_list, 1):
    country = data.get('country')
    province = data.get('province_state') or None
    admin2 = data.get('admin2_usa') or None

    key = (country, province, admin2)
    location = locations_map.get(key)

    # Every 10 000 lines
    if idx % 10000 == 0:
        print(f"{idx} lignes traitées sur {len(data_list)}...")

    if not location:
        missing_locations.append(key)
        continue  # Skip if location doesn't exist

    # Create PandemicData object
    batch.append(PandemicData(
        pandemic_id=1,
        file_id=3,
        location=location,
        observation_date=data.get("observation_date") or None,
        new_cases = max(int(float(data.get("new_cases") or 0)), 0),
        new_deaths = max(int(float(data.get("new_deaths") or 0)), 0),
        total_cases = max(int(float(data.get("total_cases") or 0)), 0),
        total_deaths = max(int(float(data.get("total_deaths") or 0)), 0),
        total_recovered = max(int(float(data.get("total_recovered") or 0)), 0),
        created_at=now,
        updated_at=now,
    ))

    # Insert by batch
    if len(batch) >= BATCH_SIZE:
        PandemicData.objects.bulk_create(batch, batch_size=BATCH_SIZE)
        print(f"{idx} lines treated")
        batch.clear()

# Insert the rest in the end
if batch:
    PandemicData.objects.bulk_create(batch, batch_size=BATCH_SIZE)

print(f"Finished import ! {len(data_list) - len(missing_locations)} inserted lines.")
if missing_locations:
    print(f"{len(missing_locations)} locations not found, example : {missing_locations[:5]}")
