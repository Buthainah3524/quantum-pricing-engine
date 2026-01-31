"""
=====================================================
CUSTOMER DATA GENERATOR
=====================================================
Purpose: Generate realistic customer data for testing
=====================================================
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import uuid

class CustomerGenerator:
    """Generate realistic customer data"""
    
    def __init__(self, num_customers=10000, random_seed=42):
        """
        Initialize customer generator
        
        Args:
            num_customers: Number of customers to generate
            random_seed: Random seed for reproducibility
        """
        self.num_customers = num_customers
        np.random.seed(random_seed)
        random.seed(random_seed)
        
        # Customer segments definition
        self.segments = {
            'high_value': {
                'percentage': 0.20,
                'avg_clv': 5000,
                'std_clv': 1500,
                'churn_rate': 0.05,
                'avg_orders': 25,
                'price_sensitivity': 0.3
            },
            'medium_value': {
                'percentage': 0.50,
                'avg_clv': 1500,
                'std_clv': 500,
                'churn_rate': 0.15,
                'avg_orders': 10,
                'price_sensitivity': 0.6
            },
            'low_value': {
                'percentage': 0.30,
                'avg_clv': 500,
                'std_clv': 200,
                'churn_rate': 0.30,
                'avg_orders': 3,
                'price_sensitivity': 0.9
            }
        }
        
        # Sample names and data
        self.first_names = [
            'Ahmed', 'Sara', 'Mohamed', 'Fatma', 'Omar', 'Nour', 
            'Ali', 'Layla', 'Hassan', 'Mona', 'Khaled', 'Dina',
            'Amr', 'Heba', 'Youssef', 'Salma', 'Mahmoud', 'Rana'
        ]
        
        self.last_names = [
            'Ahmed', 'Mohamed', 'Ali', 'Hassan', 'Ibrahim', 'Mahmoud',
            'Khalil', 'Samir', 'Nabil', 'Kamal', 'Fathy', 'Sherif'
        ]
        
        self.cities = [
            'Cairo', 'Alexandria', 'Giza', 'Shubra El Kheima',
            'Port Said', 'Suez', 'Luxor', 'Aswan', 'Mansoura',
            'Tanta', 'Asyut', 'Ismailia', 'Fayyum', 'Zagazig'
        ]
        
        self.domains = [
            'gmail.com', 'yahoo.com', 'outlook.com', 'hotmail.com'
        ]
    
    def generate_customers(self):
        """Generate customer dataset"""
        print(f"\n{'='*60}")
        print(f"Generating {self.num_customers:,} customers...")
        print(f"{'='*60}\n")
        
        customers = []
        
        for segment_name, segment_config in self.segments.items():
            num_segment = int(self.num_customers * segment_config['percentage'])
            
            print(f"Generating {num_segment:,} {segment_name} customers...")
            
            for _ in range(num_segment):
                customer = self._generate_single_customer(segment_name, segment_config)
                customers.append(customer)
        
        # Convert to DataFrame
        df = pd.DataFrame(customers)
        
        # Add derived fields
        df = self._add_derived_fields(df)
        
        print(f"\n✅ Generated {len(df):,} customers")
        print(f"\nSegment Distribution:")
        print(df['segment'].value_counts())
        
        return df
    
    def _generate_single_customer(self, segment_name, segment_config):
        """Generate a single customer record"""
        
        customer_id = str(uuid.uuid4())
        first_name = random.choice(self.first_names)
        last_name = random.choice(self.last_names)
        
        # Generate realistic email
        email_name = f"{first_name.lower()}.{last_name.lower()}{random.randint(1, 999)}"
        email = f"{email_name}@{random.choice(self.domains)}"
        
        # Generate phone (Egyptian format)
        phone = f"+20{random.choice(['10', '11', '12', '15'])}{random.randint(10000000, 99999999)}"
        
        # Registration date (last 3 years)
        days_ago = random.randint(0, 1095)
        registration_date = datetime.now() - timedelta(days=days_ago)
        
        # Customer lifetime value
        clv = max(0, np.random.normal(
            segment_config['avg_clv'],
            segment_config['std_clv']
        ))
        
        # Total orders
        total_orders = max(1, int(np.random.normal(
            segment_config['avg_orders'],
            segment_config['avg_orders'] * 0.3
        )))
        
        # Churn status
        is_churned = random.random() < segment_config['churn_rate']
        
        # Last purchase date
        if is_churned:
            days_since_purchase = random.randint(90, 365)
        else:
            days_since_purchase = random.randint(0, 60)
        
        last_purchase_date = datetime.now() - timedelta(days=days_since_purchase)
        
        # Average order value
        avg_order_value = clv / total_orders if total_orders > 0 else 0
        
        # Purchase frequency (orders per month)
        months_active = max(1, days_ago / 30)
        purchase_frequency = total_orders / months_active
        
        return {
            'customer_id': customer_id,
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'phone': phone,
            'city': random.choice(self.cities),
            'registration_date': registration_date,
            'last_purchase_date': last_purchase_date,
            'days_since_last_purchase': days_since_purchase,
            'total_orders': total_orders,
            'total_spent': clv,
            'avg_order_value': avg_order_value,
            'purchase_frequency': purchase_frequency,
            'segment': segment_name,
            'price_sensitivity': segment_config['price_sensitivity'],
            'is_churned': is_churned,
            'churn_probability': segment_config['churn_rate']
        }
    
    def _add_derived_fields(self, df):
        """Add derived fields for analysis"""
        
        # RFM Score (Recency, Frequency, Monetary)
        df['recency_score'] = pd.cut(
            df['days_since_last_purchase'],
            bins=[0, 30, 60, 90, 365],
            labels=[4, 3, 2, 1],
            include_lowest=True
        ).fillna(1).astype(int)
        
        df['frequency_score'] = pd.cut(
            df['total_orders'],
            bins=[0, 3, 10, 20, 100],
            labels=[1, 2, 3, 4],
            include_lowest=True
        ).fillna(1).astype(int)
        
        df['monetary_score'] = pd.cut(
            df['total_spent'],
            bins=[0, 500, 1500, 3000, 10000],
            labels=[1, 2, 3, 4],
            include_lowest=True
        ).fillna(1).astype(int)
        
        # Overall RFM Score
        df['rfm_score'] = (
            df['recency_score'] * 100 +
            df['frequency_score'] * 10 +
            df['monetary_score']
        )
        
        # Customer lifetime (in months)
        df['customer_lifetime_months'] = (
            (datetime.now() - pd.to_datetime(df['registration_date'])).dt.days / 30
        )
        
        # Predicted CLV (next 12 months)
        df['predicted_clv_12m'] = df.apply(
            lambda row: row['avg_order_value'] * row['purchase_frequency'] * 12
            if not row['is_churned'] else 0,
            axis=1
        )
        
        return df
    
    def save_to_csv(self, df, filepath='data/raw/customers.csv'):
        """Save customers to CSV"""
        df.to_csv(filepath, index=False)
        print(f"\n✅ Saved to: {filepath}")
        return filepath
    
    def get_sample(self, df, n=10):
        """Get sample of generated data"""
        return df.sample(n=min(n, len(df)))


def main():
    """Main execution"""
    print("\n" + "█"*60)
    print("   CUSTOMER DATA GENERATOR")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Generate customers
    generator = CustomerGenerator(num_customers=10000)
    customers_df = generator.generate_customers()
    
    # Show statistics
    print(f"\n{'='*60}")
    print("Customer Statistics:")
    print(f"{'='*60}")
    print(f"\nTotal Customers: {len(customers_df):,}")
    print(f"\nCLV Statistics:")
    print(customers_df['total_spent'].describe())
    
    print(f"\nChurn Rate: {customers_df['is_churned'].mean():.1%}")
    print(f"\nAverage Orders: {customers_df['total_orders'].mean():.1f}")
    
    print(f"\nTop Cities:")
    print(customers_df['city'].value_counts().head())
    
    # Show sample
    print(f"\n{'='*60}")
    print("Sample Customers:")
    print(f"{'='*60}\n")
    print(generator.get_sample(customers_df, n=5)[
        ['customer_id', 'first_name', 'last_name', 'segment', 
         'total_orders', 'total_spent', 'is_churned']
    ].to_string(index=False))
    
    # Save to CSV
    filepath = generator.save_to_csv(customers_df)
    
    print(f"\n{'='*60}")
    print(f"✅ Customer generation complete!")
    print(f"{'='*60}\n")
    
    return customers_df


if __name__ == "__main__":
    customers = main()