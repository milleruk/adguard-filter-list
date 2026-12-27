#!/bin/bash

# Navigate to blocklist directory
cd /home/adguard-filter-list/

# Make sure we have latest repo
git pull

# Download the oisd.txt file
oisd_url="https://big.oisd.nl"
oisd_file="../oisd.txt"

echo "Downloading oisd.txt from $oisd_url..."
curl $oisd_url -o $oisd_file


# Verify the download
if [[ $? -ne 0 || ! -f $oisd_file ]]; then
  echo "Error: Failed to download oisd.txt from $oisd_url"
  exit 1
else
  echo "Successfully downloaded $oisd_file"
fi

# Create compiled blocklist
time /usr/local/bin/hostlist-compiler -v -c hostlist-compiler-config.json -o blocklist

# Upstream exceptions are removed, then the reviewed set is put back after the header.
sed -i '/^@@/d' blocklist
sed -i '/^$/d' blocklist
awk 'FNR==NR { keep[++n] = $0; next }
     !done && !/^!/ { for (i = 1; i <= n; i++) print keep[i]; done = 1 }
     { print }' v1-exceptions.txt blocklist > blocklist.tmp && mv blocklist.tmp blocklist

# Date and time
currentDate=`/bin/date '+%Y-%m-%d'`
currentTime=`/bin/date '+%H:%M:%S'`

# Push it to GitHub
git add *
git commit -m "Blocklist update ${currentDate} ${currentTime}"
git push
