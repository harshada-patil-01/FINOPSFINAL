select ChargePeriodStart as usage_date, ProviderName, SubAccountId, ServiceCategory,
       sum(EffectiveCost) as effective_cost
from {{ source('raw', 'focus_costs') }}
group by all
