#!/bin/bash
# A container may not reach the cloud's own machine data (it would hand out this computer's rights). Only inside the container's own network, the computer itself is not changed.
sudo -n docker run --rm --network container:$1 --cap-add NET_ADMIN alpine ip route add blackhole 169.254.169.254/32
