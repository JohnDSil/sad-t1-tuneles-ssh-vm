Vagrant.configure("2") do |config|
  config.vm.box = "debian/bookworm64"
  config.vm.synced_folder ".", "/vagrant", disabled: true

  # 1. PC Cliente del alumno (Debian 12 con Xvfb, openbox, xfce4-terminal y Firefox ESR)
  config.vm.define "pc" do |pc|
    pc.vm.hostname = "pc-2asird"
    pc.vm.network "private_network", ip: "10.100.0.10", virtualbox__intnet: "t1_internet"
    pc.vm.provider "virtualbox" do |vb|
      vb.name = "t1-pc-2asird"
      vb.memory = "1536"
      vb.cpus = 2
    end
    pc.vm.provision "shell", inline: <<-SHELL
      export DEBIAN_FRONTEND=noninteractive
      apt-get update -qq
      apt-get install -y -qq openssh-client curl iproute2 nmap tcpdump python3 dnsutils \
        xvfb openbox xfce4-terminal firefox-esr scrot xdotool fonts-dejavu x11-xserver-utils
      id -u 2asird >/dev/null 2>&1 || useradd -m -s /bin/bash 2asird
      echo "2asird ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/2asird
      chmod 440 /etc/sudoers.d/2asird
    SHELL
  end

  # 2. Instancia A (bastión SSH + nginx en loopback)
  config.vm.define "instancia_a" do |a|
    a.vm.hostname = "ssh-tunel-2asird"
    a.vm.network "private_network", ip: "10.100.0.50", virtualbox__intnet: "t1_internet"
    a.vm.network "private_network", ip: "172.31.16.10", virtualbox__intnet: "t1_vpc"
    a.vm.provider "virtualbox" do |vb|
      vb.name = "t1-instancia-a"
      vb.memory = "512"
      vb.cpus = 1
    end
    a.vm.provision "shell", inline: <<-SHELL
      export DEBIAN_FRONTEND=noninteractive
      apt-get update -qq
      apt-get install -y -qq openssh-server nginx iptables iproute2 curl dnsutils
      id -u ubuntu >/dev/null 2>&1 || useradd -m -s /bin/bash ubuntu
      echo "ubuntu ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/ubuntu
      chmod 440 /etc/sudoers.d/ubuntu
      sed -i 's/^#*PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
      sed -i 's/^#*PubkeyAuthentication.*/PubkeyAuthentication yes/' /etc/ssh/sshd_config
      echo "172.31.16.20 ip-172-31-16-20.ec2.internal" >> /etc/hosts
      systemctl restart ssh
    SHELL
  end

  # 3. Instancia B (privada en VPC, solo TCP 80 desde A)
  config.vm.define "instancia_b" do |b|
    b.vm.hostname = "ip-172-31-16-20"
    b.vm.network "private_network", ip: "172.31.16.20", virtualbox__intnet: "t1_vpc"
    b.vm.provider "virtualbox" do |vb|
      vb.name = "t1-instancia-b"
      vb.memory = "512"
      vb.cpus = 1
    end
    b.vm.provision "shell", inline: <<-SHELL
      export DEBIAN_FRONTEND=noninteractive
      apt-get update -qq
      apt-get install -y -qq openssh-server nginx iptables iproute2 curl
      id -u ubuntu >/dev/null 2>&1 || useradd -m -s /bin/bash ubuntu
      echo "ubuntu ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/ubuntu
      chmod 440 /etc/sudoers.d/ubuntu
      echo "<h1>Instancia B: $(hostname)</h1>" > /var/www/html/index.html
      systemctl restart nginx
      systemctl restart ssh
    SHELL
  end

  # 4. Equipo compañero (pruebas externas 1.2 y 2.2 + endpoint whatismyip)
  config.vm.define "compi" do |c|
    c.vm.hostname = "compi-pc"
    c.vm.network "private_network", ip: "10.100.0.20", virtualbox__intnet: "t1_internet"
    c.vm.provider "virtualbox" do |vb|
      vb.name = "t1-compi-pc"
      vb.memory = "384"
      vb.cpus = 1
    end
    c.vm.provision "shell", inline: <<-SHELL
      export DEBIAN_FRONTEND=noninteractive
      apt-get update -qq
      apt-get install -y -qq curl python3 iproute2
      id -u compi >/dev/null 2>&1 || useradd -m -s /bin/bash compi
      echo "compi ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/compi
      chmod 440 /etc/sudoers.d/compi
    SHELL
  end
end
