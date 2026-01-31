
  create or replace   view QUANTUM_DB.STAGING.fact_transactions
  
   as (
    /*
=====================================================
FACT: TRANSACTIONS
=====================================================
Purpose: Transaction fact table with enriched data
=====================================================
*/

with transactions as (
    select * from QUANTUM_DB.STAGING.stg_transactions
),

customers as (
    select
        customer_id,
        segment,
        value_tier,
        churn_probability
    from QUANTUM_DB.STAGING.dim_customer
),

joined as (
    select
        t.*,
        c.value_tier,
        c.churn_probability
    from transactions t
    left join customers c on t.customer_id = c.customer_id
),

final as (
    select
        -- Keys
        transaction_id,
        customer_id,
        
        -- Date/time attributes
        transaction_date,
        year,
        month,
        day,
        day_of_week,
        hour,
        time_of_day,
        is_weekend,
        
        -- Order details
        num_items,
        basket_type,
        subtotal,
        discount_pct,
        discount_amount,
        discount_category,
        is_discounted,
        shipping_cost,
        tax_amount,
        total_amount,
        
        -- Metrics
        revenue,
        estimated_profit,
        avg_item_value,
        
        -- Categories
        order_size,
        profitability,
        
        -- Transaction attributes
        status,
        is_successful,
        payment_method,
        device_type,
        channel,
        
        -- Customer attributes
        customer_segment,
        value_tier,
        churn_probability,
        
        -- Metadata
        loaded_at,
        current_timestamp() as transformed_at
        
    from joined
)

select * from final
  );

