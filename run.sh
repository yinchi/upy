#!/usr/bin/env bash
# Convenience script to run a single-file Python script using the upy Docker image.
# Usage: ./run.sh <path-to-python-script>

# Check for a single argument
if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <path-to-python-script>"
    exit 1
fi
FILE=$1

# Check file exists
if [ ! -f "$FILE" ]; then
    echo "File not found: $FILE"
    exit 1
fi

# Run the Docker container with the specified file mounted
# Attach to the network our MQTT broker is on
docker build -t upy .
docker run --rm -v $FILE:/app/script.py --network polyglot-dtp-net-iot upy
