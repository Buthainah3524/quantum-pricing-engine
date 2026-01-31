
  
    

        create or replace transient table QUANTUM_DB.STAGING.fct_customer_summary
         as
        (

WITH customers AS (
    SELECT 
        customer_id
    FROM QUANTUM_DB.STAGING.customers
),

transactions AS (
    SELECT 
        customer_id,
        transaction_id,
        total_amount,
        transaction_date
    FROM QUANTUM_DB.STAGING.transactions
),

customer_metrics AS (
    SELECT 
        customer_id,
        COUNT(transaction_id) AS total_orders,
        SUM(total_amount) AS total_spent,
        MAX(transaction_date) AS last_purchase_date
    FROM transactions
    GROUP BY 1
)

SELECT 
    c.customer_id,
    COALESCE(m.total_orders, 0) AS total_orders,
    COALESCE(m.total_spent, 0) AS total_spent,
    m.last_purchase_date
FROM customers c
LEFT JOIN customer_metrics m ON c.customer_id = m.customer_id
        );
      
  