# Paris Transit & Weather Data ELT Pipeline (CityBikes & Open-Meteo API to BigQuery)

โปรเจกต์ระบบดึงข้อมูลความพร้อมใช้งานของจักรยานสาธารณะ (Vélib') และสภาพอากาศในกรุงปารีสแบบเรียลไทม์จาก Public REST APIs และนำเข้าสู่ Google BigQuery เพื่อทำความสะอาด เชื่อมโยงข้อมูล และจัดทำตารางวิเคราะห์พร้อมใช้งาน

## เครื่องมือที่ใช้
- **Python (`requests`, `pandas`, `google-cloud-bigquery`)**: ดึงข้อมูล JSON จาก REST APIs ปรับโครงสร้างข้อมูล และโหลดเข้าสู่ BigQuery
- **Google BigQuery (SQL)**: เก็บข้อมูลดิบ และประมวลผล Data Transformation ด้วย SQL

## ขั้นตอนการทำงาน Pipeline (ELT Workflow)
1. **Extract & Load (`extract_load.py`)**: 
   - เชื่อมต่อ CityBikes API (`velib`) และ Open-Meteo Weather API เพื่อดึงข้อมูลสถานะจักรยานแต่ละสถานีและสภาพอากาศรายชั่วโมงของกรุงปารีส
   - โหลดข้อมูลดิบเข้าสู่ตาราง Staging ใน BigQuery (`raw_transit` และ `raw_weather`)
2. **Transform (`transform_transit_weather.sql`)**: 
   - เชื่อมข้อมูลสถานีจักรยานเข้ากับสภาพอากาศตามช่วงเวลารายชั่วโมง (`TIMESTAMP_TRUNC`) และสร้างตารางพร้อมวิเคราะห์ (`analytics_paris_transit_weather`) โดยปรับปรุงข้อมูลดังนี้:
     - คำนวณอัตราการใช้งานจักรยานในแต่ละสถานี (`utilization_rate`) เป็นเปอร์เซ็นต์ของจักรยานที่ถูกยืมออกไป
     - จัดระดับความต้องการใช้งาน (`demand_level`) แบ่งเป็น High Demand (`>= 80%`), Medium Demand (`30% - 79%`) และ Low Demand (`< 30%`)
     - จัดกลุ่มสภาพอากาศ (`weather_condition`) ตามเกณฑ์ปริมาณน้ำฝนและความเร็วลม (Rainy, Windy, Clear)


## แหล่งข้อมูล
- ข้อมูลจักรยานสาธารณะกรุงปารีส: [CityBikes API](https://api.citybik.es/v2/networks/velib)
- ข้อมูลสภาพอากาศกรุงปารีส: [Open-Meteo Weather API](https://api.open-meteo.com/v1/forecast?latitude=48.8566&longitude=2.3522&hourly=temperature_2m,precipitation,windspeed_10m)
