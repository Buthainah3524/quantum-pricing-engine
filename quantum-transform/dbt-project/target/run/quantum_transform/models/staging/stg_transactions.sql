
  create or replace   view QUANTUM_DB.STAGING.stg_transactions
  
   as (
    /*
=====================================================
STAGING: TRANSACTIONS
=====================================================
Purpose: Clean and standardize transaction data
Source: RAW.TRANSACTIONS_RAW
=====================================================
*/

with source as (
    select * from QUANTUM_DB.RAW.transactions_raw
),

renamed as (
    select
        -- IDs
        transaction_id,
        customer_id,
        
        -- Date/time
        cast(transaction_date as timestamp) as transaction_date,
        year,
        month,
        day,
        day_of_week,
        hour,
        is_weekend,
        
        -- Order details
        num_items,
        subtotal,
        discount_pct,
        discount_amount,
        shipping_cost,
        tax_amount,
        total_amount,
        
        -- Derived metrics
        revenue,
        estimated_profit,
        avg_item_value,
        
        -- Status
        status,
        payment_method,
        device_type,
        channel,
        
        -- Customer info
        customer_segment,
        
        -- Categories
        order_size,
        discount_category,
        is_discounted,
        
        -- Metadata
        current_timestamp() as loaded_at
        
    from source
),

final as (
    select
        *,
        
        -- Time of day
        case
            when hour between 0 and 5 then 'night'
            when hour between 6 and 11 then 'morning'
            when hour between 12 and 17 then 'afternoon'
            when hour between 18 and 23 then 'evening'
        end as time_of_day,
        
        -- Transaction type
        case
            when num_items = 1 then 'single_item'
            when num_items <= 3 then 'small_basket'
            when num_items <= 5 then 'medium_basket'
            else 'large_basket'
        end as basket_type,
        
        -- Profitability
        case
            when estimated_profit < 0 then 'loss'
            when estimated_profit < total_amount * 0.1 then 'low_margin'
            when estimated_profit < total_amount * 0.3 then 'medium_margin'
            else 'high_margin'
        end as profitability,
        
        -- Success flag
        case when status = 'completed' then 1 else 0 end as is_successful
        
    from renamed
)

select * from final
  );

