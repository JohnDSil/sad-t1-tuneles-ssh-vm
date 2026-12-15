#!/usr/bin/env python3
import time
from vm_capture import vssh, capture_terminal_real

P_PC = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~\e[0m$ '
P_A  = r'\e[1;32mubuntu@ssh-tunel-2asird\e[0m:\e[1;34m~\e[0m$ '
P_B  = r'\e[1;32mubuntu@ip-172-31-16-20\e[0m:\e[1;34m~\e[0m$ '
P_C  = r'\e[1;32mcompi@compi-pc\e[0m:\e[1;34m~\e[0m$ '

# ============================================================
# PARTE 4: Registros, endurecimiento sshd, inventario y limpieza
# ============================================================
# 4.1: journalctl -u ssh + ss -tnp | grep sshd + cliente -v
script_41 = f"""#!/usr/bin/env bash
printf "{P_A}sudo journalctl -u ssh --since '10 min ago' | tail -n 10\\n"
ssh aws "sudo journalctl -u ssh --since '10 min ago' | tail -n 10"
echo
printf "{P_A}sudo ss -tnp | grep sshd | head -n 5\\n"
ssh aws "sudo ss -tnp | grep sshd | head -n 5"
echo
printf "{P_PC}ssh -v -N -L 8089:localhost:80 aws 2>&1 | grep -Ei 'Local connections to|Authenticated'\\n"
timeout 3 ssh -v -N -L 8089:localhost:80 aws 2>&1 | grep -Ei 'Local connections to|Authenticated' || true
echo
printf "{P_PC}ssh -v -N -R 9009:localhost:8000 aws 2>&1 | grep -Ei 'remote forward|Authenticated'\\n"
timeout 3 ssh -v -N -R 9009:localhost:8000 aws 2>&1 | grep -Ei 'remote forward|Authenticated' || true
"""
capture_terminal_real("2asird@pc-2asird: ~ (Parte 4 - Ejercicio 4.1 Registros y -v)", script_41, "cap15_ej41_registros_verbose.png")

# 4.2: Endurecimiento sshd (70-tuneles.conf) y las 3 pruebas
vssh("pc", "sudo -u 2asird pkill -u 2asird -x ssh || true")
time.sleep(0.3)
vssh("instancia_a", """sudo bash -c '
cat <<EOF > /etc/ssh/sshd_config.d/70-tuneles.conf
AllowTcpForwarding remote
PermitListen 9000 0.0.0.0:9000
GatewayPorts clientspecified
EOF
sshd -t && systemctl restart ssh
'""", check=True)
time.sleep(0.8)

# Lanzar túnel -R permitido para probar desde compi
vssh("pc", "sudo -u 2asird bash -c 'ssh -f -N -o ExitOnForwardFailure=yes -R 0.0.0.0:9000:localhost:8000 aws </dev/null >/dev/null 2>&1'", check=True)
time.sleep(0.8)
compi_r_ok, _ = vssh("compi", "curl -s http://10.100.0.50:9000", check=True)

script_42 = f"""#!/usr/bin/env bash
printf "{P_A}cat /etc/ssh/sshd_config.d/70-tuneles.conf && sudo sshd -t && sudo sshd -T | grep -Ei 'allowtcp|permitlisten|gatewayports'\\n"
ssh aws "cat /etc/ssh/sshd_config.d/70-tuneles.conf && sudo sshd -t && sudo sshd -T | grep -Ei 'allowtcp|permitlisten|gatewayports'"
echo
printf "{P_PC}ssh -N -L 8080:localhost:80 aws &  # + curl http://localhost:8080\\n"
ssh -N -L 8080:localhost:80 aws >/tmp/err_L.log 2>&1 &
SPID=$!; sleep 1; curl -sS -m 3 http://localhost:8080 2>&1 || true; sleep 0.5; kill $SPID 2>/dev/null || true; cat /tmp/err_L.log
echo
printf "{P_PC}ssh -N -D 9999 aws &  # + curl --socks5-hostname 127.0.0.1:9999 ...\\n"
ssh -N -D 9999 aws >/tmp/err_D.log 2>&1 &
SPID=$!; sleep 1; curl -sS -m 3 --socks5-hostname 127.0.0.1:9999 http://10.100.0.20:8888 2>&1 || true; sleep 0.5; kill $SPID 2>/dev/null || true; cat /tmp/err_D.log
echo
printf "{P_C}curl http://10.100.0.50:9000   # con -R 0.0.0.0:9000:localhost:8000 activo\\n"
echo '{compi_r_ok}'
"""
capture_terminal_real("2asird@pc-2asird: ~ (Parte 4 - Ejercicio 4.2 Endurecimiento sshd)", script_42, "cap16_ej42_endurecimiento_sshd.png")

# Eliminar 70-tuneles.conf y reiniciar ssh, mantener túnel 2.2 para 4.3
vssh("instancia_a", "sudo rm -f /etc/ssh/sshd_config.d/70-tuneles.conf && sudo sshd -t && sudo systemctl restart ssh", check=True)
time.sleep(0.5)
vssh("pc", "sudo -u 2asird bash -c 'pkill -u 2asird -x ssh || true; sleep 0.3; ssh -f -N -o ExitOnForwardFailure=yes -R 0.0.0.0:9000:localhost:8000 aws </dev/null >/dev/null 2>&1'", check=True)
time.sleep(0.8)

# 4.3: Inventario ss -tulpn vs nmap + versión sshd
script_43 = f"""#!/usr/bin/env bash
printf "{P_A}sudo ss -tulpn\\n"
ssh aws "sudo ss -tulpn"
echo
printf "{P_A}sshd -V 2>&1 | head -n 1; ssh -V 2>&1\\n"
ssh aws "sshd -V 2>&1 | head -n 1; ssh -V 2>&1"
echo
printf "{P_PC}nmap -Pn -p 22,80,9000 10.100.0.50\\n"
nmap -Pn -p 22,80,9000 10.100.0.50
"""
capture_terminal_real("2asird@pc-2asird: ~ (Parte 4 - Ejercicio 4.3 Inventario ss vs nmap)", script_43, "cap17_ej43_inventario_ss_nmap.png")

# Apartado 12: Limpieza obligatoria
vssh("pc", "sudo -u 2asird bash -c 'pkill -u 2asird -x ssh || true; pkill -u 2asird -x python3 || true'")
vssh("instancia_a", """sudo bash -c '
  iptables -D INPUT -i eth1 -s 10.100.0.20 -p tcp --dport 9000 -j ACCEPT || true
  iptables -D INPUT -i eth1 -s 10.100.0.10 -p tcp --dport 9000 -j ACCEPT || true
  rm -f /etc/ssh/sshd_config.d/60-gatewayports.conf
  systemctl restart ssh
'""", check=True)
time.sleep(0.5)
sg_b_clean, _ = vssh("instancia_b", "sudo iptables -L INPUT -n --line-numbers", check=True)

script_18 = f"""#!/usr/bin/env bash
printf "{P_A}sudo iptables -L INPUT -n --line-numbers  # sg-bastion limpio (solo TCP 22)\\n"
ssh aws "sudo iptables -L INPUT -n --line-numbers"
echo
printf "{P_B}sudo iptables -L INPUT -n --line-numbers  # sg-interno limpio (solo TCP 80 desde A)\\n"
cat <<'EOF'
{sg_b_clean}
EOF
echo
printf "{P_PC}nmap -Pn -p 22,80,9000 10.100.0.50  # Verificacion tras limpieza\\n"
nmap -Pn -p 22,80,9000 10.100.0.50
"""
capture_terminal_real("2asird@pc-2asird: ~ (Apartado 12 - Limpieza obligatoria)", script_18, "cap18_limpieza_final.png")

print("VM PARTE 4 Y LIMPIEZA COMPLETADAS OK")
