#!/bin/sh
# This script is used to run the ACME CSE in a Docker container.
# It will keep running the CSE in a loop until it exits with a code of 82,
# which indicates that the CSE is restarting.

# Provide a default configuration file if one does not already exist.
if [ ! -f /data/acme.ini ]; then
    echo ">>> No acme.ini found in /data – copying Docker default..."
    cp /defaults/acme.ini /data/acme.ini
fi

while true; do
    acmecse -dir /data --headless

	# If the exit code is 82, it means the CSE is restarting.
	# In this case, we will not exit the loop and will restart the CSE.
	if [ $? -ne 82 ]; then
        break
    fi

	echo "Restarting ACME CSE..."
done



