"""
Sample Data Generator
Creates realistic sample data with various quality issues for demonstration.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random


def generate_sample_data(num_records: int = 103) -> pd.DataFrame:
    """
    Generate sample customer data with intentional quality issues.

    This creates a realistic dataset with 8 types of quality issues:
    1. Null values
    2. Missing values (empty strings)
    3. Type mismatches
    4. Range violations
    5. Format violations
    6. Duplicates
    7. Referential integrity issues
    8. Statistical anomalies

    Args:
        num_records: Number of records to generate (default: 103)

    Returns:
        DataFrame with sample data containing quality issues
    """
    np.random.seed(42)
    random.seed(42)

    # Valid reference data
    valid_countries = ['USA', 'Canada', 'UK', 'Germany', 'France', 'Australia', 'Japan']
    valid_statuses = ['Active', 'Inactive', 'Pending', 'Suspended']
    valid_categories = ['Premium', 'Standard', 'Basic']

    data = []

    for i in range(num_records):
        # Generate base data
        customer_id = f"CUST{i+1:05d}"
        name = f"Customer {i+1}"
        email = f"customer{i+1}@example.com"
        age = np.random.randint(18, 80)
        country = random.choice(valid_countries)
        status = random.choice(valid_statuses)
        category = random.choice(valid_categories)
        balance = np.random.uniform(0, 10000)
        signup_date = (datetime.now() - timedelta(days=np.random.randint(1, 1000))).strftime('%Y-%m-%d')

        record = {
            'customer_id': customer_id,
            'name': name,
            'email': email,
            'age': age,
            'country': country,
            'status': status,
            'category': category,
            'balance': round(balance, 2),
            'signup_date': signup_date,
            'phone': f"+1-555-{np.random.randint(100, 999)}-{np.random.randint(1000, 9999)}"
        }

        # Introduce quality issues randomly

        # Issue 1: Null values (15% of records)
        if i % 7 == 0:
            record['email'] = None

        # Issue 2: Missing values - empty strings (10% of records)
        if i % 10 == 0:
            record['name'] = ''

        # Issue 3: Type mismatches (8% of records)
        if i % 12 == 0:
            record['age'] = str(age) + " years"  # Should be integer

        # Issue 4: Range violations (12% of records)
        if i % 8 == 0:
            record['age'] = np.random.randint(150, 200)  # Invalid age

        if i % 15 == 0:
            record['balance'] = -np.random.uniform(100, 1000)  # Negative balance

        # Issue 5: Format violations (10% of records)
        if i % 10 == 1:
            record['email'] = f"invalid.email.{i}"  # Invalid format

        if i % 13 == 0:
            record['phone'] = f"{np.random.randint(1000, 9999)}"  # Invalid format

        # Issue 6: Duplicates (create 5 duplicate pairs)
        if i in [20, 40, 60, 80, 100]:
            record['customer_id'] = f"CUST{i-1:05d}"  # Duplicate ID
            record['email'] = f"customer{i}@example.com"

        # Issue 7: Referential integrity (8% of records)
        if i % 12 == 2:
            record['country'] = 'InvalidCountry'  # Not in valid list

        if i % 11 == 0:
            record['status'] = 'Unknown'  # Not in valid list

        # Issue 8: Statistical anomalies (5% of records)
        if i % 20 == 0:
            record['balance'] = np.random.uniform(50000, 100000)  # Outlier

        # Additional variations
        if i % 17 == 0:
            record['signup_date'] = '2025-13-45'  # Invalid date

        if i % 25 == 0:
            record['category'] = None

        data.append(record)

    df = pd.DataFrame(data)

    return df


def get_detection_rules() -> dict:
    """
    Get detection rules configuration for the sample data.

    Returns:
        Dictionary with detection rules
    """
    return {
        'null_check_columns': ['customer_id', 'email', 'name'],
        'type_constraints': {
            'age': 'int',
            'balance': 'float',
            'customer_id': 'str',
            'name': 'str',
            'email': 'str'
        },
        'range_constraints': {
            'age': {'min': 18, 'max': 120},
            'balance': {'min': 0, 'max': 50000}
        },
        'format_patterns': {
            'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'phone': r'^\+\d{1,3}-\d{3}-\d{3}-\d{4}$',
            'customer_id': r'^CUST\d{5}$'
        },
        'duplicate_check_columns': ['customer_id'],
        'referential_constraints': {
            'country': {
                'reference_table': 'countries',
                'reference_column': 'country_code',
                'valid_values': {'USA', 'Canada', 'UK', 'Germany', 'France', 'Australia', 'Japan'}
            },
            'status': {
                'reference_table': 'statuses',
                'reference_column': 'status_name',
                'valid_values': {'Active', 'Inactive', 'Pending', 'Suspended'}
            },
            'category': {
                'reference_table': 'categories',
                'reference_column': 'category_name',
                'valid_values': {'Premium', 'Standard', 'Basic'}
            }
        },
        'statistical_thresholds': {
            'z_score': 3.0
        }
    }


def get_correction_context() -> dict:
    """
    Get correction context for the auto-corrector.

    Returns:
        Dictionary with correction context
    """
    return {
        'expected_type': 'int',
        'min_value': 0,
        'max_value': 50000,
        'default_value': 'Unknown',
        'format_pattern': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
        'reference_map': {},
        'valid_values': ['USA', 'Canada', 'UK', 'Germany', 'France', 'Australia', 'Japan']
    }


if __name__ == '__main__':
    # Generate and save sample data
    df = generate_sample_data(103)
    df.to_csv('../data/sample_customers.csv', index=False)
    print(f"Generated {len(df)} sample records with quality issues")
    print(f"Saved to ../data/sample_customers.csv")
