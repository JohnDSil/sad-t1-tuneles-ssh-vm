#!/usr/bin/env bash
set -euo pipefail

DIR="/home/2asird/.gemini/antigravity/scratch/t1-tuneles-ssh-vm"
cd "$DIR"

# Exportar configuración SSH rápida de Vagrant
vagrant ssh-config > "$DIR/ssh_config"

vssh() {
  local host="$1"; shift
  ssh -F "$DIR/ssh_config" -o LogLevel=ERROR "$host" "$@"
}

# Comprobar nombres de interfaces de red en instancia_a e instancia_b
echo "=== Interfaces instancia_a ==="
vssh instancia_a "ip -4 -o addr show"
echo "=== Interfaces instancia_b ==="
vssh instancia_b "ip -4 -o addr show"

# Generar labsuser.pem en pc (usuario 2asird)
vssh pc "sudo -u 2asird bash -c '
  mkdir -p ~/Descargas ~/.ssh
  rm -f ~/Descargas/labsuser.pem ~/.ssh/labsuser.pem ~/.ssh/labsuser.pem.pub ~/.ssh/known_hosts
  ssh-keygen -t rsa -b 2048 -m PEM -N \"\" -C \"vockey-aws-learner-lab\" -f ~/Descargas/labsuser.pem >/dev/null
  mv ~/Descargas/labsuser.pem ~/.ssh/labsuser.pem
  mv ~/Descargas/labsuser.pem.pub ~/.ssh/labsuser.pem.pub
  chmod 400 ~/.ssh/labsuser.pem
  cat <<EOF > ~/.ssh/config
Host aws
    HostName 10.100.0.50
    User ubuntu
    IdentityFile ~/.ssh/labsuser.pem
    ServerAliveInterval 30
EOF
  chmod 600 ~/.ssh/config
'"

PUBKEY=$(vssh pc "sudo cat /home/2asird/.ssh/labsuser.pem.pub")

# Instalar clave autorizada en instancia_a e instancia_b
for h in instancia_a instancia_b; do
  vssh "$h" "sudo bash -c '
    mkdir -p /home/ubuntu/.ssh
    echo \"$PUBKEY\" > /home/ubuntu/.ssh/authorized_keys
    chown -R ubuntu:ubuntu /home/ubuntu/.ssh
    chmod 700 /home/ubuntu/.ssh
    chmod 600 /home/ubuntu/.ssh/authorized_keys
  '"
done

# Configurar sg-bastion en instancia_a (interfaz con 10.100.0.50)
vssh instancia_a "sudo bash -c '
  IFACE=\$(ip -4 -o addr show | awk \"/10\\.100\\.0\\.50/ {print \\\$2}\")
  echo \"sg-bastion en interfaz: \$IFACE\"
  iptables -F INPUT
  iptables -A INPUT -i \$IFACE -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
  iptables -A INPUT -i \$IFACE -s 10.100.0.10 -p tcp --dport 22 -j ACCEPT
  iptables -A INPUT -i \$IFACE -j DROP
'"

# Configurar sg-interno en instancia_b (interfaz con 172.31.16.20)
vssh instancia_b "sudo bash -c '
  IFACE=\$(ip -4 -o addr show | awk \"/172\\.31\\.16\\.20/ {print \\\$2}\")
  echo \"sg-interno en interfaz: \$IFACE\"
  iptables -F INPUT
  iptables -A INPUT -i \$IFACE -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
  iptables -A INPUT -i \$IFACE -s 172.31.16.10 -p tcp --dport 80 -j ACCEPT
  iptables -A INPUT -i \$IFACE -j DROP
'"

# Levantar servidor whatismyip en compi:8888
vssh compi "sudo pkill -f '[H]TTPServer' || true; nohup python3 -c '
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        ip = self.client_address[0] + \"\n\"
        self.send_response(200)
        self.send_header(\"Content-Type\", \"text/plain\")
        self.end_headers()
        self.wfile.write(ip.encode())
    def log_message(self, *args): pass
HTTPServer((\"0.0.0.0\", 8888), H).serve_forever()
' >/tmp/whatismyip.log 2>&1 </dev/null &"

# Iniciar entorno gráfico X11 (Xvfb + openbox) en pc para capturas reales de terminal y Firefox
vssh pc "sudo -u 2asird bash -c '
  pkill -x Xvfb || true
  pkill -x openbox || true
  sleep 0.5
  nohup Xvfb :99 -screen 0 1120x680x24 >/tmp/xvfb.log 2>&1 &
  sleep 1
  DISPLAY=:99 nohup openbox >/tmp/openbox.log 2>&1 &
  sleep 1
  DISPLAY=:99 xsetroot -solid \"#2e3440\"
  mkdir -p ~/.config/xfce4/terminal
  cat <<EOF > ~/.config/xfce4/terminal/terminalrc
[Configuration]
FontName=DejaVu Sans Mono 10.5
ColorForeground=#eceff4
ColorBackground=#1e222a
MiscDefaultGeometry=122x34
MiscMenubarDefault=FALSE
MiscScrollbarPosition=TERMINAL_SCROLLBAR_NONE
EOF
'"

echo "=== VMs CONFIGURADAS Y LISTAS PARA CAPTURAS REALES ==="
