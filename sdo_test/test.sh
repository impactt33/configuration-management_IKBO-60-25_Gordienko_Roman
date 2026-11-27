#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$0")"

output=$(mktemp)
trap 'rm -f -- "$output"' EXIT

echo '1. Ошибка во флаге --outpt'
status=0
./run.sh --input examples/server.conf --outpt "$output" || status=$?
[[ $status == 2 ]] || { echo "Ожидался код 2, получен $status"; exit 1; }

echo '2. Указан несуществующий входной файл'
status=0
./run.sh --input missing.conf --output "$output" || status=$?
[[ $status == 1 ]] || { echo "Ожидался код 1, получен $status"; exit 1; }

echo '3. Правильный запуск с examples/server.conf'
./run.sh --input examples/server.conf --output "$output"
cat "$output"
echo 'Все три проверки прошли.'
