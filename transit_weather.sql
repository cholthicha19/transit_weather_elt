DROP TABLE IF EXISTS `public_transit.analytics_paris_transit_weather`;

CREATE TABLE `public_transit.analytics_paris_transit_weather` AS
SELECT
    t.station_id,
    t.name AS station_name,
    t.latitude,
    t.longitude,
    t.free_bikes,
    t.empty_slots,
    t.total_capacity,
    ROUND((t.total_capacity - t.free_bikes) / t.total_capacity * 100, 2) AS utilization_rate,
    CASE
        WHEN (t.total_capacity - t.free_bikes) / t.total_capacity * 100 >= 80 THEN 'High Demand'
        WHEN (t.total_capacity - t.free_bikes) / t.total_capacity * 100 >= 30 THEN 'Medium Demand'
        ELSE 'Low Demand'
    END AS demand_level,
    t.last_update_timestamp AS updated_utc,
    w.temperature AS temperature_c,
    w.precipitation AS precipitation_mm,
    w.windspeed_kmh,
    CASE
        WHEN w.precipitation > 0 THEN 'Rainy'
        WHEN w.windspeed_kmh > 20 THEN 'Windy'
        ELSE 'Clear'
    END AS weather_condition,
    t.ingested_utc
FROM `public_transit.raw_transit` AS t
LEFT JOIN `public_transit.raw_weather` AS w
    ON TIMESTAMP_TRUNC(t.last_update_timestamp, HOUR) = w.time_utc;