import os
import random
import pandas as pd


def build_sample_dataset(output_path: str = os.path.join("data", "property_listings.csv"), seed: int = 42) -> pd.DataFrame:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    random.seed(seed)

    localities = [
        "Adyar", "Anna Nagar", "Velachery", "OMR", "Tambaram",
        "Porur", "Thiruvanmiyur", "Guindy", "Nungambakkam", "ECR"
    ]
    furnishings = ["Unfurnished", "Semi", "Full"]
    amenity_pool = [
        "Covered Parking", "Power Backup", "24x7 Security", "Gym", "Swimming Pool",
        "Clubhouse", "Lift", "CCTV", "Children Play Area", "Rainwater Harvesting",
        "Intercom", "Visitor Parking", "Landscaped Garden", "Jogging Track"
    ]
    rate_map = {
        "Nungambakkam": 14500,
        "Adyar": 13500,
        "Thiruvanmiyur": 11500,
        "Anna Nagar": 12500,
        "Guindy": 10000,
        "ECR": 9500,
        "Velachery": 8500,
        "OMR": 7200,
        "Porur": 7000,
        "Tambaram": 5800,
    }

    rows = []
    for idx in range(1, 96):
        listing_id = f"PROP-{1000 + idx}"
        locality = random.choice(localities)
        bhk = random.choices([1, 2, 3, 4], weights=[15, 40, 35, 10])[0]

        if bhk == 1:
            area_sqft = random.randint(520, 720)
        elif bhk == 2:
            area_sqft = random.randint(850, 1200)
        elif bhk == 3:
            area_sqft = random.randint(1250, 1850)
        else:
            area_sqft = random.randint(1900, 2800)

        rate = rate_map[locality] * random.uniform(0.88, 1.15)
        price_lakhs = round((area_sqft * rate) / 100000.0, 2)
        furnishing = random.choice(furnishings)

        if idx in (12, 47, 79, 91):
            amenities = ""
        else:
            amenities = ";".join(random.sample(amenity_pool, random.randint(2, 6)))

        rows.append({
            "listing_id": listing_id,
            "locality": locality,
            "bhk": bhk,
            "area_sqft": area_sqft,
            "price_lakhs": price_lakhs,
            "furnishing": furnishing,
            "amenities": amenities,
        })

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False)
    print(f"Generated {len(df)} property rows at {output_path}")
    return df


if __name__ == "__main__":
    build_sample_dataset()
