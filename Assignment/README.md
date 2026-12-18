# Assignment Food Delivery (MVC thuần Python + HTML/CSS/JS)

## Start dự án
*  Chạy dự án
1. Download và  Upzip file 'osm.zip' : https://drive.google.com/drive/folders/1jwmWgq0oDveBEkgURRLoPNezqw3aeYf9
2. Cài đặt docker và run cmd sau
```
docker compose up -d
docker compose --profile routing run --rm routing-import
```

* Giới thiệu Techstack dự án

| Layer | Techstack | Note |
|---|---|---|
| Design | PlantUML | thiết kế nằm `/design` |
| Frontend | HTML + CSS + JavaScript thuần (ES modules) | Không framework. CDN **Tailwind** |
| Backend | Python 3.13, `http.server` | Router, validation, static server tự viết trong `app/core/` |
| Driver DB | `psycopg` 3 (+ pool) | chi tiết trong `requirements.txt` |
| Database | PostgreSQL (PostGIS) | Schema ở `db/migrations/`, dữ liệu mẫu ở `db/seed.sql` |
| Infra | Docker Compose: `postgres`, `redis`, `pgadmin`, `app` | |