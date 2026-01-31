"""
=====================================================
TRANSACTION DATA GENERATOR
=====================================================
Author: Buthainah Elfakharany
Purpose: Generate realistic transaction data for testing
=====================================================
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import uuid

class TransactionGenerator:
    """Generate realistic e-commerce transactions"""
    
    def __init__(
        self,
        customers_df,
        products_df,
        num_transactions=50000,
        date_range_days=365,
        random_seed=42
    ):
        """
        Initialize transaction generator
        
        Args:
            customers_df: Customer DataFrame
            products_df: Product DataFrame
            num_transactions: Number of transactions to generate
            date_range_days: Number of days to generate transactions for
            random_seed: Random seed for reproducibility
        """
        self.customers_df = customers_df
        self.products_df = products_df
        self.num_transactions = num_transactions
        self.date_range_days = date_range_days
        
        np.random.seed(random_seed)
        random.seed(random_seed)
        
        # Transaction statuses
        self.statuses = {
            'completed': 0.85,
            'cancelled': 0.08,
            'returned': 0.05,
            'pending': 0.02
        }
        
        # Payment methods
        self.payment_methods = {
            'credit_card': 0.50,
            'debit_card': 0.25,
            'cash_on_delivery': 0.15,
            'digital_wallet': 0.10
        }
        
        # Discount tiers
        self.discount_tiers = [0, 5, 10, 15, 20, 25, 30]
    
    def generate_transactions(self):
        """Generate transaction dataset"""
        print(f"\n{'='*60}")
        print(f"Generating {self.num_transactions:,} transactions...")
        print(f"{'='*60}\n")
        
        transactions = []
        
        # Calculate transactions per day
        transactions_per_day = self.num_transactions // self.date_range_days
        
        # Get active customers (non-churned have higher probability)
        active_customers = self.customers_df[
            self.customers_df['is_churned'] == False
        ]['customer_id'].tolist()
        
        churned_customers = self.customers_df[
            self.customers_df['is_churned'] == True
        ]['customer_id'].tolist()
        
        # Get available products
        available_products = self.products_df[
            self.products_df['is_in_stock'] == True
        ]
        
        print(f"Active Customers: {len(active_customers):,}")
        print(f"Churned Customers: {len(churned_customers):,}")
        print(f"Available Products: {len(available_products):,}")
        
        # Generate transactions
        for day in range(self.date_range_days):
            # Add seasonality (more transactions on weekends and holidays)
            date = datetime.now() - timedelta(days=self.date_range_days - day)
            
            # Weekend boost
            if date.weekday() >= 5:
                daily_multiplier = 1.3
            else:
                daily_multiplier = 1.0
            
            # Holiday season boost (December)
            if date.month == 12:
                daily_multiplier *= 1.5
            
            # Black Friday / Sales season boost (November)
            if date.month == 11:
                daily_multiplier *= 1.4
            
            num_daily_transactions = int(transactions_per_day * daily_multiplier)
            
            for _ in range(num_daily_transactions):
                transaction = self._generate_single_transaction(
                    date,
                    active_customers,
                    churned_customers,
                    available_products
                )
                transactions.append(transaction)
        
        # Convert to DataFrame
        df = pd.DataFrame(transactions)
        
        # Add derived fields
        df = self._add_derived_fields(df)
        
        print(f"\n✅ Generated {len(df):,} transactions")
        print(f"\nDate Range: {df['transaction_date'].min()} to {df['transaction_date'].max()}")
        
        return df
    
    def _generate_single_transaction(
        self,
        date,
        active_customers,
        churned_customers,
        available_products
    ):
        """Generate a single transaction"""
        
        transaction_id = str(uuid.uuid4())
        
        # Select customer (90% active, 10% churned)
        if random.random() < 0.9 and len(active_customers) > 0:
            customer_id = random.choice(active_customers)
        elif len(churned_customers) > 0:
            customer_id = random.choice(churned_customers)
        else:
            customer_id = random.choice(active_customers) if active_customers else None
        
        if customer_id is None:
            return None
        
        # Get customer data
        customer = self.customers_df[
            self.customers_df['customer_id'] == customer_id
        ].iloc[0]
        
        # Number of items (usually 1-3, occasionally more)
        num_items = np.random.choice(
            [1, 2, 3, 4, 5],
            p=[0.50, 0.30, 0.15, 0.04, 0.01]
        )
        
        # Select products (high-value customers more likely to buy premium)
        if customer['segment'] == 'high_value' and len(available_products) > 0:
            product_sample = available_products.sample(
                n=min(num_items, len(available_products)),
                weights=available_products['current_price']
            )
        elif len(available_products) > 0:
            product_sample = available_products.sample(
                n=min(num_items, len(available_products))
            )
        else:
            return None
        
        # Calculate order total
        subtotal = 0
        items = []
        
        for _, product in product_sample.iterrows():
            quantity = np.random.choice([1, 2, 3], p=[0.8, 0.15, 0.05])
            item_total = product['current_price'] * quantity
            subtotal += item_total
            
            items.append({
                'product_id': product['product_id'],
                'product_name': product['product_name'],
                'quantity': quantity,
                'unit_price': product['current_price'],
                'item_total': item_total
            })
        
        # Apply discount based on customer segment and order value
        discount_probability = {
            'high_value': 0.3,
            'medium_value': 0.2,
            'low_value': 0.1
        }
        
        if random.random() < discount_probability.get(customer['segment'], 0.1):
            if subtotal > 1000:
                discount_pct = random.choice([15, 20, 25])
            elif subtotal > 500:
                discount_pct = random.choice([10, 15])
            else:
                discount_pct = random.choice([5, 10])
        else:
            discount_pct = 0
        
        discount_amount = subtotal * (discount_pct / 100)
        
        # Shipping cost (free for orders > 500)
        if subtotal > 500:
            shipping_cost = 0
        else:
            shipping_cost = random.choice([30, 50, 75])
        
        # Tax (14% VAT in Egypt)
        tax_rate = 0.14
        tax_amount = (subtotal - discount_amount) * tax_rate
        
        # Total
        total_amount = subtotal - discount_amount + shipping_cost + tax_amount
        
        # Transaction status
        status = random.choices(
            list(self.statuses.keys()),
            weights=list(self.statuses.values()),
            k=1
        )[0]
        
        # Payment method
        payment_method = random.choices(
            list(self.payment_methods.keys()),
            weights=list(self.payment_methods.values()),
            k=1
        )[0]
        
        # Add random hours/minutes to date
        transaction_datetime = date + timedelta(
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )
        
        # Device type
        device_type = random.choices(
            ['mobile', 'desktop', 'tablet'],
            weights=[0.60, 0.30, 0.10],
            k=1
        )[0]
        
        # Channel
        channel = random.choices(
            ['website', 'mobile_app', 'marketplace'],
            weights=[0.50, 0.40, 0.10],
            k=1
        )[0]
        
        return {
            'transaction_id': transaction_id,
            'customer_id': customer_id,
            'transaction_date': transaction_datetime,
            'num_items': num_items,
            'subtotal': round(subtotal, 2),
            'discount_pct': discount_pct,
            'discount_amount': round(discount_amount, 2),
            'shipping_cost': round(shipping_cost, 2),
            'tax_amount': round(tax_amount, 2),
            'total_amount': round(total_amount, 2),
            'status': status,
            'payment_method': payment_method,
            'device_type': device_type,
            'channel': channel,
            'items': items,
            'customer_segment': customer['segment']
        }
    
    def _add_derived_fields(self, df):
        """Add derived fields for analysis"""
        
        # Remove None rows
        df = df.dropna(subset=['transaction_id'])
        
        # Extract date components
        df['transaction_date'] = pd.to_datetime(df['transaction_date'])
        df['year'] = df['transaction_date'].dt.year
        df['month'] = df['transaction_date'].dt.month
        df['day'] = df['transaction_date'].dt.day
        df['day_of_week'] = df['transaction_date'].dt.day_name()
        df['hour'] = df['transaction_date'].dt.hour
        df['is_weekend'] = df['transaction_date'].dt.weekday >= 5
        
        # Revenue (only completed transactions)
        df['revenue'] = np.where(
            df['status'] == 'completed',
            df['total_amount'],
            0
        )
        
        # Profit estimation (assuming 30% average margin)
        df['estimated_profit'] = df['revenue'] * 0.30
        
        # Order size category
        df['order_size'] = pd.cut(
            df['total_amount'],
            bins=[0, 200, 500, 1000, 10000],
            labels=['small', 'medium', 'large', 'very_large']
        )
        
        # Discount category
        df['discount_category'] = pd.cut(
            df['discount_pct'],
            bins=[-1, 0, 10, 20, 100],
            labels=['none', 'low', 'medium', 'high']
        )
        
        # Is discounted
        df['is_discounted'] = df['discount_pct'] > 0
        
        # Average item value
        df['avg_item_value'] = df['subtotal'] / df['num_items']
        
        return df
    
    def save_to_csv(self, df, filepath='data/raw/transactions.csv'):
        """Save transactions to CSV"""
        # Drop items column (complex nested data)
        df_to_save = df.drop('items', axis=1, errors='ignore')
        df_to_save.to_csv(filepath, index=False)
        print(f"\n✅ Saved to: {filepath}")
        return filepath
    
    def get_sample(self, df, n=10):
        """Get sample of generated data"""
        return df.sample(n=min(n, len(df)))


def main():
    """Main execution"""
    print("\n" + "█"*60)
    print("   TRANSACTION DATA GENERATOR")
    print("   Quantum Pricing Engine")
    print("█"*60)
    
    # Load customers and products
    print("\n📥 Loading customers and products...")
    
    try:
        customers_df = pd.read_csv('data/raw/customers.csv')
        products_df = pd.read_csv('data/raw/products.csv')
        print(f"✓ Loaded {len(customers_df):,} customers")
        print(f"✓ Loaded {len(products_df):,} products")
    except FileNotFoundError:
        print("❌ Error: customers.csv or products.csv not found!")
        print("Please run customer_generator.py and product_generator.py first.")
        return None
    
    # Generate transactions
    generator = TransactionGenerator(
        customers_df=customers_df,
        products_df=products_df,
        num_transactions=50000,
        date_range_days=365
    )
    
    transactions_df = generator.generate_transactions()
    
    # Show statistics
    print(f"\n{'='*60}")
    print("Transaction Statistics:")
    print(f"{'='*60}")
    
    print(f"\nTotal Transactions: {len(transactions_df):,}")
    print(f"Total Revenue: ${transactions_df['revenue'].sum():,.2f}")
    print(f"Average Order Value: ${transactions_df['total_amount'].mean():.2f}")
    
    print(f"\nStatus Distribution:")
    print(transactions_df['status'].value_counts())
    
    print(f"\nPayment Methods:")
    print(transactions_df['payment_method'].value_counts())
    
    print(f"\nChannel Distribution:")
    print(transactions_df['channel'].value_counts())
    
    print(f"\nTop 5 Days by Transaction Count:")
    daily_counts = transactions_df.groupby(
        transactions_df['transaction_date'].dt.date
    ).size().sort_values(ascending=False).head()
    print(daily_counts)
    
    # Show sample
    print(f"\n{'='*60}")
    print("Sample Transactions:")
    print(f"{'='*60}\n")
    print(generator.get_sample(transactions_df, n=5)[
        ['transaction_id', 'transaction_date', 'customer_segment',
         'num_items', 'total_amount', 'status', 'payment_method']
    ].to_string(index=False))
    
    # Save to CSV
    filepath = generator.save_to_csv(transactions_df)
    
    print(f"\n{'='*60}")
    print(f"✅ Transaction generation complete!")
    print(f"{'='*60}\n")
    
    return transactions_df


if __name__ == "__main__":
    transactions = main()