# T1 · Guía Completa de Túneles SSH (`-L`, `-R` y `-D`) en Máquinas Virtuales Debian

> **Ciclo:** 2.º ASIR · **Módulo:** Seguridad y Alta Disponibilidad (SAD) · **UT2 · RA2**  
> **Criterios de evaluación trabajados:** `CE c` · `CE f` · `CE h`  
> 📄 **Versión en PDF lista para entregar:** [`T1_Tuneles_SSH_2asird_VM.pdf`](./T1_Tuneles_SSH_2asird_VM.pdf)

---

## Tabla de contenidos

1. [Arquitectura y topología del laboratorio](#1-arquitectura-y-topología-del-laboratorio)
2. [Parte 0 — Preparación, verificación TOFU y servicio interno en loopback](#2-parte-0--preparación-verificación-tofu-y-servicio-interno-en-loopback)
3. [Parte 1 — Reenvío local (`-L`)](#3-parte-1--reenvío-local--l)
4. [Parte 2 — Reenvío remoto (`-R`) y `GatewayPorts`](#4-parte-2--reenvío-remoto--r-y-gatewayports)
5. [Parte 3 — Reenvío dinámico (`-D`): Proxy SOCKS5 y fuga DNS](#5-parte-3--reenvío-dinámico--d-proxy-socks5-y-fuga-dns)
6. [Parte 4 — Verificación, endurecimiento e inventario](#6-parte-4--verificación-endurecimiento-e-inventario)
7. [Ficheros de configuración y Limpieza obligatoria](#7-ficheros-de-configuración-y-limpieza-obligatoria)

---

## 1. Arquitectura y topología del laboratorio

El entorno se ha desplegado sobre **4 máquinas virtuales reales Debian 12 Bookworm en VirtualBox** (definidas en [`Vagrantfile`](./Vagrantfile)), reproduciendo fielmente una VPC con subred pública y subred privada aislada:

| VM VirtualBox | Hostname | Usuario | Red pública (`t1_internet`) | Red VPC privada (`t1_vpc`) | Cortafuegos (`iptables` ≈ SG) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`t1-pc-2asird`** | `pc-2asird` | `2asird` | `10.100.0.10/24` | *Sin interfaz en VPC* | Cliente OpenSSH, Firefox ESR, `nmap`, `tcpdump` |
| **`t1-compi-pc`** | `compi-pc` | `compi` | `10.100.0.20/24` | *Sin interfaz en VPC* | Pruebas externas y servidor IP `:8888` |
| **`t1-instancia-a`** | `ssh-tunel-2asird` | `ubuntu` | `10.100.0.50/24` (`eth1`) | `172.31.16.10/24` (`eth2`) | `sg-bastion` en `eth1`: solo TCP 22 desde `10.100.0.10` |
| **`t1-instancia-b`** | `ip-172-31-16-20` | `ubuntu` | *Sin IP pública* | `172.31.16.20/24` (`eth1`)<br>`ip-172-31-16-20.ec2.internal` | `sg-interno` en `eth1`: solo TCP 80 desde `172.31.16.10` |

### Mapa de evidencias por Criterio de Evaluación

| Criterio | Evidencias en esta guía |
| :--- | :--- |
| **`CE c`** | Parte 3 (Ej. 3.1–3.2 IP de salida en terminal y Firefox ESR con/sin proxy; Ej. 3.4 fuga DNS real con `tcpdump`; análisis de ataques neutralizados y límites del túnel) y Pregunta 12 (`-R` como evasión perimetral). |
| **`CE f`** | Parte 0 (permisos `400` en `labsuser.pem` y verificación TOFU ED25519), Parte 1 (`-L`), Parte 2 (`-R`), Parte 3 (`-D` en Firefox ESR), Diagramas 1.1/1.3/2.2/3.1 y Preguntas P1, P3, P7, P8, P15. |
| **`CE h`** | Parte 0 (`sg-bastion` mínimo, `nginx` en `127.0.0.1:80`), Parte 1 (`sg-interno`), Parte 2 (`GatewayPorts` antes/después), Parte 4 (`journalctl -u ssh`, `70-tuneles.conf` con 3 pruebas, contraste `ss` vs `nmap`, ficha de inventario) y Limpieza final verificada. |

---

## 2. Parte 0 — Preparación, verificación TOFU y servicio interno en loopback

### 2.1 Clave privada, `~/.ssh/config` y verificación TOFU (`CE f`)

1. Colocamos la clave privada `labsuser.pem` en `~/.ssh/` con permisos estrictos `400` (solo lectura para el propietario, evitando `UNPROTECTED PRIVATE KEY FILE!`):
   ```bash
   mkdir -p ~/.ssh && mv ~/Descargas/labsuser.pem ~/.ssh/
   chmod 400 ~/.ssh/labsuser.pem
   ```
2. Creamos `~/.ssh/config` para simplificar los comandos usando el alias `aws`:
   ```sshconfig
   Host aws
       HostName 10.100.0.50
       User ubuntu
       IdentityFile ~/.ssh/labsuser.pem
       ServerAliveInterval 30
   ```
3. **Verificación TOFU (Trust On First Use):** Antes de confiar a ciegas en el primer contacto, comparamos la huella ED25519 publicada por el registro del sistema de la Instancia A (`SHA256:XtJK3JpGL/kLDY2wa12y0MmHizSm70/cW9zFmRNCZ5U`) con la registrada en el cliente mediante `ssh-keygen -lF 10.100.0.50`. Ambas coinciden carácter por carácter.

![Captura 01 - Verificación TOFU](./capturas/cap01_tofu_huellas.png)

### 2.2 Servicio interno `nginx` en loopback y Comprobación 0 (`CE h`)

Configuramos `nginx` en la Instancia A para escuchar **exclusivamente en loopback (`127.0.0.1:80`)**:

```nginx
listen 127.0.0.1:80 default_server;
# listen [::]:80 default_server;
```

```bash
sudo nginx -t && sudo systemctl reload nginx
sudo ss -tlnp | grep :80     # 127.0.0.1:80
curl -s localhost            # Funciona desde la propia instancia
```

Además, `sg-bastion` (`iptables` en `eth1`) aplica `DROP` por defecto permitiendo únicamente TCP 22 desde `10.100.0.10`. Por esta **doble barrera**, `curl -m 5 http://10.100.0.50` desde `pc-2asird` falla por *timeout*:

![Captura 02 - Nginx loopback y Comprobación 0](./capturas/cap02_comprobacion0_loopback.png)

---

## 3. Parte 1 — Reenvío local (`-L`)

### 3.1 Ejercicio 1.1 — Acceder a un servicio ligado a `localhost` de la instancia (`CE f`)

```bash
# Terminal 1 (pc-2asird)
ssh -N -L 8080:localhost:80 aws

# Terminal 2 (pc-2asird)
curl http://localhost:8080
ss -tlnp | grep 8080
```

![Diagrama 1.1 - Reenvío local](./diagramas/diag_11_local.svg)

![Captura 03 - Túnel local terminal](./capturas/cap03_ej11_tunel_local_terminal.png)

![Captura 04 - Túnel local Firefox](./capturas/cap04_ej11_tunel_local_navegador.png)

> **Respuestas razonadas (Preguntas 1–3):**
> - **P1:** El puerto `8080` escucha en el **PC cliente** (`127.0.0.1:8080`). Quien abre realmente la conexión TCP al puerto `80` de `nginx` es **`sshd` en la Instancia A**.
> - **P2:** Funciona porque el tráfico HTTP viaja **encapsulado y cifrado dentro del puerto TCP 22**; el Security Group (`sg-bastion`) solo ve tráfico SSH autorizado en el 22.
> - **P3:** En `-L 8080:localhost:80`, `localhost` se resuelve **desde el servidor SSH (Instancia A)**, apuntando a la propia interfaz loopback de A.

### 3.2 Ejercicio 1.2 — Bind address `0.0.0.0` y exposición a la red local

```bash
# En pc-2asird
ssh -N -L 0.0.0.0:8080:localhost:80 aws
ss -tlnp | grep 8080

# Desde el equipo compañero (compi-pc)
curl http://10.100.0.10:8080
```

![Captura 05 - Bind 0.0.0.0:8080](./capturas/cap05_ej12_bind_0000.png)

> **Respuestas razonadas (Preguntas 4–5):**
> - **P4:** En `ss -tlnp` el socket pasa de `127.0.0.1:8080` (solo local) a `0.0.0.0:8080` (todas las interfaces IPv4), permitiendo que cualquier equipo de la LAN use el túnel.
> - **P5:** En una red no confiable, terceros acceden al servicio interno remoto **con la identidad autenticada del alumno** sin ninguna credencial adicional.

### 3.3 Ejercicio 1.3 — Acceso a un tercer host (Instancia B privada) y `ProxyJump`

La Instancia B (`172.31.16.20`) solo pertenece a la red privada `t1_vpc` y su cortafuegos `sg-interno` permite exclusivamente TCP 80 desde `172.31.16.10` (Instancia A), sin regla para TCP 22:

```bash
# Desde pc-2asird
ssh -N -L 8081:172.31.16.20:80 aws
curl http://localhost:8081

# Tras habilitar temporalmente TCP 22 desde A en sg-interno, comprobamos access.log con ProxyJump:
ssh -J aws -i ~/.ssh/labsuser.pem ubuntu@172.31.16.20 'sudo tail -n 3 /var/log/nginx/access.log'
```

![Diagrama 1.3 - Tercer host](./diagramas/diag_13_tercer_host.svg)

![Captura 06 - Instancia B y ProxyJump](./capturas/cap06_ej13_instancia_b_proxyjump.png)

> **Respuestas razonadas (Preguntas 6–7):**
> - **P6:** La Instancia B registra la conexión entrante desde la **IP privada de la Instancia A (`172.31.16.10`)**, confirmado en `/var/log/nginx/access.log`.
> - **P7:** **No.** El cifrado SSH termina en la Instancia A; el tramo `A → B` viaja en **HTTP sin cifrar** dentro del VPC.

---

## 4. Parte 2 — Reenvío remoto (`-R`) y `GatewayPorts`

### 4.1 Ejercicio 2.1 — Publicar un servicio local en la instancia

```bash
# En pc-2asird
mkdir -p ~/web_local && cd ~/web_local
echo "<h1>Servidor en el PC de 2asird</h1>" > index.html
python3 -m http.server 8000 --bind 127.0.0.1 &
ssh -N -R 9000:localhost:8000 aws &

# En la Instancia A
sudo ss -tlnp | grep 9000     # 127.0.0.1:9000
curl http://localhost:9000
```

![Captura 07 - Reenvío remoto en loopback](./capturas/cap07_ej21_reenvio_remoto.png)

> **Respuestas razonadas (Preguntas 8–9):**
> - **P8:** El puerto `9000` escucha en la **Instancia A (servidor SSH)**. En `-R 9000:localhost:8000`, `localhost` se resuelve **desde el cliente SSH (`pc-2asird`)**.
> - **P9:** Porque la sesión TCP (puerto 22) es **iniciada de forma saliente desde el PC hacia A** (permitida por el NAT); el tráfico de retorno hacia `:8000` viaja cifrado por esa misma sesión.

### 4.2 Ejercicio 2.2 — Exposición externa controlada (`GatewayPorts`) (`CE h`, `CE c`)

1. Creamos el drop-in `/etc/ssh/sshd_config.d/60-gatewayports.conf` en la Instancia A:
   ```bash
   echo "GatewayPorts clientspecified" | sudo tee /etc/ssh/sshd_config.d/60-gatewayports.conf
   sudo sshd -t && sudo systemctl restart ssh
   sudo sshd -T | grep -i gatewayports
   ```
2. Permitimos TCP 9000 en `sg-bastion` **solo desde IPs autorizadas** (nunca `0.0.0.0/0`).
3. Relanzamos el túnel especificando bind `0.0.0.0:9000`:
   ```bash
   ssh -N -o ExitOnForwardFailure=yes -R 0.0.0.0:9000:localhost:8000 aws
   ```

![Diagrama 2.2 - Reenvío remoto](./diagramas/diag_22_remoto.svg)

![Captura 08 - GatewayPorts terminal](./capturas/cap08_ej22_gatewayports_terminal.png)

![Captura 09 - GatewayPorts Firefox](./capturas/cap09_ej22_gatewayports_navegador.png)

> **Respuestas razonadas (Preguntas 10–12):**
> - **P10:** `GatewayPorts no` fuerza siempre loopback (`127.0.0.1`); `yes` expone siempre en todas las interfaces (`0.0.0.0`); `clientspecified` deja que el cliente decida la dirección de bind.
> - **P11:** Los puertos `<1024` son privilegiados y requieren `root` (o `CAP_NET_BIND_SERVICE`), por lo que `sshd` rechaza `-R 80:...` al usuario `ubuntu`.
> - **P12 (`CE c` — Evasión de cortafuegos perimetrales):** `-R` permite abrir una **puerta trasera de entrada** hacia servicios internos iniciando una sesión SSH saliente (TCP 22 o 443), habitualmente permitida por el cortafuegos. **Detección y mitigación:** configurar `AllowTcpForwarding no` (o `local`), `PermitListen none` y restricciones en `authorized_keys` (`restrict`, `permitlisten=`); aplicar **egress filtering** bloqueando SSH saliente no autorizado; y monitorizar sesiones SSH salientes de larga duración con poco tráfico interactivo.

---

## 5. Parte 3 — Reenvío dinámico (`-D`): Proxy SOCKS5 y fuga DNS

### 5.1 Ejercicios 3.1 y 3.2 — Proxy SOCKS5 e IP de salida (`CE c`, `CE f`)

```bash
ssh -N -D 9999 aws &
ss -tlnp | grep 9999
curl -s http://10.100.0.20:8888                                       # Sin proxy: 10.100.0.10
curl -s --socks5-hostname localhost:9999 http://10.100.0.20:8888      # Con proxy: 10.100.0.50
```

![Diagrama 3.1 - Proxy SOCKS5](./diagramas/diag_31_dinamico.svg)

![Captura 10 - Proxy SOCKS5 terminal](./capturas/cap10_ej31_32_socks_ip.png)

| Firefox ESR **SIN proxy** (`10.100.0.10`) | Firefox ESR **CON proxy SOCKS5** (`10.100.0.50`) |
| :---: | :---: |
| ![Sin proxy](./capturas/cap11a_ej32_firefox_sin_proxy.png) | ![Con proxy](./capturas/cap11b_ej32_firefox_con_proxy.png) |

### 5.2 Ejercicio 3.3 — Acceso al VPC privado (IP y DNS interno `*.ec2.internal`)

Sin crear ningún `-L` específico, el proxy `-D 9999` permite acceder a `http://172.31.16.20` y a `http://ip-172-31-16-20.ec2.internal` siempre que **Proxy DNS** esté activado (`--socks5-hostname`):

![Captura 12 - VPC y DNS interno](./capturas/cap12_ej33_vpc_dns_interno.png)

![Captura 13 - Firefox Instancia B](./capturas/cap13_ej33_firefox_instancia_b.png)

### 5.3 Ejercicio 3.4 — Comprobación real de fuga DNS con `tcpdump` y cierre del túnel (`CE c`)

Con `sudo tcpdump -ni any port 53` en `pc-2asird` al visitar `wikipedia.org` y `debian.org`:
- **Proxy DNS ON (`--socks5-hostname`):** **0 paquetes capturados** en puerto 53 (resolución cifrada por el túnel).
- **Proxy DNS OFF (`--socks5`):** aparecen en claro `A? wikipedia.org.`, `AAAA? wikipedia.org.`, `A? debian.org.` y `AAAA? debian.org.` (**fuga DNS**).

![Captura 14 - Fuga DNS tcpdump](./capturas/cap14_ej34_fuga_dns_tcpdump.png)

Al cerrar el túnel `-D 9999`, Firefox muestra inmediatamente el error *«The proxy server is refusing connections»*:

![Captura 14b - Error Firefox túnel cerrado](./capturas/cap14b_ej32_firefox_tunel_cerrado.png)

> [!IMPORTANT]
> **Análisis de seguridad del túnel en redes no fiables (`CE c`):**
> - **Ataques neutralizados:** Cifra e integra `PC → Instancia A`, neutralizando el **sniffing pasivo** (credenciales HTTP, cookies y consultas DNS con Proxy DNS activo) y los ataques **MitM** locales gracias a la verificación TOFU.
> - **Límites:** (1) **Solo transporta TCP** (UDP como QUIC/WebRTC/DNS sin Proxy DNS queda fuera). (2) El tramo **servidor → destino** sale sin cifrado SSH (requiere HTTPS/TLS extremo a extremo). (3) **Sin *kill switch* global**, cualquier aplicación no configurada con SOCKS5 sale directamente por la red local.

> **Respuestas razonadas (Preguntas 13–15):**
> - **P13:** `-L 8081:172.31.16.20:80` fija un único destino estático accesible como `localhost:8081` desde cualquier cliente; `-D 9999` sirve para cualquier IP/dominio alcanzable desde A, pero exige soporte SOCKS5 en la aplicación.
> - **P14:** *Proxy DNS cuando se usa SOCKS v5* delega la resolución DNS al extremo remoto. Desmarcarla provoca **fuga DNS** en la red local e impide resolver nombres privados como `*.ec2.internal`.
> - **P15:** Al visitar `http://icanhazip.com`, solo va cifrado por SSH `PC → A`; de `A → icanhazip.com` viaja en claro (con HTTPS existe TLS extremo a extremo). Lanzar `ssh -D 0.0.0.0:9999 aws` es un riesgo grave porque convierte el PC en un **proxy abierto para toda la LAN**, permitiendo a terceros salir con la IP de A y acceder al VPC con las credenciales del alumno.

---

## 6. Parte 4 — Verificación, endurecimiento e inventario (`CE h`)

### 6.1 Ejercicio 4.1 — Registros de `sshd` y depuración `-v`

![Captura 15 - Registros y verbose](./capturas/cap15_ej41_registros_verbose.png)

### 6.2 Ejercicio 4.2 — Endurecimiento de `sshd` (Pregunta 16)

Configuración aplicada en `/etc/ssh/sshd_config.d/70-tuneles.conf` para permitir **solo reenvío remoto al puerto 9000** y prohibir `-L` y `-D`:

```sshdconfig
AllowTcpForwarding remote
PermitListen 9000 0.0.0.0:9000
GatewayPorts clientspecified
```

Tras validar con `sudo sshd -t`, reiniciar `ssh` y verificar con `sudo sshd -T`, tanto `-L` como `-D` son rechazados con `administratively prohibited`, mientras `-R 0.0.0.0:9000:localhost:8000` sigue operativo:

![Captura 16 - Endurecimiento sshd](./capturas/cap16_ej42_endurecimiento_sshd.png)

### 6.3 Ejercicio 4.3 — Inventario: vista local (`ss`) frente a vista externa (`nmap`)

![Captura 17 - Inventario ss vs nmap](./capturas/cap17_ej43_inventario_ss_nmap.png)

- **Contraste `ss` vs `nmap`:** `nginx` aparece en `ss -tulpn` escuchando en `127.0.0.1:80`, pero `nmap` reporta `80/tcp filtered` por la doble barrera (`sg-bastion` descarta en `eth1` y `nginx` solo escucha en loopback). El puerto `9000` depende de **dos capas independientes**: la **capa SSH** (`GatewayPorts clientspecified` + bind `0.0.0.0:9000`) y la **capa de red/firewall** (`sg-bastion`).

#### Ficha de inventario del servicio SSH de la Instancia A (§12.6)

| Campo | Valor |
| :--- | :--- |
| **Servicio y versión** | OpenSSH Server — `OpenSSH_9.2p1 Debian-2+deb12u10, OpenSSL 3.0.22 25 Aug 2026` |
| **Host / VM** | `ssh-tunel-2asird` (`t1-instancia-a` · Debian 12 Bookworm) |
| **Direcciones IP** | Pública (`eth1`): `10.100.0.50` · Privada VPC (`eth2`): `172.31.16.10` |
| **Puerto y protocolo** | `22/tcp` (`0.0.0.0:22` y `[::]:22`) |
| **Exposición y control** | Restringida por `sg-bastion` exclusivamente a `10.100.0.10/32` (nunca `0.0.0.0/0`). Solo autenticación por clave pública (`PasswordAuthentication no`). |
| **Justificación** | Bastión de administración remota segura y pivote cifrado hacia la red privada `172.31.16.0/24`. |
| **Responsable** | `2asird` (Administración de Sistemas — 2.º ASIR) |

---

## 7. Ficheros de configuración y Limpieza obligatoria

Al concluir todas las pruebas se cierran los túneles y el servidor Python temporal, se eliminan las reglas temporales de los puertos `9000` y `22`, se borran los drop-ins de prueba de `/etc/ssh/sshd_config.d/`, se restaura Firefox a **Sin proxy** y se verifica con `nmap` que `80/tcp` y `9000/tcp` vuelven a `filtered`:

![Captura 18 - Limpieza final](./capturas/cap18_limpieza_final.png)
