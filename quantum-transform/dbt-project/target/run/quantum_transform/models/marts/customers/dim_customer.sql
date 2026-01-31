
  create or replace   view QUANTUM_DB.STAGING.dim_customer
  
   as (
    /*
=====================================================
DIMENSION: CUSTOMER
=====================================================
Purpose: Customer dimension table with full attributes
=====================================================
*/

with customers as (
    select * from QUANTUM_DB.STAGING.stg_customers
),

-- Calculate additional metrics
enhanced as (
    select
        *,
        
        -- Customer value tier
        case
            when total_spent >= 3000 then 'platinum'
            when total_spent >= 1500 then 'gold'
            when total_spent >= 500 then 'silver'
            else 'bronze'
        end as value_tier,
        
        -- Engagement level
        case
            when purchase_frequency >= 2 then 'highly_engaged'
            when purchase_frequency >= 1 then 'moderately_engaged'
            when purchase_frequency >= 0.5 then 'low_engaged'
            else 'dormant'
        end as engagement_level,
        
        -- Risk level
        case
            when is_churned then 'churned'
            when churn_probability > 0.7 then 'critical_risk'
            when churn_probability > 0.4 then 'high_risk'
            when churn_probability > 0.2 then 'medium_risk'
            else 'low_risk'
        end as risk_level,
        
        -- Customer age (months since registration)
        datediff('month', registration_date, current_timestamp()) as customer_age_months,
        
        -- Average days between purchases
        case 
            when total_orders > 1 
            then customer_lifetime_months * 30 / total_orders 
            else null 
        end as avg_days_between_purchases
        
    from customers
),

final as (
    select
        -- Primary key
        customer_id,
        
        -- Personal information
        first_name,
        last_name,
        full_name_key,
        email,
        phone,
        city,
        
        -- Registration & activity
        registration_date,
        last_purchase_date,
        days_since_last_purchase,
        customer_age_months,
        customer_lifetime_months,
        
        -- Purchase behavior
        total_orders,
        total_spent,
        avg_order_value,
        purchase_frequency,
        avg_days_between_purchases,
        
        -- Segmentation
        segment,
        value_tier,
        engagement_level,
        customer_status,
        lifetime_stage,
        
        -- Risk & churn
        is_churned,
        churn_probability,
        risk_level,
        
        -- RFM Analysis
        recency_score,
        frequency_score,
        monetary_score,
        rfm_score,
        
        -- Predictions
        predicted_clv_12m,
        price_sensitivity,
        
        -- Data quality
        missing_email,
        no_orders,
        
        -- Metadata
        loaded_at,
        current_timestamp() as transformed_at
        
    from enhanced
)

select * from final
  );

