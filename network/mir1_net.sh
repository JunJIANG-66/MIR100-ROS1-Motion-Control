#!/bin/bash

# MIR1 ROS Network Configuration

export ROS_MASTER_URI=http://192.168.99.110:11311
export ROS_IP=192.168.99.115

echo "Connected to MIR1 ROS Master"
echo "ROS_MASTER_URI=$ROS_MASTER_URI"
echo "ROS_IP=$ROS_IP"
