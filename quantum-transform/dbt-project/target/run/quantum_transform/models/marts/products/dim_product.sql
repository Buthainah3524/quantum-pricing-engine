
  create or replace   view QUANTUM_DB.STAGING.dim_product
  
   as (
    /*
=====================================================
DIMENSION: PRODUCT
=====================================================
Purpose: Product dimension with pricing and performance
=====================================================
*/

with products as (
    select * from QUANTUM_DB.STAGING.stg_products
),

enhanced as (
    select
        *,
        
        -- Product lifecycle
        case
            when days_since_launch < 30 then 'launch'
            when days_since_launch < 180 then 'growth'
            when days_since_launch < 365 then 'mature'
            else 'established'
        end as lifecycle_stage,
        
        -- Price positioning
        case
            when price_difference_pct > 10 then 'premium'
            when price_difference_pct > -10 then 'competitive'
            else 'discount'
        end as price_positioning,
        
        -- Product health score (0-100)
        (
            (case when is_in_stock then 25 else 0 end) +
            (performance_score * 0.25) +
            (case 
                when conversion_rate > 0.05 then 25
                when conversion_rate > 0.02 then 15
                else 5
            end) +
            (case
                when avg_rating >= 4.5 then 25
                when avg_rating >= 4.0 then 15
                when avg_rating >= 3.5 then 10
                else 0
            end)
        ) as product_health_score
        
    from products
),

final as (
    select
        -- Primary key
        product_id,
        sku,
        
        -- Product information
        product_name,
        category,
        subcategory,
        brand,
        brand_tier,
        
        -- Pricing
        current_price,
        cost,
        margin,
        profit_margin_pct,
        margin_category,
        competitor_avg_price,
        price_difference_pct,
        price_positioning,
        price_elasticity,
        
        -- Inventory
        stock_quantity,
        is_in_stock,
        stock_status,
        stock_health,
        days_of_supply,
        
        -- Sales performance
        units_sold_30d,
        revenue_30d,
        profit_30d,
        sales_velocity,
        views_30d,
        conversion_rate,
        
        -- Ratings & reviews
        avg_rating,
        num_reviews,
        
        -- Product lifecycle
        launch_date,
        days_since_launch,
        lifecycle_stage,
        
        -- Performance metrics
        performance_score,
        product_health_score,
        demand_level,
        price_position,
        
        -- Flags
        is_featured,
        is_bestseller,
        is_new_arrival,
        needs_price_optimization,
        
        -- Metadata
        loaded_at,
        current_timestamp() as transformed_at
        
    from enhanced
)

select * from final
  );

