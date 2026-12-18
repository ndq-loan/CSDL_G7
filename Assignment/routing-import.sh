#!/bin/bash
set -e

echo "========== 1. Kiểm tra file =========="
ls -la /osm
if [ ! -f /osm/vietnam-latest.osm.pbf ]; then
  echo "MISSING /osm/vietnam-latest.osm.pbf"; exit 1
fi

echo "========== 2. Cài osmium + osm2pgrouting + psql =========="
apt-get update -qq
apt-get install -y -qq --no-install-recommends osmium-tool osm2pgrouting postgresql-client
which osmium osm2pgrouting psql          # in ra đường dẫn, để chắc chắn đã cài đủ

echo "== 3. Cắt nội thành TP.HCM =="
if [ ! -f /osm/hcm.osm ]; then           # đã cắt rồi thì bỏ qua
  osmium extract --bbox 106.60,10.70,106.80,10.85 \
    /osm/vietnam-latest.osm.pbf -o /osm/hcm.osm --overwrite
fi

echo "== 4. Bật pgRouting =="
# pgRouting phụ thuộc PostGIS -> phải bật postgis trước (CASCADE tự bật các extension phụ thuộc)
psql -v ON_ERROR_STOP=1 -h postgres -U postgres -d my_database   -c "CREATE EXTENSION IF NOT EXISTS postgis;"   -c "CREATE EXTENSION IF NOT EXISTS pgrouting CASCADE;"

echo "== 5. Tạo mạng đường =="
CONF=$(find / -name 'mapconfig.xml' -path '*osm2pgrouting*' 2>/dev/null | head -n1)
echo "Dùng cấu hình: $CONF"
osm2pgrouting --f /osm/hcm.osm --conf "$CONF" \
  --host postgres --port 5432 --dbname my_database \
  --username postgres --password "$PGPASSWORD" --clean

echo "=== XONG ==="