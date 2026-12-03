#!/bin/bash

# MIR3 ROS Network Configuration

export ROS_MASTER_URI=http://192.168.99.130:11311
export ROS_IP=192.168.99.150

echo "Connected to MIR3 ROS Master"
echo "ROS_MASTER_URI=$ROS_MASTER_URI"
echo "ROS_IP=$ROS_IP"
