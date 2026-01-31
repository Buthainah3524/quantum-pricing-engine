
  create or replace   view QUANTUM_DB.STAGING.mart_customer_360
  
   as (
    with customers as (
    select * from QUANTUM_DB.STAGING.dim_customer
),

transactions as (
    select * from QUANTUM_DB.STAGING.fact_transactions
    where is_successful = 1
),

-- Aggregate transaction metrics
customer_transactions as (
    select
        customer_id,
        
        -- Transaction counts
        count(distinct transaction_id) as total_transactions,
        count(distinct case when transaction_date >= dateadd('day', -30, current_date()) 
              then transaction_id end) as transactions_30d,
        count(distinct case when transaction_date >= dateadd('day', -90, current_date()) 
              then transaction_id end) as transactions_90d,
        
        -- Revenue metrics
        sum(revenue) as lifetime_revenue,
        sum(case when transaction_date >= dateadd('day', -30, current_date()) 
            then revenue else 0 end) as revenue_30d,
        sum(case when transaction_date >= dateadd('day', -90, current_date()) 
            then revenue else 0 end) as revenue_90d,
        
        -- Profit metrics
        sum(estimated_profit) as lifetime_profit,
        sum(case when transaction_date >= dateadd('day', -30, current_date()) 
            then estimated_profit else 0 end) as profit_30d,
        
        -- Average metrics
        avg(total_amount) as avg_transaction_value,
        avg(num_items) as avg_items_per_transaction,
        avg(discount_pct) as avg_discount_pct,
        
        -- Behavioral patterns
        max(transaction_date) as last_transaction_date,
        min(transaction_date) as first_transaction_date,
        
        -- Channel preferences
        mode(channel) as preferred_channel,
        mode(payment_method) as preferred_payment_method,
        mode(device_type) as preferred_device,
        
        -- Discount usage
        sum(case when is_discounted then 1 else 0 end) as discounted_transactions,
        sum(case when is_discounted then 1 else 0 end) / count(*) as discount_usage_rate
        
    from transactions
    group by customer_id
),

final as (
    select
        -- Customer identifiers
        c.customer_id,
        c.email,
        c.first_name,
        c.last_name,
        c.city,
        
        -- Registration & status
        c.registration_date,
        c.customer_age_months,
        c.customer_status,
        c.lifetime_stage,
        
        -- Segmentation
        c.segment,
        c.value_tier,
        c.engagement_level,
        c.risk_level,
        
        -- RFM scores
        c.recency_score,
        c.frequency_score,
        c.monetary_score,
        c.rfm_score,
        
        -- Transaction metrics (from customer table)
        c.total_orders,
        c.total_spent,
        c.avg_order_value,
        c.purchase_frequency,
        c.days_since_last_purchase,
        
        -- Transaction metrics (aggregated)
        ct.total_transactions,
        ct.transactions_30d,
        ct.transactions_90d,
        ct.lifetime_revenue,
        ct.revenue_30d,
        ct.revenue_90d,
        ct.lifetime_profit,
        ct.profit_30d,
        ct.avg_transaction_value,
        ct.avg_items_per_transaction,
        ct.avg_discount_pct,
        
        -- Behavioral patterns
        ct.first_transaction_date,
        ct.last_transaction_date,
        ct.preferred_channel,
        ct.preferred_payment_method,
        ct.preferred_device,
        ct.discounted_transactions,
        ct.discount_usage_rate,
        
        -- Predictions & risk
        c.is_churned,
        c.churn_probability,
        c.predicted_clv_12m,
        c.price_sensitivity,
        
        -- Customer lifetime metrics
        datediff('day', ct.first_transaction_date, ct.last_transaction_date) as days_as_customer,
        ct.lifetime_revenue / nullif(ct.total_transactions, 0) as true_avg_order_value,
        
        -- Engagement metrics
        case 
            when ct.transactions_30d > 0 then 'active'
            when ct.transactions_90d > 0 then 'declining'
            else 'inactive'
        end as recent_activity_status,
        
        -- Metadata
        current_timestamp() as snapshot_date
        
    from customers c
    left join customer_transactions ct on c.customer_id = ct.customer_id
)

select * from final
  );

