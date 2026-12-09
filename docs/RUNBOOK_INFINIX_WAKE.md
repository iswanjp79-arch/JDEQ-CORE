# RUNBOOK: Wake Infinix via Z83 ADB

## Status
- Tailscale IP Infinix : <REDACTED_INFINIX_IP>
- SSH Port            : 8022
- ADB Path            : /usr/local/bin/mico-wake-infinix.sh
- Cron                : */5 * * * *

## Prosedur
1. Cek reachability: ping -c 2 <REDACTED_INFINIX_IP>
2. Jika unreachable, jalankan: sudo /usr/local/bin/mico-wake-infinix.sh
3. Verifikasi: ping -c 2 <REDACTED_INFINIX_IP>
4. Log: /var/log/mico-jdeq/WAKE_INFINIX.log
