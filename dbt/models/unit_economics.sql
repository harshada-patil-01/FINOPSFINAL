with cost as (
  select usage_date, sum(effective_cost) as total_cost
  from {{ ref('daily_costs') }}
  group by 1
)
select c.usage_date, c.total_cost, t.premium_users,
       c.total_cost / t.premium_users as cost_per_premium_user
from cost c
join {{ source('raw', 'telemetry') }} t using (usage_date)
