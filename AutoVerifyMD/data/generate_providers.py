import pandas as pd
from faker import Faker
import random
import os

fake = Faker()

def generate_provider_records(n=200):
    specialties = ["Cardiology", "Dermatology", "Pediatrics", "Neurology", "Orthopedics",
                   "Gynecology", "Oncology", "ENT", "Urology", "Psychiatry"]
    
    providers = []
    for _ in range(n):
        name = fake.name()
        address = fake.address().replace("\n", ", ")
        phone = fake.phone_number()
        email = fake.email()
        license_id = fake.numerify(text="##########")  # 10-digit NPI format
        specialty = random.choice(specialties)
        hospital = fake.company()

        # Inject random errors (simulate outdated data)
        if random.random() < 0.2:  # 20% wrong phone
            phone = fake.msisdn()
        if random.random() < 0.1:  # 10% missing address
            address = ""
        if random.random() < 0.1:  # 10% wrong specialty
            specialty = random.choice(specialties) + "_OLD"

        providers.append({
            "Name": name,
            "Address": address,
            "Phone": phone,
            "Email": email,
            "License_ID": license_id,
            "Specialty": specialty,
            "Hospital": hospital
        })

    return pd.DataFrame(providers)

if __name__ == "__main__":
    df = generate_provider_records()
    output_path = os.path.join(os.path.dirname(__file__), "providers.csv")
    df.to_csv(output_path, index=False)
    print(f"Synthetic provider dataset created with 200 records in {output_path}")
