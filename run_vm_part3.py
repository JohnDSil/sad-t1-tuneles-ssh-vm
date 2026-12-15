#!/usr/bin/env python3
import time
from vm_capture import vssh, capture_terminal_real, capture_firefox_real

P_PC = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~\e[0m$ '

# ============================================================
# PARTE 3: Reenvío dinámico (-D): proxy SOCKS5 y fuga DNS
# ============================================================
vssh("pc", "sudo -u 2asird bash -c 'pkill -u 2asird -x ssh || true; ssh -f -N -o ExitOnForwardFailure=yes -D 9999 aws </dev/null >/dev/null 2>&1'", check=True)
time.sleep(1)

# 3.1 y 3.2: Terminal + Firefox real sin proxy y con proxy SOCKS5
script_31 = f"""#!/usr/bin/env bash
printf "{P_PC}ssh -N -D 9999 aws &\\n"
echo "[1] $(pgrep -u 2asird -f -- '-D 9999' | head -n1)"
echo
printf "{P_PC}ss -tlnp | grep 9999\\n"
ss -tlnp | grep 9999
echo
printf "{P_PC}curl -s http://10.100.0.20:8888   # IP sin proxy (pc-2asird)\\n"
curl -s http://10.100.0.20:8888
echo
printf "{P_PC}curl -s --socks5-hostname localhost:9999 http://10.100.0.20:8888   # IP con proxy (Instancia A)\\n"
curl -s --socks5-hostname localhost:9999 http://10.100.0.20:8888
echo
printf "{P_PC}curl -s --socks5-hostname localhost:9999 https://icanhazip.com   # Salida a Internet via A\\n"
curl -s -m 8 --socks5-hostname localhost:9999 https://icanhazip.com || echo "(sin salida externa)"
"""
capture_terminal_real("2asird@pc-2asird: ~ (Parte 3 - Proxy SOCKS5 -D 9999)", script_31, "cap10_ej31_32_socks_ip.png")

capture_firefox_real("http://10.100.0.20:8888", "cap11a_ej32_firefox_sin_proxy.png", proxy_mode="none", wait_sec=5)
capture_firefox_real("http://10.100.0.20:8888", "cap11b_ej32_firefox_con_proxy.png", proxy_mode="socks_dns_on", wait_sec=5)

# 3.3: Acceso al VPC privado (IP y DNS interno ec2.internal)
script_33 = f"""#!/usr/bin/env bash
printf "{P_PC}curl -s --socks5-hostname 127.0.0.1:9999 http://172.31.16.20\\n"
curl -s --socks5-hostname 127.0.0.1:9999 http://172.31.16.20
echo
printf "{P_PC}curl -s --socks5-hostname 127.0.0.1:9999 http://ip-172-31-16-20.ec2.internal   # Con Proxy DNS\\n"
curl -s --socks5-hostname 127.0.0.1:9999 http://ip-172-31-16-20.ec2.internal
echo
printf "{P_PC}curl -sS --socks5 127.0.0.1:9999 http://ip-172-31-16-20.ec2.internal   # Sin Proxy DNS (falla)\\n"
curl -sS --socks5 127.0.0.1:9999 http://ip-172-31-16-20.ec2.internal 2>&1 || true
"""
capture_terminal_real("2asird@pc-2asird: ~ (Parte 3 - Ejercicio 3.3 VPC y DNS interno)", script_33, "cap12_ej33_vpc_dns_interno.png")
capture_firefox_real("http://ip-172-31-16-20.ec2.internal", "cap13_ej33_firefox_instancia_b.png", proxy_mode="socks_dns_on", wait_sec=5)

# 3.4: Prueba REAL de fuga DNS con tcpdump port 53
script_34 = f"""#!/usr/bin/env bash
printf "{P_PC}sudo tcpdump -ni any port 53   # Caso 1: Proxy DNS ON (--socks5-hostname wikipedia.org / debian.org)\\n"
sudo timeout 5 tcpdump -ni any port 53 -l > /tmp/dns_on.txt 2>&1 &
TPID=$!
sleep 0.8
curl -s -o /dev/null -m 4 --socks5-hostname 127.0.0.1:9999 https://wikipedia.org || true
curl -s -o /dev/null -m 4 --socks5-hostname 127.0.0.1:9999 https://debian.org || true
wait $TPID || true
cat /tmp/dns_on.txt
echo
printf "{P_PC}sudo tcpdump -ni any port 53   # Caso 2: Proxy DNS OFF (--socks5 wikipedia.org / debian.org)\\n"
sudo timeout 5 tcpdump -ni any port 53 -l > /tmp/dns_off.txt 2>&1 &
TPID=$!
sleep 0.8
curl -s -o /dev/null -m 4 --socks5 127.0.0.1:9999 https://wikipedia.org || true
curl -s -o /dev/null -m 4 --socks5 127.0.0.1:9999 https://debian.org || true
wait $TPID || true
head -n 14 /tmp/dns_off.txt
tail -n 3 /tmp/dns_off.txt
"""
capture_terminal_real("2asird@pc-2asird: ~ (Parte 3 - Ejercicio 3.4 Fuga DNS con tcpdump)", script_34, "cap14_ej34_fuga_dns_tcpdump.png")

# Cerrar túnel -D 9999 y capturar error REAL en Firefox
vssh("pc", "sudo -u 2asird pkill -u 2asird -x ssh || true")
time.sleep(0.5)
capture_firefox_real("http://10.100.0.20:8888", "cap14b_ej32_firefox_tunel_cerrado.png", proxy_mode="socks_dns_on", wait_sec=5)

print("VM PARTE 3 COMPLETADA OK")
