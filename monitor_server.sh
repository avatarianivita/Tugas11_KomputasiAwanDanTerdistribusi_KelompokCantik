#!/bin/bash
# Script monitoring sederhana untuk instance Linux AWS EC2 (Tugas 11)

LOG_FILE="$HOME/ec2_monitor.log"
TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")

echo "==========================================" | tee -a "$LOG_FILE"
echo "Laporan Monitoring EC2 - $TIMESTAMP" | tee -a "$LOG_FILE"
echo "==========================================" | tee -a "$LOG_FILE"
echo "Hostname   : $(hostname)" | tee -a "$LOG_FILE"
echo "OS Version : $(grep PRETTY_NAME /etc/os-release | cut -d= -f2 | tr -d '\"')" | tee -a "$LOG_FILE"
echo "Uptime     : $(uptime -p)" | tee -a "$LOG_FILE"
echo "Memory     :" | tee -a "$LOG_FILE"
free -h | awk 'NR==1 || NR==2 {print "  " $0}' | tee -a "$LOG_FILE"
echo "Disk (/)   :" | tee -a "$LOG_FILE"
df -h / | awk 'NR==1 || NR==2 {print "  " $0}' | tee -a "$LOG_FILE"
echo "Status selesai dicatat ke $LOG_FILE"
