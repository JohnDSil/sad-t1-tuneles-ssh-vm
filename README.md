# T1 · Túneles SSH (`-L`, `-R` y `-D`) en Máquinas Virtuales Debian (VirtualBox)

**Ciclo:** 2.º ASIR · **Módulo:** Seguridad y Alta Disponibilidad (SAD) · **UT2 · RA2**  
**Criterios de evaluación:** `CE c`, `CE f` y `CE h`

## Documento principal
- 📄 **[Memoria técnica completa en PDF (`T1_Tuneles_SSH_2asird_VM.pdf`)](./T1_Tuneles_SSH_2asird_VM.pdf)** (20 páginas, 20 capturas reales de `xfce4-terminal` y Mozilla Firefox ESR, 4 diagramas SVG, respuestas razonadas a las 16 preguntas, ficheros de configuración y ficha de inventario §12.6).

## Entorno virtualizado (VirtualBox + Vagrant)
Definido en [`Vagrantfile`](./Vagrantfile):
| VM VirtualBox | Hostname | Red pública (`t1_internet`) | Red VPC privada (`t1_vpc`) | Rol |
| :--- | :--- | :--- | :--- | :--- |
| `t1-pc-2asird` | `pc-2asird` | `10.100.0.10/24` | — | PC cliente Debian 12 (OpenSSH, Firefox ESR, `nmap`, `tcpdump`) |
| `t1-compi-pc` | `compi-pc` | `10.100.0.20/24` | — | Equipo compañero (pruebas externas `0.0.0.0:8080` y `:9000`) |
| `t1-instancia-a` | `ssh-tunel-2asird` | `10.100.0.50/24` | `172.31.16.10/24` | Instancia A bastión (`sg-bastion`, `nginx` en `127.0.0.1:80`, `sshd`) |
| `t1-instancia-b` | `ip-172-31-16-20` | — | `172.31.16.20/24` | Instancia B privada (`sg-interno`: solo TCP 80 desde A) |

## Contenido del repositorio
- `T1_Tuneles_SSH_2asird_VM.pdf` — Memoria técnica entregable completa.
- `capturas/` — 20 capturas de pantalla reales tomadas dentro de la VM Debian 12 (`xfce4-terminal` y Mozilla Firefox ESR).
- `diagramas/` — 4 diagramas vectoriales SVG (`1.1`, `1.3`, `2.2` y `3.1`).
- `Vagrantfile` y scripts de automatización (`init_vms.sh`, `run_vm_part*.py`, `build_vm_pdf.py`).

## Reproducción rápida
```bash
vagrant up
./init_vms.sh
```
