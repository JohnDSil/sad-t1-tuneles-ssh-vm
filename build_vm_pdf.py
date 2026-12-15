#!/usr/bin/env python3
import os
import subprocess

BASE = "/home/2asird/.gemini/antigravity/scratch/t1-tuneles-ssh-vm"
CAPS = os.path.join(BASE, "capturas")
DIAGS = "/home/2asird/.gemini/antigravity/scratch/t1-tuneles-ssh/diagramas"
HTML_OUT = os.path.join(BASE, "T1_Tuneles_SSH_2asird_VM.html")
PDF_OUT = os.path.join(BASE, "T1_Tuneles_SSH_2asird_VM.pdf")


def read_svg(name):
    with open(os.path.join(DIAGS, name), "r", encoding="utf-8") as f:
        return f.read()


def img(name, caption):
    path = os.path.join(CAPS, name)
    return f"""
    <figure class="fig">
      <img src="file://{path}" alt="{caption}">
      <figcaption>{caption}</figcaption>
    </figure>
    """


def img_pair(name1, cap1, name2, cap2):
    p1 = os.path.join(CAPS, name1)
    p2 = os.path.join(CAPS, name2)
    return f"""
    <div class="pair">
      <figure class="fig">
        <img src="file://{p1}" alt="{cap1}">
        <figcaption>{cap1}</figcaption>
      </figure>
      <figure class="fig">
        <img src="file://{p2}" alt="{cap2}">
        <figcaption>{cap2}</figcaption>
      </figure>
    </div>
    """


html_doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>T1 · Túneles SSH (-L, -R y -D) — Memoria Técnica (Máquinas Virtuales Debian)</title>
<style>
  @page {{
    size: A4;
    margin: 15mm 14mm 16mm 14mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'DejaVu Sans', Arial, sans-serif;
    font-size: 9.6pt;
    line-height: 1.46;
    color: #1e293b;
    margin: 0;
    padding: 0;
  }}
  .cover {{
    page-break-after: always;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 7mm 6mm;
    border: 2px solid #1e3a8a;
    border-radius: 10px;
    background: linear-gradient(180deg, #eff6ff 0%, #ffffff 32%);
  }}
  .cover-top {{
    border-bottom: 3px solid #1d4ed8;
    padding-bottom: 7px;
  }}
  .badge-mod {{
    display: inline-block;
    background: #1d4ed8;
    color: #fff;
    font-size: 8.2pt;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 4px;
    letter-spacing: 0.4px;
    margin-bottom: 6px;
  }}
  .cover h1 {{
    font-size: 19pt;
    color: #0f172a;
    margin: 3px 0 4px 0;
    line-height: 1.18;
  }}
  .cover .subtitle {{
    font-size: 10pt;
    color: #334155;
    margin-bottom: 8px;
  }}
  .meta-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0;
    font-size: 8.5pt;
  }}
  .meta-table th, .meta-table td {{
    border: 1px solid #cbd5e1;
    padding: 4.5px 7px;
    text-align: left;
  }}
  .meta-table th {{
    background: #f1f5f9;
    width: 28%;
    color: #0f172a;
  }}
  .ce-pill {{
    display: inline-block;
    font-size: 7.8pt;
    font-weight: 700;
    padding: 2px 6px;
    border-radius: 4px;
    margin-left: 5px;
    vertical-align: middle;
  }}
  .ce-c {{ background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }}
  .ce-f {{ background: #dcfce7; color: #166534; border: 1px solid #86efac; }}
  .ce-h {{ background: #dbeafe; color: #1e40af; border: 1px solid #93c5fd; }}
  h2 {{
    font-size: 13.5pt;
    color: #1e3a8a;
    border-bottom: 2px solid #1d4ed8;
    padding-bottom: 4px;
    margin-top: 18px;
    margin-bottom: 9px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.8pt;
    color: #0f172a;
    margin-top: 12px;
    margin-bottom: 5px;
    page-break-after: avoid;
  }}
  p {{ margin: 4px 0 7px 0; text-align: justify; }}
  ul, ol {{ margin: 4px 0 8px 18px; padding: 0; }}
  li {{ margin-bottom: 3px; }}
  code {{
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 8.4pt;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0f172a;
  }}
  pre {{
    font-family: 'DejaVu Sans Mono', monospace;
    font-size: 8.3pt;
    background: #0f172a;
    color: #e2e8f0;
    padding: 9px 11px;
    border-radius: 6px;
    overflow-x: auto;
    margin: 7px 0 9px 0;
    page-break-inside: avoid;
  }}
  .fig {{
    margin: 8px 0 10px 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  .fig img {{
    max-width: 100%;
    height: auto;
    border: 1px solid #94a3b8;
    border-radius: 5px;
    box-shadow: 0 2px 6px rgba(15,23,42,0.14);
  }}
  .fig figcaption {{
    font-size: 8.3pt;
    color: #475569;
    margin-top: 4px;
    font-style: italic;
  }}
  .pair {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    page-break-inside: avoid;
  }}
  .diagram-box {{
    margin: 8px 0 10px 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  .diagram-box svg {{
    max-width: 100%;
    height: auto;
  }}
  .qa-box {{
    background: #f8fafc;
    border-left: 4px solid #2563eb;
    padding: 7px 11px;
    margin: 7px 0 10px 0;
    border-radius: 0 6px 6px 0;
    page-break-inside: avoid;
  }}
  .qa-box strong {{ color: #1e3a8a; }}
  .callout {{
    background: #fefce8;
    border: 1px solid #fde047;
    border-left: 4px solid #ca8a04;
    padding: 8px 11px;
    border-radius: 6px;
    margin: 9px 0;
    page-break-inside: avoid;
  }}
  table.std {{
    width: 100%;
    border-collapse: collapse;
    margin: 6px 0 10px 0;
    font-size: 8.3pt;
    page-break-inside: avoid;
  }}
  table.std th, table.std td {{
    border: 1px solid #cbd5e1;
    padding: 4.5px 6px;
    text-align: left;
    vertical-align: top;
  }}
  table.std th {{
    background: #1e3a8a;
    color: #ffffff;
  }}
  table.std tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  .pb {{ page-break-before: always; }}
</style>
</head>
<body>

<!-- ==================== PORTADA ==================== -->
<div class="cover">
  <div>
    <div class="cover-top">
      <div class="badge-mod">2.º ASIR · SEGURIDAD Y ALTA DISPONIBILIDAD (SAD) · UT2 · RA2</div>
      <h1>T1 · Túneles SSH (<code>-L</code>, <code>-R</code> y <code>-D</code>) en entorno virtualizado</h1>
      <div class="subtitle">Memoria técnica completa con capturas reales de máquinas virtuales Debian 12 (VirtualBox), diagramas, respuestas razonadas e inventario</div>
    </div>

    <table class="meta-table">
      <tr><th>Alumno / Usuario</th><td><code>2asird</code></td></tr>
      <tr><th>Fecha de realización</th><td>15 de diciembre de 2026</td></tr>
      <tr><th>Entorno virtualizado</th><td>4 máquinas virtuales reales en <b>VirtualBox</b> (Debian 12 Bookworm desplegadas con Vagrant): PC cliente con escritorio X11/Openbox, <code>xfce4-terminal</code> y <b>Mozilla Firefox ESR</b> (<code>t1-pc-2asird</code>), equipo compañero (<code>t1-compi-pc</code>), Instancia A bastión (<code>t1-instancia-a</code>) e Instancia B privada (<code>t1-instancia-b</code>) en red interna VPC aislada.</td></tr>
      <tr><th>Criterios evaluados</th><td>
        <span class="ce-pill ce-c">CE c</span> Anatomía de ataques y contramedidas &nbsp;
        <span class="ce-pill ce-f">CE f</span> Cifrado, firmas y túneles SSH &nbsp;
        <span class="ce-pill ce-h">CE h</span> Inventario, control y endurecimiento de servicios
      </td></tr>
    </table>

    <h3 style="margin-top:6px;">Topología de red de las máquinas virtuales (VirtualBox)</h3>
    <table class="std">
      <tr>
        <th>VM VirtualBox</th>
        <th>SO / Usuario</th>
        <th>Red pública (<code>t1_internet</code>)</th>
        <th>Red VPC privada (<code>t1_vpc</code>)</th>
        <th>Cortafuegos (<code>iptables</code> ≈ SG)</th>
      </tr>
      <tr>
        <td><b>t1-pc-2asird</b> (<code>pc-2asird</code>)</td>
        <td>Debian 12 · <code>2asird</code></td>
        <td><code>10.100.0.10/24</code></td>
        <td><i>Sin interfaz en VPC</i></td>
        <td>OpenSSH, Firefox ESR, nmap, tcpdump</td>
      </tr>
      <tr>
        <td><b>t1-compi-pc</b> (<code>compi-pc</code>)</td>
        <td>Debian 12 · <code>compi</code></td>
        <td><code>10.100.0.20/24</code></td>
        <td><i>Sin interfaz en VPC</i></td>
        <td>Pruebas externas y servidor IP <code>:8888</code></td>
      </tr>
      <tr>
        <td><b>t1-instancia-a</b> (<code>ssh-tunel-2asird</code>)</td>
        <td>Debian 12 · <code>ubuntu</code></td>
        <td><code>10.100.0.50/24</code> (<code>eth1</code>)</td>
        <td><code>172.31.16.10/24</code> (<code>eth2</code>)</td>
        <td><code>sg-bastion</code> en <code>eth1</code>: solo TCP 22 desde <code>10.100.0.10</code></td>
      </tr>
      <tr>
        <td><b>t1-instancia-b</b> (<code>ip-172-31-16-20</code>)</td>
        <td>Debian 12 · <code>ubuntu</code></td>
        <td><i>Sin IP pública</i></td>
        <td><code>172.31.16.20/24</code> (<code>eth1</code>)<br><code>ip-172-31-16-20.ec2.internal</code></td>
        <td><code>sg-interno</code> en <code>eth1</code>: solo TCP 80 desde <code>172.31.16.10</code></td>
      </tr>
    </table>

    <h3 style="margin-top:6px;">Mapa de evidencias por Criterio de Evaluación (Rúbrica)</h3>
    <table class="std">
      <tr><th>Criterio</th><th>Apartados y evidencias reales incluidas</th></tr>
      <tr>
        <td><span class="ce-pill ce-c">CE c</span></td>
        <td>Apartado 4 (Ej. 3.1–3.2 IP de salida en terminal y Firefox ESR con/sin proxy; Ej. 3.4 captura real de fuga DNS con <code>tcpdump</code>; análisis de ataques neutralizados y límites del túnel) y Pregunta P12 (análisis de <code>-R</code> como evasión perimetral y contramedidas).</td>
      </tr>
      <tr>
        <td><span class="ce-pill ce-f">CE f</span></td>
        <td>Apartado 1 (permisos <code>400</code> en <code>labsuser.pem</code> y verificación TOFU de huella ED25519), Apartado 2 (túneles <code>-L</code> 1.1, 1.2, 1.3), Apartado 3 (túnel <code>-R</code> 2.1), Apartado 4 (proxy <code>-D</code> 3.1–3.3 en Firefox ESR), Diagramas 1.1/1.3/2.2/3.1 y Preguntas P1, P3, P7, P8, P15.</td>
      </tr>
      <tr>
        <td><span class="ce-pill ce-h">CE h</span></td>
        <td>Apartado 1 (<code>sg-bastion</code> mínimo, <code>nginx</code> en <code>127.0.0.1:80</code>), Apartado 2 (<code>sg-interno</code>), Apartado 3 (<code>GatewayPorts</code> antes/después), Apartado 5 (<code>journalctl -u ssh</code>, endurecimiento <code>70-tuneles.conf</code> con 3 pruebas, contraste <code>ss</code> vs <code>nmap</code>, ficha de inventario) y Apartado 6 (limpieza verificada).</td>
      </tr>
    </table>
  </div>
</div>

<!-- ==================== PARTE 0 ==================== -->
<h2>1. Parte 0 — Preparación del entorno, TOFU y servicio interno <span class="ce-pill ce-f">CE f</span><span class="ce-pill ce-h">CE h</span></h2>

<h3>1.1 Clave privada, <code>~/.ssh/config</code> y verificación TOFU (3.2 y 3.3)</h3>
<p>En la máquina virtual cliente <code>pc-2asird</code> se almacena la clave privada <code>~/.ssh/labsuser.pem</code> con permisos estrictos <code>400</code> y se configura <code>~/.ssh/config</code> con el alias <code>aws</code> hacia la Instancia A (<code>10.100.0.50</code>) y <code>ServerAliveInterval 30</code>.</p>
<p>Para aplicar correctamente el modelo <b>TOFU (Trust On First Use)</b> sin aceptar claves a ciegas, se contrasta la huella pública ED25519 del registro del sistema de la Instancia A (<code>SHA256:XtJK3JpGL/kLDY2wa12y0MmHizSm70/cW9zFmRNCZ5U</code>) con la huella registrada en <code>~/.ssh/known_hosts</code> mediante <code>ssh-keygen -lF 10.100.0.50</code>. Ambas coinciden exactamente, garantizando la autenticidad del servidor.</p>
{img("cap01_tofu_huellas.png", "Captura 01 (CE f) — Captura real en VM Debian: comparación TOFU de huellas ED25519, permisos 400 de labsuser.pem y ~/.ssh/config.")}

<h3>1.2 Servicio interno <code>nginx</code> en loopback y Comprobación 0 (3.4)</h3>
<p>En la Instancia A se restringe <code>nginx</code> a <code>127.0.0.1:80</code> y se aplica <code>sg-bastion</code> en la interfaz pública <code>eth1</code> (política de descarte <code>DROP</code>, permitiendo únicamente TCP 22 desde <code>10.100.0.10</code>). Por esta <b>doble barrera</b>, <code>curl -s localhost</code> funciona dentro de la instancia, mientras que <code>curl -m 5 http://10.100.0.50</code> desde <code>pc-2asird</code> agota el tiempo de espera.</p>
{img("cap02_comprobacion0_loopback.png", "Captura 02 (CE h) — Nginx en 127.0.0.1:80, reglas sg-bastion en eth1 y fallo esperado en Comprobación 0.")}

<!-- ==================== PARTE 1 ==================== -->
<h2 class="pb">2. Parte 1 — Reenvío local (<code>-L</code>) <span class="ce-pill ce-f">CE f</span><span class="ce-pill ce-h">CE h</span></h2>

<h3>2.1 Ejercicio 1.1 — Acceder a un servicio ligado a <code>localhost</code> de la instancia</h3>
<p>Al ejecutar <code>ssh -N -L 8080:localhost:80 aws</code>, el cliente SSH abre <code>127.0.0.1:8080</code> en <code>pc-2asird</code> y encapsula las peticiones HTTP dentro de la sesión cifrada TCP 22 hasta <code>sshd</code> en la Instancia A, que abre la conexión hacia su <code>127.0.0.1:80</code>.</p>

<div class="diagram-box">{read_svg("diag_11_local.svg")}</div>
{img("cap03_ej11_tunel_local_terminal.png", "Captura 03 (CE f) — Túnel local -L 8080:localhost:80 activo, respuesta de curl y socket 127.0.0.1:8080 en ss -tlnp.")}
{img("cap04_ej11_tunel_local_navegador.png", "Captura 04 (CE f) — Mozilla Firefox ESR en la VM Debian accediendo a http://localhost:8080.")}

<div class="qa-box">
  <p><strong>Pregunta 1:</strong> El puerto <code>8080</code> escucha en el <b>PC cliente</b> (<code>pc-2asird</code>, en <code>127.0.0.1:8080</code>). Quien abre la conexión TCP hacia el puerto <code>80</code> de <code>nginx</code> es el servidor <b><code>sshd</code> en la Instancia A</b>.</p>
  <p><strong>Pregunta 2:</strong> Funciona porque el tráfico entra por el <b>puerto TCP 22 encapsulado y cifrado en SSH</b>; el Security Group (<code>sg-bastion</code>) únicamente ve una conexión SSH autorizada en el puerto 22.</p>
  <p><strong>Pregunta 3:</strong> En <code>-L 8080:localhost:80</code>, <code>localhost</code> se resuelve <b>desde el servidor SSH (Instancia A)</b>, refiriéndose a la interfaz loopback de la propia instancia.</p>
</div>

<h3>2.2 Ejercicio 1.2 — Bind address <code>0.0.0.0</code> y exposición a la red local</h3>
<p>Al especificar <code>ssh -N -L 0.0.0.0:8080:localhost:80 aws</code>, el socket pasa de <code>127.0.0.1:8080</code> a <code>0.0.0.0:8080</code>, permitiendo que la VM del compañero (<code>compi-pc</code>, <code>10.100.0.20</code>) acceda mediante <code>http://10.100.0.10:8080</code>.</p>
{img("cap05_ej12_bind_0000.png", "Captura 05 (CE f / h) — Escucha en 0.0.0.0:8080 en ss -tlnp y acceso desde compi-pc.")}

<div class="qa-box">
  <p><strong>Pregunta 4:</strong> En <code>ss -tlnp</code> el socket cambia de <code>127.0.0.1:8080</code> (solo local) a <code>0.0.0.0:8080</code> (todas las interfaces IPv4), permitiendo que cualquier equipo de la LAN use el túnel.</p>
  <p><strong>Pregunta 5:</strong> En una red no confiable, terceros pueden acceder al servicio interno remoto <b>con la identidad autenticada del alumno</b> y sin ninguna credencial adicional.</p>
</div>

<h3 class="pb">2.3 Ejercicio 1.3 — Acceso a un tercer host (Instancia B privada) y <code>ProxyJump</code></h3>
<p>La Instancia B (<code>172.31.16.20</code>) solo pertenece a la red interna <code>t1_vpc</code> y su cortafuegos <code>sg-interno</code> permite exclusivamente TCP 80 desde <code>172.31.16.10</code> (Instancia A), sin regla para TCP 22. Con <code>ssh -N -L 8081:172.31.16.20:80 aws</code> se alcanza el servicio web de B; después se abre temporalmente TCP 22 desde A para inspeccionar <code>/var/log/nginx/access.log</code> mediante <code>ssh -J aws</code> (sin copiar la clave a A) y se elimina la regla temporal al terminar.</p>

<div class="diagram-box">{read_svg("diag_13_tercer_host.svg")}</div>
{img("cap06_ej13_instancia_b_proxyjump.png", "Captura 06 (CE f / h) — Reglas sg-interno, túnel -L 8081 hacia Instancia B, log de acceso vía ProxyJump (IP 172.31.16.10) y retirada de la regla TCP 22.")}

<div class="qa-box">
  <p><strong>Pregunta 6:</strong> La Instancia B registra la conexión entrante desde la <b>IP privada de la Instancia A (<code>172.31.16.10</code>)</b>, tal como se observa en <code>/var/log/nginx/access.log</code>.</p>
  <p><strong>Pregunta 7:</strong> <b>No.</b> El cifrado SSH termina en la Instancia A; el tramo <code>A → B</code> viaja en <b>HTTP sin cifrar</b> dentro de la red privada del VPC.</p>
</div>

<!-- ==================== PARTE 2 ==================== -->
<h2 class="pb">3. Parte 2 — Reenvío remoto (<code>-R</code>) y <code>GatewayPorts</code> <span class="ce-pill ce-f">CE f</span><span class="ce-pill ce-h">CE h</span><span class="ce-pill ce-c">CE c</span></h2>

<h3>3.1 Ejercicio 2.1 — Publicar un servicio local en la instancia</h3>
<p>Se levanta en <code>pc-2asird</code> un servidor HTTP Python en <code>127.0.0.1:8000</code> y se lanza <code>ssh -N -R 9000:localhost:8000 aws</code>. Por defecto, <code>sshd</code> enlaza el puerto <code>9000</code> únicamente a loopback (<code>127.0.0.1:9000</code> y <code>[::1]:9000</code>) en la Instancia A.</p>
{img("cap07_ej21_reenvio_remoto.png", "Captura 07 (CE f / h) — Servidor Python en 127.0.0.1:8000 y túnel inverso -R escuchando en 127.0.0.1:9000 en la Instancia A.")}

<div class="qa-box">
  <p><strong>Pregunta 8:</strong> El puerto <code>9000</code> escucha en la <b>Instancia A (servidor SSH)</b>. En <code>-R 9000:localhost:8000</code>, <code>localhost</code> se resuelve <b>desde el cliente SSH (<code>pc-2asird</code>)</b>.</p>
  <p><strong>Pregunta 9:</strong> Porque la sesión TCP (puerto 22) es <b>iniciada de forma saliente desde el PC cliente hacia la Instancia A</b> (permitida por el NAT); el tráfico entrante hacia el puerto 8000 retorna cifrado por esa misma conexión ya establecida.</p>
</div>

<h3>3.2 Ejercicio 2.2 — Exposición externa controlada con <code>GatewayPorts</code></h3>
<p>Se crea <code>/etc/ssh/sshd_config.d/60-gatewayports.conf</code> con <code>GatewayPorts clientspecified</code>, se valida con <code>sshd -t</code> y <code>sshd -T</code>, se añade TCP 9000 en <code>sg-bastion</code> restringido únicamente a las IPs autorizadas (nunca <code>0.0.0.0/0</code>) y se relanza el túnel con <code>-R 0.0.0.0:9000:localhost:8000</code>.</p>

<div class="diagram-box">{read_svg("diag_22_remoto.svg")}</div>
{img("cap08_ej22_gatewayports_terminal.png", "Captura 08 (CE h) — GatewayPorts clientspecified, regla 9000 restringida en sg-bastion, transición a 0.0.0.0:9000 y acceso desde compi-pc.")}
{img("cap09_ej22_gatewayports_navegador.png", "Captura 09 (CE f / h) — Mozilla Firefox ESR accediendo a http://10.100.0.50:9000 y recibiendo la página servida desde el PC cliente.")}

<div class="qa-box">
  <p><strong>Pregunta 10:</strong> <code>GatewayPorts no</code> fuerza siempre loopback (<code>127.0.0.1</code>); <code>yes</code> expone siempre en todas las interfaces (<code>0.0.0.0</code>); <code>clientspecified</code> permite al cliente elegir explícitamente la dirección de bind (<code>127.0.0.1</code> o <code>0.0.0.0</code>).</p>
  <p><strong>Pregunta 11:</strong> Los puertos <code>&lt;1024</code> son puertos privilegiados en Linux y requieren permisos de <code>root</code> (o <code>CAP_NET_BIND_SERVICE</code>), por lo que <code>sshd</code> rechaza <code>-R 80:...</code> para el usuario sin privilegios <code>ubuntu</code>.</p>
  <p><strong>Pregunta 12 (CE c — Evasión perimetral):</strong> <code>-R</code> permite abrir una <b>puerta de entrada hacia la red interna</b> iniciando una conexión SSH saliente (TCP 22 o 443), habitualmente permitida por el cortafuegos perimetral.<br>
  <b>Detección y mitigación:</b> Configurar <code>AllowTcpForwarding no</code> (o <code>local</code>), <code>PermitListen none</code> y restricciones en <code>authorized_keys</code> (<code>restrict</code>, <code>permitlisten=</code>); aplicar <b>egress filtering</b> en el firewall perimetral bloqueando SSH saliente no autorizado; y monitorizar sesiones SSH salientes de larga duración con bajo tráfico interactivo.</p>
</div>

<!-- ==================== PARTE 3 ==================== -->
<h2 class="pb">4. Parte 3 — Reenvío dinámico (<code>-D</code>): proxy SOCKS5 y fuga DNS <span class="ce-pill ce-c">CE c</span><span class="ce-pill ce-f">CE f</span></h2>

<h3>4.1 Ejercicios 3.1 y 3.2 — Proxy SOCKS5 e IP de salida</h3>
<p>Con <code>ssh -N -D 9999 aws</code> se abre un proxy SOCKS5 local en <code>127.0.0.1:9999</code>. En Mozilla Firefox ESR se compara la conexión directa (IP de origen <code>10.100.0.10</code>) frente a la navegación con proxy SOCKS v5 + <i>Proxy DNS</i> activado (IP de salida de la Instancia A: <code>10.100.0.50</code>).</p>

<div class="diagram-box">{read_svg("diag_31_dinamico.svg")}</div>
{img("cap10_ej31_32_socks_ip.png", "Captura 10 (CE c / f) — Proxy SOCKS5 escuchando en 127.0.0.1:9999 y cambio de IP de salida en terminal.")}
{img_pair("cap11a_ej32_firefox_sin_proxy.png", "Captura 11a (CE c) — Firefox ESR SIN proxy (IP 10.100.0.10).", "cap11b_ej32_firefox_con_proxy.png", "Captura 11b (CE c) — Firefox ESR CON proxy SOCKS5 (IP 10.100.0.50).")}

<h3>4.2 Ejercicio 3.3 — Acceso a la red privada del VPC (IP y DNS interno)</h3>
<p>Con el proxy <code>-D 9999</code> activo y sin ningún túnel <code>-L</code> específico, se accede a la Instancia B tanto por su IP privada (<code>172.31.16.20</code>) como por su nombre DNS interno (<code>ip-172-31-16-20.ec2.internal</code>). Al desactivar el Proxy DNS (<code>--socks5</code>), la resolución falla porque <code>pc-2asird</code> desconoce la zona interna del VPC.</p>
{img("cap12_ej33_vpc_dns_interno.png", "Captura 12 (CE f) — Acceso a Instancia B por IP y DNS interno con Proxy DNS activado vs fallo al desactivarlo.")}
{img("cap13_ej33_firefox_instancia_b.png", "Captura 13 (CE f) — Mozilla Firefox ESR cargando http://ip-172-31-16-20.ec2.internal a través del proxy SOCKS5.")}

<h3 class="pb">4.3 Ejercicio 3.4 — Comprobación real de fuga de DNS con <code>tcpdump</code> y cierre del túnel <span class="ce-pill ce-c">CE c</span></h3>
<p>Se captura tráfico real en <code>pc-2asird</code> con <code>sudo tcpdump -ni any port 53</code> al visitar <code>wikipedia.org</code> y <code>debian.org</code>:</p>
<ul>
  <li><b>Con Proxy DNS activado (<code>--socks5-hostname</code>):</b> <b>0 paquetes capturados</b> en el puerto 53; la resolución viaja cifrada por el túnel SSH hasta la Instancia A.</li>
  <li><b>Con Proxy DNS desactivado (<code>--socks5</code>):</b> se capturan en claro las consultas <code>A? wikipedia.org.</code>, <code>AAAA? wikipedia.org.</code>, <code>A? debian.org.</code> y <code>AAAA? debian.org.</code> saliendo por <code>eth0</code> hacia el DNS local (<b>fuga DNS</b>).</li>
</ul>
<p>Finalmente, al cerrar el túnel <code>-D 9999</code>, Mozilla Firefox ESR muestra inmediatamente el error <i>«The proxy server is refusing connections»</i>, demostrando que todo el tráfico dependía del túnel.</p>
{img("cap14_ej34_fuga_dns_tcpdump.png", "Captura 14 (CE c) — Evidencia real con tcpdump port 53: 0 paquetes con Proxy DNS ON frente a consultas DNS en claro hacia wikipedia.org y debian.org con Proxy DNS OFF.")}
{img("cap14b_ej32_firefox_tunel_cerrado.png", "Captura 14b (CE c) — Error real en Mozilla Firefox ESR tras cerrar el túnel -D 9999.")}

<div class="callout">
  <strong>Análisis de seguridad del túnel en redes no fiables (CE c — Contramedida y límites):</strong><br>
  • <b>Ataques neutralizados:</b> En redes Wi-Fi públicas o no fiables, el túnel SSH cifra y autentica el tramo <code>PC → Instancia A</code>, neutralizando el <b>sniffing pasivo</b> (robo de sesiones, credenciales HTTP o consultas DNS con Proxy DNS activo) y los ataques <b>Man-in-the-Middle (MitM)</b> locales gracias a la verificación TOFU de la clave del servidor.<br>
  • <b>Límites:</b> (1) <b>Solo TCP</b>: protocolos UDP (DNS sin Proxy DNS, QUIC/HTTP3, WebRTC) no atraviesan el túnel. (2) <b>Tramo servidor → destino</b>: a partir de la Instancia A el tráfico sale sin cifrado SSH (requiere HTTPS/TLS extremo a extremo). (3) <b>Caída sin <i>kill switch</i> global</b>: las aplicaciones no configuradas con SOCKS5 (o si el usuario desactiva el proxy al caer el túnel) salen directamente por la red local.
</div>

<div class="qa-box">
  <p><strong>Pregunta 13:</strong> <code>-L 8081:172.31.16.20:80</code> fija un único destino estático accesible como <code>localhost:8081</code> desde cualquier cliente; <code>-D 9999</code> habilita un proxy multipropósito para cualquier IP o dominio alcanzable desde A, pero requiere soporte SOCKS en la aplicación.</p>
  <p><strong>Pregunta 14:</strong> <i>Proxy DNS cuando se usa SOCKS v5</i> delega la resolución DNS al extremo remoto (enviando el nombre de dominio por SOCKS5). Desmarcarla provoca una <b>fuga DNS</b> en la red local e impide resolver nombres privados como <code>*.ec2.internal</code>.</p>
  <p><strong>Pregunta 15:</strong> Al visitar <code>http://icanhazip.com</code>, solo va cifrado por SSH el tramo <code>PC → A</code>; de <code>A → icanhazip.com</code> viaja en claro (con HTTPS se añade cifrado TLS extremo a extremo). Lanzar <code>ssh -D 0.0.0.0:9999 aws</code> es un riesgo grave porque convierte el PC en un <b>proxy abierto para toda la LAN</b>, permitiendo a terceros salir a Internet con la IP de A y acceder al VPC privado con las credenciales del alumno.</p>
</div>

<!-- ==================== PARTE 4 ==================== -->
<h2 class="pb">5. Parte 4 — Verificación, endurecimiento e inventario <span class="ce-pill ce-h">CE h</span></h2>

<h3>5.1 Ejercicio 4.1 — Registros de <code>sshd</code> y modo detallado (<code>-v</code>)</h3>
<p>En la Instancia A se consultan los registros reales de systemd (<code>sudo journalctl -u ssh --since "10 min ago"</code>) y las conexiones activas (<code>sudo ss -tnp | grep sshd</code>), contrastándolos con la salida detallada (<code>ssh -v</code>) en el cliente.</p>
{img("cap15_ej41_registros_verbose.png", "Captura 15 (CE h) — Registros journalctl -u ssh, sockets establecidos de sshd y depuración ssh -v.")}

<h3>5.2 Ejercicio 4.2 — Endurecimiento de <code>sshd</code> (Pregunta 16)</h3>
<p>Se aplica en <code>/etc/ssh/sshd_config.d/70-tuneles.conf</code> la configuración que restringe los túneles exclusivamente a reenvío remoto en el puerto 9000 y prohíbe <code>-L</code> y <code>-D</code>:</p>
<pre>AllowTcpForwarding remote
PermitListen 9000 0.0.0.0:9000
GatewayPorts clientspecified</pre>
<p>Tras validar con <code>sudo sshd -t</code>, reiniciar <code>ssh</code> y comprobar con <code>sudo sshd -T</code>, se verifica que tanto <code>-L 8080:localhost:80</code> como <code>-D 9999</code> son rechazados con <code>administratively prohibited</code>, mientras que <code>-R 0.0.0.0:9000:localhost:8000</code> sigue funcionando. Al finalizar se elimina el fichero y se reinicia <code>ssh</code>.</p>
{img("cap16_ej42_endurecimiento_sshd.png", "Captura 16 (CE h) — Verificación de 70-tuneles.conf con sshd -T y las 3 pruebas (-L rechazado, -D rechazado, -R :9000 permitido).")}

<h3 class="pb">5.3 Ejercicio 4.3 — Inventario: vista local (<code>ss</code>) frente a vista externa (<code>nmap</code>)</h3>
<p>Con el túnel del ejercicio 2.2 activo se compara lo que escucha internamente en la Instancia A (<code>sudo ss -tulpn</code>) frente al escaneo externo con <code>nmap -Pn -p 22,80,9000 10.100.0.50</code>.</p>
{img("cap17_ej43_inventario_ss_nmap.png", "Captura 17 (CE h) — Contraste entre ss -tulpn (nginx en 127.0.0.1:80, sshd en 22 y 9000), versión OpenSSH y nmap externo.")}

<div class="qa-box">
  <p><strong>Explicación del contraste <code>ss</code> vs <code>nmap</code>:</strong> <code>nginx</code> aparece en <code>ss -tulpn</code> escuchando en <code>127.0.0.1:80</code>, pero <code>nmap</code> muestra <code>80/tcp filtered</code> por la doble barrera: <code>sg-bastion</code> descarta (<code>DROP</code>) el tráfico al puerto 80 en <code>eth1</code> y <code>nginx</code> solo escucha en loopback.<br>
  El puerto <b><code>9000</code></b> está controlado por <b>dos capas independientes</b>: (1) la <b>capa de servicio SSH</b> (<code>GatewayPorts clientspecified</code> + túnel con bind <code>0.0.0.0:9000</code>) y (2) la <b>capa de cortafuegos/red</b> (regla de entrada TCP 9000 restringida por IP en <code>sg-bastion</code>).</p>
</div>

<h3>5.4 Ficha de inventario del servicio SSH de la Instancia A (§12.6)</h3>
<table class="std">
  <tr><th>Campo de inventario</th><th>Valor documentado</th></tr>
  <tr><td><b>Servicio y versión</b></td><td>OpenSSH Server — <code>OpenSSH_9.2p1 Debian-2+deb12u10, OpenSSL 3.0.22 25 Aug 2026</code></td></tr>
  <tr><td><b>Host / VM</b></td><td><code>ssh-tunel-2asird</code> (VM VirtualBox <code>t1-instancia-a</code> · Debian 12 Bookworm)</td></tr>
  <tr><td><b>Direcciones IP</b></td><td>Pública (<code>eth1</code>): <code>10.100.0.50</code> · Privada VPC (<code>eth2</code>): <code>172.31.16.10</code></td></tr>
  <tr><td><b>Puerto y protocolo</b></td><td><code>22/tcp</code> (escucha en <code>0.0.0.0:22</code> y <code>[::]:22</code>)</td></tr>
  <tr><td><b>Exposición y control</b></td><td>Restringida mediante <code>sg-bastion</code> (<code>iptables</code> en <code>eth1</code>) exclusivamente a <code>10.100.0.10/32</code> (nunca <code>0.0.0.0/0</code>). Autenticación únicamente por clave pública (<code>PasswordAuthentication no</code>).</td></tr>
  <tr><td><b>Justificación</b></td><td>Bastión de administración remota segura y punto de pivote cifrado hacia la red privada <code>172.31.16.0/24</code> sin exponer servicios internos.</td></tr>
  <tr><td><b>Responsable</b></td><td><code>2asird</code> (Administración de Sistemas — 2.º ASIR)</td></tr>
</table>

<!-- ==================== ANEXO Y LIMPIEZA ==================== -->
<h2>6. Ficheros de configuración y Limpieza obligatoria <span class="ce-pill ce-h">CE h</span></h2>

<h3>6.1 Ficheros usados (<code>~/.ssh/config</code> y drop-ins de <code>sshd</code>)</h3>
<pre># ~/.ssh/config (en pc-2asird, permisos 600)
Host aws
    HostName 10.100.0.50
    User ubuntu
    IdentityFile ~/.ssh/labsuser.pem
    ServerAliveInterval 30</pre>
<pre># /etc/ssh/sshd_config.d/60-gatewayports.conf (Ejercicio 2.2)
GatewayPorts clientspecified

# /etc/ssh/sshd_config.d/70-tuneles.conf (Ejercicio 4.2 — eliminado tras la prueba)
AllowTcpForwarding remote
PermitListen 9000 0.0.0.0:9000
GatewayPorts clientspecified</pre>

<h3>6.2 Verificación de la limpieza obligatoria (Apartado 12)</h3>
<p>Al concluir la práctica se cierran todos los túneles y el servidor Python temporal, se retiran las reglas de entrada del puerto <code>9000</code> en <code>sg-bastion</code> y del <code>22</code> temporal en <code>sg-interno</code>, se eliminan los drop-ins de prueba de <code>/etc/ssh/sshd_config.d/</code> y se verifica con <code>nmap</code> que el puerto <code>9000/tcp</code> vuelve a estar <code>filtered</code>. Firefox se restaura a <b>Sin proxy</b>.</p>
{img("cap18_limpieza_final.png", "Captura 18 (CE h) — Reglas limpias en sg-bastion y sg-interno y verificación final con nmap (80/tcp y 9000/tcp filtrados).")}

</body>
</html>
"""

with open(HTML_OUT, "w", encoding="utf-8") as f:
    f.write(html_doc)

subprocess.run(
    [
        "/usr/bin/google-chrome",
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        f"file://{HTML_OUT}",
    ],
    check=True,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)

print("PDF FINAL VM GENERADO:", PDF_OUT, "tamaño:", os.path.getsize(PDF_OUT), "bytes")
