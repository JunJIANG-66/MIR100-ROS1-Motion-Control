#!/bin/bash

# MIR2 ROS Network Configuration

export ROS_MASTER_URI=http://192.168.99.120:11311
export ROS_IP=192.168.99.115

echo "Connected to MIR2 ROS Master"
echo "ROS_MASTER_URI=$ROS_MASTER_URI"
echo "ROS_IP=$ROS_IP"
