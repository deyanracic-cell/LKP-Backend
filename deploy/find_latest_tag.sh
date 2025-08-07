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

TAGS_LIST=""
CONTINUATION_TOKEN="null"

# Собираем из Nexus все тэги содержащие KEY
while true
do
  if [ "$CONTINUATION_TOKEN" = "null" ]
  then
    RESPONSE=$(curl -s -X GET "https://nexus.samberi.com/service/rest/v1/search?repository=docker-hosted&name=${IMAGE_NAME}")
  else
    RESPONSE=$(curl -s -X GET "https://nexus.samberi.com/service/rest/v1/search?repository=docker-hosted&name=${IMAGE_NAME}&continuationToken=${CONTINUATION_TOKEN}")
  fi
  if [ -z "$RESPONSE" ]; then
    echo "Error: Failed to fetch data from Nexus" >&2
    exit 1
  fi
  CONTINUATION_TOKEN=$(echo "$RESPONSE" | jq -r '.continuationToken')
  FOUNDED_TAGS=$(echo "$RESPONSE" | jq -r --arg val "$VALUE" --arg img "$IMAGE_NAME" '
    .items[] | select(.name == $img and (.version // "" | tostring | contains($val))) | .version')
  TAGS_LIST+=" ${FOUNDED_TAGS}"
  if [ "$CONTINUATION_TOKEN" = "null" ]
  then
    break
  fi
done

# Возвращаем тэг образа, который изменялся последним
DATE_TIME_MAX="20000101000000000"
LATEST_TAG=""
for TAG in ${TAGS_LIST}
do
  DATE_TIME=$(curl -s "https://nexus.samberi.com/service/rest/v1/search?version=${TAG}" | jq --arg img "$IMAGE_NAME" -r '.items[] | select (.name == $img) | .assets[].lastModified 
        | .[0:23] | gsub("-";"") | gsub(":";"") | gsub("T";"") | gsub("\\.";"")')
  if [ ${DATE_TIME} -gt ${DATE_TIME_MAX} ]
  then
    DATE_TIME_MAX=${DATE_TIME}
    LATEST_TAG=${TAG}
  fi
done

# LATEST_TAG=$(echo "$TAGS_LIST" | sort -u | tail -n1)
if [ -z "$LATEST_TAG" ] || [ "$LATEST_TAG" = "null" ]; then
  echo "Error: No tag containing '$VALUE' found for image '$IMAGE_NAME'" >&2
  exit 1
fi

# Выводим только чистый тег
echo "$LATEST_TAG"
