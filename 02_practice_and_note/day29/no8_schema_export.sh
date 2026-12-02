{
  echo "-- day29/schema_export.sql"
  echo "-- 导出时间：$(date '+%Y-%m-%d %H:%M:%S')"
  echo
  echo "CREATE DATABASE IF NOT EXISTS bookloop"
  echo "  DEFAULT CHARACTER SET utf8mb4"
  echo "  DEFAULT COLLATE utf8mb4_0900_ai_ci;"
  echo "USE bookloop;"
  echo
  echo "SET FOREIGN_KEY_CHECKS = 0;"
  echo
  for t in publisher book reader loan; do
    echo "-- ---------- $t ----------"
    mysql -N -B -r -e "SHOW CREATE TABLE bookloop.$t" | cut -f2-
    echo ";"
    echo
  done
  echo "SET FOREIGN_KEY_CHECKS = 1;"
} > schema_export.sql

grep -c "CREATE TABLE" schema_export.sql
head -12 schema_export.sql
