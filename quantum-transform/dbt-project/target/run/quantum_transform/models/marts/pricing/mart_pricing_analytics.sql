
  create or replace   view QUANTUM_DB.STAGING.mart_pricing_analytics
  
   as (
    with products as (
    select * from QUANTUM_DB.STAGING.dim_product
),

transactions as (
    select * from QUANTUM_DB.STAGING.fact_transactions
    where is_successful = 1
),

-- We don't have product-level transaction data, so we'll work with product metrics
product_performance as (
    select
        product_id,
        category,
        subcategory,
        brand,
        
        -- Current pricing
        current_price,
        cost,
        margin,
        profit_margin_pct,
        competitor_avg_price,
        price_difference_pct,
        
        -- Performance
        units_sold_30d,
        revenue_30d,
        profit_30d,
        conversion_rate,
        price_elasticity,
        
        -- Stock
        stock_quantity,
        days_of_supply,
        
        -- Flags
        needs_price_optimization,
        price_position
        
    from products
),

-- Calculate category averages
category_benchmarks as (
    select
        category,
        avg(current_price) as category_avg_price,
        avg(profit_margin_pct) as category_avg_margin,
        avg(conversion_rate) as category_avg_conversion,
        avg(units_sold_30d) as category_avg_sales
    from product_performance
    group by category
),

final as (
    select
        -- Product identifiers
        p.product_id,
        p.category,
        p.subcategory,
        p.brand,
        
        -- Current pricing
        p.current_price,
        p.cost,
        p.margin,
        p.profit_margin_pct,
        p.competitor_avg_price,
        p.price_difference_pct,
        p.price_position,
        
        -- Price elasticity & recommendations
        p.price_elasticity,
        case
            when p.price_elasticity < -2 then 'highly_elastic'
            when p.price_elasticity < -1 then 'elastic'
            when p.price_elasticity < -0.5 then 'unit_elastic'
            else 'inelastic'
        end as elasticity_category,
        
        -- Performance vs category
        p.units_sold_30d,
        p.revenue_30d,
        p.profit_30d,
        p.conversion_rate,
        cb.category_avg_sales,
        cb.category_avg_conversion,
        
        -- Performance indices (vs category average)
        p.units_sold_30d / nullif(cb.category_avg_sales, 0) as sales_index,
        p.conversion_rate / nullif(cb.category_avg_conversion, 0) as conversion_index,
        
        -- Pricing recommendations
        case
            when p.stock_quantity > 300 and p.days_of_supply > 90 then 'decrease_price'
            when p.conversion_rate < cb.category_avg_conversion * 0.5 and p.price_difference_pct > 10 then 'decrease_price'
            when p.stock_quantity < 50 and p.units_sold_30d > 50 then 'increase_price'
            when p.conversion_rate > cb.category_avg_conversion * 1.5 and p.price_difference_pct < -10 then 'increase_price'
            else 'maintain_price'
        end as price_recommendation,
        
        -- Optimal price estimate (simple calculation)
        case
            when p.price_elasticity != 0 then
                p.current_price * (1 + (1 / (1 - p.price_elasticity)))
            else p.current_price
        end as estimated_optimal_price,
        
        -- Stock situation
        p.stock_quantity,
        p.days_of_supply,
        case
            when p.days_of_supply < 7 then 'urgent_restock'
            when p.days_of_supply < 30 then 'plan_restock'
            when p.days_of_supply > 180 then 'excess_inventory'
            else 'healthy'
        end as inventory_action,
        
        -- Optimization flags
        p.needs_price_optimization,
        case
            when p.profit_margin_pct < 10 then true
            else false
        end as low_margin_alert,
        case
            when p.conversion_rate < 0.01 then true
            else false
        end as low_conversion_alert,
        
        -- Metadata
        current_timestamp() as analysis_date
        
    from product_performance p
    left join category_benchmarks cb on p.category = cb.category
)

select * from final
  );

