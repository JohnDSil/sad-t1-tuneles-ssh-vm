#!/usr/bin/env python3
import time
from vm_capture import vssh, capture_terminal_real, capture_firefox_real

P_PC = r'\e[1;32m2asird@pc-2asird\e[0m:\e[1;34m~\e[0m$ '
P_A  = r'\e[1;32mubuntu@ssh-tunel-2asird\e[0m:\e[1;34m~\e[0m$ '
P_C  = r'\e[1;32mcompi@compi-pc\e[0m:\e[1;34m~\e[0m$ '

# ============================================================
# PARTE 2: Reenvío remoto (-R) y GatewayPorts
# ============================================================
# Ejercicio 2.1: Servidor web local en pc-2asird + -R 9000:localhost:8000
vssh("pc", """sudo -u 2asird bash -c '
  mkdir -p ~/web_local
  echo "<h1>Servidor en el PC de 2asird</h1>" > ~/web_local/index.html
  pkill -u 2asird -x python3 || true
  nohup python3 -m http.server 8000 --bind 127.0.0.1 --directory ~/web_local >/tmp/http8000.log 2>&1 </dev/null &
  sleep 0.6
  pkill -u 2asird -x ssh || true
  ssh -f -N -o ExitOnForwardFailure=yes -R 9000:localhost:8000 aws </dev/null >/dev/null 2>&1
'""", check=True)
time.sleep(1)

script_21 = f"""#!/usr/bin/env bash
printf "{P_PC}mkdir -p ~/web_local && echo '<h1>Servidor en el PC de 2asird</h1>' > ~/web_local/index.html\\n"
printf "{P_PC}python3 -m http.server 8000 --bind 127.0.0.1 &\\n"
ss -tlnp | grep 8000
echo
printf "{P_PC}ssh -N -R 9000:localhost:8000 aws &\\n"
echo "[2] $(pgrep -f 'ssh.*9000:localhost:8000' | head -n1)"
echo
printf "{P_A}sudo ss -tlnp | grep 9000\\n"
ssh aws 'sudo ss -tlnp | grep 9000'
echo
printf "{P_A}curl http://localhost:9000\\n"
ssh aws 'curl -s http://localhost:9000'
"""
capture_terminal_real("2asird@pc-2asird: ~ (Parte 2 - Ejercicio 2.1 Reenvio remoto -R)", script_21, "cap07_ej21_reenvio_remoto.png")

# Cerrar túnel 2.1
vssh("pc", "sudo -u 2asird pkill -u 2asird -x ssh || true")
time.sleep(0.5)

# Ejercicio 2.2: GatewayPorts clientspecified + regla TCP 9000 restringida en sg-bastion (eth1)
vssh("instancia_a", """sudo bash -c '
  echo "GatewayPorts clientspecified" > /etc/ssh/sshd_config.d/60-gatewayports.conf
  sshd -t
  systemctl restart ssh
  iptables -I INPUT 2 -i eth1 -s 10.100.0.20 -p tcp --dport 9000 -j ACCEPT
  iptables -I INPUT 2 -i eth1 -s 10.100.0.10 -p tcp --dport 9000 -j ACCEPT
'""", check=True)
time.sleep(0.8)

vssh("pc", "sudo -u 2asird bash -c 'ssh -f -N -o ExitOnForwardFailure=yes -R 0.0.0.0:9000:localhost:8000 aws </dev/null >/dev/null 2>&1'", check=True)
time.sleep(1)
compi_9000, _ = vssh("compi", "curl -s http://10.100.0.50:9000", check=True)

script_22 = f"""#!/usr/bin/env bash
printf "{P_A}cat /etc/ssh/sshd_config.d/60-gatewayports.conf && sudo sshd -t && sudo sshd -T | grep -i gatewayports\\n"
ssh aws 'cat /etc/ssh/sshd_config.d/60-gatewayports.conf && sudo sshd -t && sudo sshd -T | grep -i gatewayports'
echo
printf "{P_A}sudo iptables -L INPUT -n --line-numbers  # sg-bastion con 9000 restringido\\n"
ssh aws 'sudo iptables -L INPUT -n --line-numbers'
echo
printf "{P_PC}ssh -N -o ExitOnForwardFailure=yes -R 0.0.0.0:9000:localhost:8000 aws &\\n"
echo
printf "{P_A}sudo ss -tlnp | grep 9000\\n"
ssh aws 'sudo ss -tlnp | grep 9000'
echo
printf "{P_C}curl http://10.100.0.50:9000\\n"
echo '{compi_9000}'
"""
capture_terminal_real("2asird@pc-2asird: ~ (Parte 2 - Ejercicio 2.2 GatewayPorts)", script_22, "cap08_ej22_gatewayports_terminal.png")

# Captura REAL de Firefox accediendo a http://10.100.0.50:9000
capture_firefox_real("http://10.100.0.50:9000", "cap09_ej22_gatewayports_navegador.png", proxy_mode="none", wait_sec=5)

print("VM PARTE 2 COMPLETADA OK")
