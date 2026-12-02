# 🌤️ weather — ดูสภาพอากาศแบบอ่านง่ายจาก Command Line

> ฉบับร่าง — เอกสารฉบับเต็มจะตามมาใน branch `docs`

CLI ภาษา Python ที่ดึงข้อมูลจาก [OpenWeatherMap](https://openweathermap.org/) แล้วสรุปเป็นภาษาไทยที่อ่านง่าย
งานกลุ่ม G01 วิชา CN330

## ติดตั้งและรันบนเครื่อง

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
cp .env.example .env   # แล้วใส่ OPENWEATHER_API_KEY ของคุณ
weather help
```

## การทดสอบ

```bash
pip install -r requirements-dev.txt
pytest
```

## การทำงานร่วมกันด้วย Git (GitHub flow)

แตก branch จาก `main` → commit งานของตัวเอง → push → เปิด Pull Request → ให้เพื่อนรีวิว → merge เข้า `main`
