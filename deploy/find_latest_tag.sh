#!/bin/bash

# Проверяем, что передан параметр с именем образа
if [ -z "$1" ]; then
  echo "Usage: $0 <image_name>" >&2
  echo "Example: $0 samberi/rn-lkp02/lkp_front" >&2
  exit 1
fi

IMAGE_NAME="$1"

# Извлекаем последнюю часть имени образа (например, lkp_front из samberi/rn-lkp02/lkp_front)
KEY=$(basename "$IMAGE_NAME")

# Получаем значение из файла (формат: KEY=значение)
VALUE=$(grep -oP "^${KEY}=\K.*" choose_branch.txt 2>/dev/null)

if [ -z "$VALUE" ]; then
  echo "Error: No value found after ${KEY}= in choose_branch.txt" >&2
  exit 1
fi

# Делаем запрос к Nexus API
RESPONSE=$(curl -s -X GET "https://nexus.samberi.com/service/rest/v1/search?repository=docker-hosted&name=${IMAGE_NAME}")

if [ -z "$RESPONSE" ]; then
  echo "Error: Failed to fetch data from Nexus" >&2
  exit 1
fi

# Парсим JSON и ищем последний подходящий тег
LATEST_TAG=$(echo "$RESPONSE" | jq -r --arg val "$VALUE" --arg img "$IMAGE_NAME" '
  .items[]
  | select(.name == $img and (.version // "" | tostring | contains($val)))
  | .version
  ' | sort -u | tail -n1)

if [ -z "$LATEST_TAG" ] || [ "$LATEST_TAG" = "null" ]; then
  echo "Error: No tag containing '$VALUE' found for image '$IMAGE_NAME'" >&2
  exit 1
fi

# Выводим только чистый тег
echo "$LATEST_TAG"