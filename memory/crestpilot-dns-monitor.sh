#!/bin/bash
# CrestPilot DNS Propagation Monitor
# Checks DNS every 5 minutes until Vercel migration completes

DOMAIN="crestpilotdigital.com"
WWW_DOMAIN="www.crestpilotdigital.com"
GODADDY_IP="13.248.243.5"
LOG_FILE="$HOME/.openclaw/workspace/memory/crestpilot-dns-log.txt"

echo "[$(date)] DNS Monitor Started for $DOMAIN" | tee -a "$LOG_FILE"

while true; do
  echo "" | tee -a "$LOG_FILE"
  echo "[$(date)] Checking DNS propagation..." | tee -a "$LOG_FILE"
  
  # Check apex domain A record
  APEX_IP=$(dig +short A "$DOMAIN" @8.8.8.8 | head -1)
  echo "  $DOMAIN A record: $APEX_IP" | tee -a "$LOG_FILE"
  
  # Check www CNAME
  WWW_CNAME=$(dig +short CNAME "$WWW_DOMAIN" @8.8.8.8 | head -1)
  echo "  $WWW_DOMAIN CNAME: $WWW_CNAME" | tee -a "$LOG_FILE"
  
  # Check if still on GoDaddy
  if echo "$APEX_IP" | grep -q "$GODADDY_IP"; then
    echo "  ⏳ Still on GoDaddy hosting - DNS not updated yet" | tee -a "$LOG_FILE"
  elif [ -z "$APEX_IP" ]; then
    echo "  ⚠️  No A record found - DNS may be propagating" | tee -a "$LOG_FILE"
  else
    echo "  ✅ DNS appears to have changed from GoDaddy!" | tee -a "$LOG_FILE"
    
    # Test HTTPS
    echo "  Testing HTTPS..." | tee -a "$LOG_FILE"
    HTTP_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -I "https://$DOMAIN" 2>&1)
    SERVER=$(curl -s -I "https://$DOMAIN" 2>&1 | grep -i "^server:" | cut -d: -f2- | xargs)
    
    echo "  HTTPS Status: $HTTP_STATUS" | tee -a "$LOG_FILE"
    echo "  Server: $SERVER" | tee -a "$LOG_FILE"
    
    if echo "$SERVER" | grep -qi "vercel"; then
      echo "" | tee -a "$LOG_FILE"
      echo "🎉 SUCCESS! Domain is now on Vercel!" | tee -a "$LOG_FILE"
      echo "  Final URL: https://$DOMAIN" | tee -a "$LOG_FILE"
      echo "  Server: $SERVER" | tee -a "$LOG_FILE"
      echo "" | tee -a "$LOG_FILE"
      break
    fi
  fi
  
  echo "  Next check in 5 minutes..." | tee -a "$LOG_FILE"
  sleep 300
done

echo "[$(date)] DNS Monitor Complete" | tee -a "$LOG_FILE"
