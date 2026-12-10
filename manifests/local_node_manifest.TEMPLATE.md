> **LOCAL_ONLY_PC_I5_L4 — DILARANG PUSH KE GITHUB.**
> File ini adalah template. Isian aktual (hostname, IP Tailscale, email, token) wajib disimpan lokal di PC-i5 dan tidak boleh masuk repo.

```yaml
DOC_ID: MJD-REPO-001-CORE-LOCAL-MANIFEST-TEMPLATE
STATUS: TEMPLATE
MUTATION: PROHIBITED
SCOPE: Manifest node lokal PC-i5
```

| hostname | os | tailscale_ip | node_id | status_kontrak | label_bukti |
|---|---|---|---|---|---|
| `{{HOSTNAME_PC_I5}}` | `{{OS_PC_I5}}` | `{{TAILSCALE_IP_PC_I5}}` | `NODE-01-PC-I5` | `{{STATUS_KONTRAK}}` | `{{LABEL_BUKTI}}` |
| `{{HOSTNAME_Z83}}` | `{{OS_Z83}}` | `{{TAILSCALE_IP_Z83}}` | `NODE-02-Z83` | `{{STATUS_KONTRAK}}` | `{{LABEL_BUKTI}}` |
| `{{HOSTNAME_HP_MINI}}` | `{{OS_HP_MINI}}` | `{{TAILSCALE_IP_HP_MINI}}` | `NODE-03-HP-MINI` | `{{STATUS_KONTRAK}}` | `{{LABEL_BUKTI}}` |
| `{{HOSTNAME_VIVO_Y28}}` | `{{OS_VIVO_Y28}}` | `{{TAILSCALE_IP_VIVO_Y28}}` | `NODE-04-VIVO-Y28` | `UNKNOWN_PENDING_EVIDENCE` | `{{LABEL_BUKTI}}` |
| `{{HOSTNAME_INFINIX_X653C}}` | `{{OS_INFINIX_X653C}}` | `{{TAILSCALE_IP_INFINIX_X653C}}` | `NODE-05-INFINIX-X653C` | `LOCKED_CLOSED_NO_TOUCH` | `{{LABEL_BUKTI}}` |

Catatan:
* `madina` dan `v2352` berstatus `UNKNOWN_PENDING_EVIDENCE`.
* `NODE-05-INFINIX-X653C` berstatus `LOCKED_CLOSED_NO_TOUCH`.
* Tidak ada IP, email, token, atau credential nyata di file ini.