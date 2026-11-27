-- Начало отопительного периода по годам: первый день с августа, когда выполнилось условие —
-- не меньше заданного числа дней подряд ниже порога. Нужна, чтобы сравнить текущую осень с прошлыми.
{{ config(indexes=[{'columns': ['year'], 'unique': true}]) }}

with years as (
    select distinct year from {{ ref('weather_daily') }}
),

autumn as (
    select year, min(obs_date) as heating_start
    from {{ ref('weather_daily') }}
    where heating_condition_met and month >= 8
    group by year
)

select
    y.year,
    a.heating_start,
    -- на сколько дней позже 1 сентября (меньше нуля — раньше): по этому числу удобно сравнивать годы
    a.heating_start - make_date(y.year, 9, 1) as days_after_sep1
from years y
left join autumn a using (year)
