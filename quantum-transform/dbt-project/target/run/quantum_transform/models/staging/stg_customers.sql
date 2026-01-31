
  create or replace   view QUANTUM_DB.STAGING.stg_customers
  
   as (
    /*
=====================================================
STAGING: CUSTOMERS
=====================================================
Purpose: Clean and standardize customer data
Source: RAW.CUSTOMERS_RAW
=====================================================
*/

with source as (
    select * from QUANTUM_DB.RAW.customers_raw
),

renamed as (
    select
        -- IDs
        customer_id,
        
        -- Personal info
        first_name,
        last_name,
        md5(cast(coalesce(cast(first_name as TEXT), '_dbt_utils_surrogate_key_null_') || '-' || coalesce(cast(last_name as TEXT), '_dbt_utils_surrogate_key_null_') as TEXT)) as full_name_key,
        lower(trim(email)) as email,
        phone,
        city,
        
        -- Dates
        cast(registration_date as timestamp) as registration_date,
        cast(last_purchase_date as timestamp) as last_purchase_date,
        
        -- Metrics
        days_since_last_purchase,
        total_orders,
        total_spent,
        avg_order_value,
        purchase_frequency,
        
        -- Segmentation
        segment,
        price_sensitivity,
        is_churned,
        churn_probability,
        
        -- RFM Scores
        recency_score,
        frequency_score,
        monetary_score,
        rfm_score,
        
        -- Calculated fields
        customer_lifetime_months,
        predicted_clv_12m,
        
        -- Metadata
        current_timestamp() as loaded_at
        
    from source
),

final as (
    select
        *,
        
        -- Add data quality flags
        case 
            when email is null or email = '' then true 
            else false 
        end as missing_email,
        
        case 
            when total_orders = 0 then true 
            else false 
        end as no_orders,
        
        -- Customer status
        case
            when days_since_last_purchase > 90 then 'inactive'
            when days_since_last_purchase > 30 then 'at_risk'
            else 'active'
        end as customer_status,
        
        -- Lifetime stage
        case
            when customer_lifetime_months < 3 then 'new'
            when customer_lifetime_months < 12 then 'growing'
            when customer_lifetime_months < 24 then 'established'
            else 'loyal'
        end as lifetime_stage
        
    from renamed
)

select * from final
  );

