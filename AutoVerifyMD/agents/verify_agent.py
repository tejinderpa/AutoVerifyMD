"""
AutoVerifyMD Verification Agent
Reads provider data from CSV and performs field verification checks.
Outputs verification report to CSV.
"""

import csv
import re
import os
from pathlib import Path
import logging

# Setup logging
log_dir = Path(__file__).parent.parent / "logs"
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_dir / "verify_agent.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("verify_agent")

# Valid specialties list (for spelling consistency check)
VALID_SPECIALTIES = {
    "Cardiology", "Pediatrics", "Dermatology", "Orthopedics", "Neurology",
    "Psychiatry", "Oncology", "Gastroenterology", "Endocrinology", "Pulmonology",
    "Internal Medicine", "Family Medicine", "Surgery", "Emergency Medicine",
    "Radiology", "Anesthesiology", "Pathology", "Urology", "Ophthalmology",
    "Obstetrics and Gynecology"
}

# Known hospitals (mock internal dataset for existence check)
KNOWN_HOSPITALS = {
    "General Hospital", "St. Jude Medical Center", "Community Care Clinic",
    "City Trauma Center", "Ramirez-Wood", "Mendez, Patel and Smith",
    "Cooke-Cabrera", "Smith, Walker and Evans"
}

def validate_email(email):
    """Validate email format using regex"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email.strip()))

def validate_phone(phone):
    """Validate US phone format: xxx-xxx-xxxx"""
    pattern = r'^\d{3}-\d{3}-\d{4}$'
    return bool(re.match(pattern, phone.strip()))

def validate_license_id(license_id):
    """Validate license ID: 10 digits"""
    return license_id.strip().isdigit() and len(license_id.strip()) == 10

def validate_hospital(hospital):
    """Validate hospital existence (mock check against known hospitals)"""
    hospital = hospital.strip()
    if not hospital:
        return False
    # Check if it's in known hospitals or contains common hospital keywords
    if hospital in KNOWN_HOSPITALS:
        return True
    # Simple heuristic: check for hospital-like words
    hospital_words = hospital.lower()
    if any(word in hospital_words for word in ['hospital', 'center', 'clinic', 'medical']):
        return True
    return False

def validate_specialty(specialty):
    """Validate specialty spelling consistency"""
    return specialty.strip() in VALID_SPECIALTIES

def verify_provider(provider_row):
    """Verify all fields for a provider"""
    name = provider_row['Name']
    email = provider_row['Email']
    phone = provider_row['Phone']
    license_id = provider_row['License_ID']
    specialty = provider_row['Specialty']
    hospital = provider_row['Hospital']

    email_status = validate_email(email)
    phone_status = validate_phone(phone)
    license_status = validate_license_id(license_id)
    hospital_status = validate_hospital(hospital)
    specialty_status = validate_specialty(specialty)

    verified = all([email_status, phone_status, license_status, hospital_status, specialty_status])

    return {
        'Name': name,
        'License_ID': license_id,
        'Email_Status': email_status,
        'Phone_Status': phone_status,
        'Hospital_Status': hospital_status,
        'Specialty_Status': specialty_status,
        'Verified': verified
    }

def run_verification():
    """Main verification function"""
    logger.info("Starting provider verification...")

    # Input and output paths
    data_dir = Path(__file__).parent.parent / "data"
    reports_dir = Path(__file__).parent.parent / "reports"
    reports_dir.mkdir(exist_ok=True)

    input_file = data_dir / "providers.csv"
    output_file = reports_dir / "verification_report.csv"

    if not input_file.exists():
        logger.error(f"Input file not found: {input_file}")
        return

    verified_providers = []

    try:
        with open(input_file, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                result = verify_provider(row)
                verified_providers.append(result)

        # Write output CSV
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Name', 'License_ID', 'Email_Status', 'Phone_Status', 'Hospital_Status', 'Specialty_Status', 'Verified']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(verified_providers)

        logger.info(f"Verification complete. Processed {len(verified_providers)} providers.")
        logger.info(f"Report saved to: {output_file}")

        # Summary
        verified_count = sum(1 for p in verified_providers if p['Verified'])
        logger.info(f"Verified providers: {verified_count}/{len(verified_providers)}")

    except Exception as e:
        logger.exception(f"Error during verification: {e}")

if __name__ == "__main__":
    run_verification()