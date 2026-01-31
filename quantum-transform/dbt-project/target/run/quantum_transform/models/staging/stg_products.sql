
  create or replace   view QUANTUM_DB.STAGING.stg_products
  
   as (
    /*
=====================================================
STAGING: PRODUCTS
=====================================================
Purpose: Clean and standardize product data
Source: RAW.PRODUCTS_RAW
=====================================================
*/

with source as (
    select * from QUANTUM_DB.RAW.products_raw
),

renamed as (
    select
        -- IDs
        product_id,
        sku,
        
        -- Product info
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
        competitor_avg_price,
        
        -- Inventory
        stock_quantity,
        is_in_stock,
        stock_status,
        days_of_supply,
        
        -- Sales metrics
        units_sold_30d,
        revenue_30d,
        profit_30d,
        views_30d,
        conversion_rate,
        
        -- Ratings
        avg_rating,
        num_reviews,
        
        -- Dates
        cast(launch_date as timestamp) as launch_date,
        days_since_launch,
        
        -- Flags
        is_featured,
        is_bestseller,
        is_new_arrival,
        needs_price_optimization,
        
        -- Performance
        performance_score,
        demand_level,
        price_position,
        price_elasticity,
        
        -- Metadata
        current_timestamp() as loaded_at
        
    from source
),

final as (
    select
        *,
        
        -- Add calculated fields
        case 
            when competitor_avg_price > 0 
            then round((current_price / competitor_avg_price - 1) * 100, 2)
            else 0 
        end as price_difference_pct,
        
        -- Margin category
        case
            when profit_margin_pct < 20 then 'low'
            when profit_margin_pct < 40 then 'medium'
            else 'high'
        end as margin_category,
        
        -- Sales velocity
        case
            when units_sold_30d = 0 then 'no_sales'
            when units_sold_30d < 10 then 'slow'
            when units_sold_30d < 50 then 'moderate'
            else 'fast'
        end as sales_velocity,
        
        -- Stock health
        case
            when not is_in_stock then 'out_of_stock'
            when days_of_supply < 7 then 'critical'
            when days_of_supply < 30 then 'low'
            when days_of_supply < 90 then 'healthy'
            else 'excess'
        end as stock_health
        
    from renamed
)

select * from final
  );

