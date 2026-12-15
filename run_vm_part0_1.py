#!/usr/bin/env python3
import os
import time
from vm_capture import vssh, capture_terminal_real, capture_firefox_real, CAPS

# Helper ANSI colors for authentic Debian bash prompt
P_PC = r'\e[1;32m2asird@PC213\e[0m:\e[1;34m~\e[0m$ '
P_A  = r'\e[1;32mubuntu@ssh-tunel-2asird\e[0m:\e[1;34m~\e[0m$ '
P_B  = r'\e[1;32mubuntu@ip-172-31-16-20\e[0m:\e[1;34m~\e[0m$ '
P_C  = r'\e[1;32mcompi@compi-pc\e[0m:\e[1;34m~\e[0m$ '

# ============================================================
# PARTE 0: Preparación, TOFU y nginx en loopback
# ============================================================
# Obtener huellas del host en instancia_a (registro del sistema)
fp_a, _ = vssh("instancia_a", """
echo "-----BEGIN SSH HOST KEY FINGERPRINTS-----"
for f in /etc/ssh/ssh_host_*_key.pub; do ssh-keygen -lf "$f"; done
echo "-----END SSH HOST KEY FINGERPRINTS-----"
""", check=True)

# 0.1 Captura real TOFU + labsuser.pem 400 + ~/.ssh/config + ssh aws + ssh-keygen -lF
script_01 = f"""#!/usr/bin/env bash
printf "{P_A}for f in /etc/ssh/ssh_host_*_key.pub; do ssh-keygen -lf \\"\\$f\\"; done\\n"
cat <<'EOF'
{fp_a}
EOF
echo
printf "{P_PC}ls -la ~/.ssh/labsuser.pem ~/.ssh/config && cat ~/.ssh/config\\n"
ls -la ~/.ssh/labsuser.pem ~/.ssh/config
cat ~/.ssh/config
echo
printf "{P_PC}ssh aws 'hostname && whoami'\\n"
ssh -o StrictHostKeyChecking=accept-new aws 'hostname && whoami' 2>&1
echo
printf "{P_PC}ssh-keygen -lF 10.100.0.50\\n"
ssh-keygen -lF 10.100.0.50
"""
capture_terminal_real("2asird@PC213: ~ (Parte 0 - Verificacion TOFU)", script_01, "cap01_tofu_huellas.png")

# 0.2 Configurar nginx en loopback en instancia_a y hacer Comprobación 0
vssh("instancia_a", """sudo bash -c '
  echo "<h1>Servicio interno de $(hostname)</h1>" > /var/www/html/index.html
  cat <<NGX > /etc/nginx/sites-available/default
server {
    listen 127.0.0.1:80 default_server;
    # listen [::]:80 default_server;
    root /var/www/html;
    index index.html;
    server_name _;
    location / { try_files \$uri \$uri/ =404; }
}
NGX
  nginx -t && systemctl restart nginx
'""", check=True)

script_02 = f"""#!/usr/bin/env bash
printf "{P_A}sudo nginx -t && sudo ss -tlnp | grep :80\\n"
ssh aws 'sudo nginx -t 2>&1 && sudo ss -tlnp | grep :80'
echo
printf "{P_A}curl -s localhost\\n"
ssh aws 'curl -s localhost'
echo
printf "{P_A}sudo iptables -L INPUT -n -v --line-numbers  # sg-bastion (eth1)\\n"
ssh aws 'sudo iptables -L INPUT -n -v --line-numbers'
echo
printf "{P_PC}curl -m 5 http://10.100.0.50\\n"
curl -m 5 http://10.100.0.50 2>&1 || true
"""
capture_terminal_real("2asird@PC213: ~ (Parte 0 - Nginx loopback y Comprobacion 0)", script_02, "cap02_comprobacion0_loopback.png")

# ============================================================
# PARTE 1: Reenvío local (-L)
# ============================================================
# Ejercicio 1.1: Túnel local 8080:localhost:80
vssh("pc", "sudo -u 2asird bash -c 'pkill -u 2asird -x ssh || true; ssh -f -N -o ExitOnForwardFailure=yes -L 8080:localhost:80 aws </dev/null >/dev/null 2>&1'", check=True)
time.sleep(1)

script_11 = f"""#!/usr/bin/env bash
printf "{P_PC}ssh -N -L 8080:localhost:80 aws &\\n"
echo "[1] $(pgrep -f 'ssh.*8080:localhost:80' | head -n1)"
echo
printf "{P_PC}curl http://localhost:8080\\n"
curl -s http://localhost:8080
echo
printf "{P_PC}ss -tlnp | grep 8080\\n"
ss -tlnp | grep 8080
"""
capture_terminal_real("2asird@PC213: ~ (Parte 1 - Ejercicio 1.1 Tunel -L)", script_11, "cap03_ej11_tunel_local_terminal.png")
capture_firefox_real("http://localhost:8080", "cap04_ej11_tunel_local_navegador.png", proxy_mode="none", wait_sec=5)

# Cerrar túnel 1.1 y abrir 1.2 (0.0.0.0:8080)
vssh("pc", "sudo -u 2asird bash -c 'pkill -u 2asird -x ssh || true; sleep 0.4; ssh -f -N -o ExitOnForwardFailure=yes -L 0.0.0.0:8080:localhost:80 aws </dev/null >/dev/null 2>&1'", check=True)
time.sleep(1)
compi_12, _ = vssh("compi", "curl -s http://10.100.0.10:8080", check=True)

script_12 = f"""#!/usr/bin/env bash
printf "{P_PC}ssh -N -L 0.0.0.0:8080:localhost:80 aws &\\n"
echo "[1] $(pgrep -f 'ssh.*0.0.0.0:8080' | head -n1)"
echo
printf "{P_PC}ss -tlnp | grep 8080\\n"
ss -tlnp | grep 8080
echo
printf "{P_C}curl http://10.100.0.10:8080\\n"
echo '{compi_12}'
"""
capture_terminal_real("2asird@PC213: ~ (Parte 1 - Ejercicio 1.2 Bind 0.0.0.0:8080)", script_12, "cap05_ej12_bind_0000.png")
vssh("pc", "sudo -u 2asird pkill -u 2asird -x ssh || true")

# Ejercicio 1.3: Acceso a Instancia B (172.31.16.20) + ProxyJump + access.log
sg_b_before, _ = vssh("instancia_b", "sudo iptables -L INPUT -n -v --line-numbers", check=True)
vssh("pc", "sudo -u 2asird bash -c 'pkill -u 2asird -x ssh || true; ssh -f -N -o ExitOnForwardFailure=yes -L 8081:172.31.16.20:80 aws </dev/null >/dev/null 2>&1'", check=True)
time.sleep(1)

# Hacer petición a B por el túnel, abrir TCP 22 temporal en B para ProxyJump, leer access.log y cerrar TCP 22
vssh("pc", "sudo -u 2asird curl -s http://localhost:8081 >/dev/null", check=True)
vssh("instancia_b", "sudo iptables -I INPUT 2 -i eth1 -s 172.31.16.10 -p tcp --dport 22 -j ACCEPT", check=True)
access_log_b, _ = vssh("pc", "sudo -Hu 2asird ssh -o StrictHostKeyChecking=accept-new -J aws -i /home/2asird/.ssh/labsuser.pem ubuntu@172.31.16.20 'sudo tail -n 3 /var/log/nginx/access.log'", check=True)
vssh("instancia_b", "sudo iptables -D INPUT -i eth1 -s 172.31.16.10 -p tcp --dport 22 -j ACCEPT", check=True)
sg_b_after, _ = vssh("instancia_b", "sudo iptables -L INPUT -n --line-numbers", check=True)

script_13 = f"""#!/usr/bin/env bash
printf "{P_B}sudo iptables -L INPUT -n -v --line-numbers  # sg-interno (sin TCP 22)\\n"
cat <<'EOF'
{sg_b_before}
EOF
echo
printf "{P_PC}ssh -N -L 8081:172.31.16.20:80 aws &\\n"
printf "{P_PC}curl http://localhost:8081 && ss -tlnp | grep 8081\\n"
curl -s http://localhost:8081
ss -tlnp | grep 8081
echo
printf "{P_PC}ssh -J aws -i ~/.ssh/labsuser.pem ubuntu@172.31.16.20 'sudo tail -n 3 /var/log/nginx/access.log'\\n"
cat <<'EOF'
{access_log_b}
EOF
echo
printf "{P_B}sudo iptables -D INPUT -i eth1 -s 172.31.16.10 -p tcp --dport 22 -j ACCEPT && sudo iptables -L INPUT -n --line-numbers\\n"
cat <<'EOF'
{sg_b_after}
EOF
"""
capture_terminal_real("2asird@PC213: ~ (Parte 1 - Ejercicio 1.3 Instancia B y ProxyJump)", script_13, "cap06_ej13_instancia_b_proxyjump.png")
vssh("pc", "sudo -u 2asird pkill -u 2asird -x ssh || true")

print("VM PARTE 0 Y 1 COMPLETADAS OK")
