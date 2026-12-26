# Linux Home Server: Initial Setup

I set up an HP Envy laptop as a home server running Ubuntu Server that I can manage from another laptop over my home network. This is the first step in building a home lab for Linux administration, networking, containers, virtual machines, and Kubernetes.

## Motivation

When I built my [multi-node Kubernetes cluster](https://github.com/salman-shaikh7/kubernetes-multinode-cluster-configuration), I used three Ubuntu virtual machines on a single laptop. That gave me a way to study how the control plane and worker nodes communicate. This time, I wanted to start one layer lower, with a physical machine that I could reach from a different computer.

As a data engineer, I work with applications that depend on the network, storage, and services running underneath them. I wanted to understand what happens before I deploy anything. How does a server get its IP address? How does my laptop know which machine it is connecting to? What happens to a running service when I close the lid?

I decided to use a laptop I already had. It gives me a dedicated machine to experiment with without having to provision cloud infrastructure for every exercise. It also gives me a local console to fall back on if I make a networking change and lose access.

### What I wanted to accomplish first

My first test was simple: could I install Ubuntu, connect the laptop to Wi-Fi, and open a terminal on it from another computer? Once that worked, I wanted to put the server aside, close the lid, and continue working from my main laptop.

## Setup at a glance

| Component | Initial configuration |
| --- | --- |
| Server | HP Envy laptop running Ubuntu Server |
| Storage | Internal NVMe SSD, 150 GiB partition for Ubuntu |
| Boot | UEFI, existing EFI system partition reused |
| Network | Home Wi-Fi configured with Netplan |
| Remote access | OpenSSH, regular Linux user, password login |
| Power management | `systemd-logind` configured to ignore lid closure |

```text
Main laptop (SSH client)  ── Home network ──  HP Envy (Ubuntu Server)
                                             ├── Wi-Fi interface
                                             ├── OpenSSH server
                                             └── Internal NVMe SSD
```

The commands below document my setup. The SSH username and IP address are examples, not my actual login details. The interface and partition names are specific to this laptop.

## 1. Installing Ubuntu Server

I initially booted a minimal installer from a USB drive in UEFI mode. The installer did not show the network adapter. Rather than make a working network connection a prerequisite, I switched to the full Ubuntu Server installation image and installed Ubuntu offline.

I wanted to keep the existing Windows installation. I used the 150 GiB of free space on the internal SSD for a new Ubuntu partition, formatted that partition as ext4, and mounted it at `/`. I reused the existing EFI system partition without formatting it and left the Windows and recovery partitions alone. I also selected OpenSSH Server during installation.

### Checking which disk Ubuntu was using

Once I could log in remotely, I ran this on the server:

```bash
lsblk -o NAME,TRAN,SIZE,MODEL,MOUNTPOINTS
```

The relevant entries were:

| Device | Size | What I observed |
| --- | ---: | --- |
| `nvme0n1` | 476.9 GiB | Internal SSD |
| `nvme0n1p1` | 260 MiB | Mounted at `/boot/efi` |
| `nvme0n1p5` | 150 GiB | Mounted at `/` |
| `sda` | 3.8 GiB | USB installer, no mounted partitions |

The important detail was the mount point. The USB drive still appeared in the output, but the root filesystem was on the NVMe drive. None of the four USB partitions had a mount point, so I could remove the installer without shutting down the server.

## 2. Getting Wi-Fi working

I started at the server's own console because I did not have SSH access yet. I used [Netplan](https://netplan.readthedocs.io/en/stable/) to configure Wi-Fi. Three details mattered during troubleshooting:

- **YAML indentation:** I corrected the spacing so that the interface and access point settings were nested under the right keys.
- **Multiple configuration files:** I disabled the old installer configuration so it would no longer contribute settings to the active configuration.
- **Interface name:** I had typed `w1o1` instead of `wlo1`. The second character was a lowercase **L**, not the number **1**.

The last one was easy to miss. A name can be valid YAML and still refer to the wrong device. To check the name directly instead of typing it from memory, I can run:

```bash
ip -br link
```

After correcting the configuration, I ran:

```bash
sudo netplan generate && sudo netplan apply
hostname -I
```

The first command generated the network configuration and applied it only if generation succeeded. The second showed that the server had a private IPv4 address. That gave me a destination for SSH, but I still needed to test it from the other laptop.

For future changes, I can use [`sudo netplan try`](https://netplan.readthedocs.io/en/stable/netplan-try/) to test a configuration with a confirmation timeout. I will keep physical access to the server in case the connection drops.

## 3. Connecting from another laptop

From my main laptop, I used the server's address directly. This let me test the connection without relying on hostname resolution.

```bash
# Example only: replace both values with the server account and current LAN address.
ssh labuser@192.168.1.100
```

The first connection prompted me to trust the server's host key. I accepted it without independently comparing the fingerprint. The login worked, but I had skipped a useful identity check.

For a new connection, I would leave the prompt open and run this at the **physical server console**:

```bash
for key in /etc/ssh/ssh_host_*_key.pub; do
    ssh-keygen -lf "$key"
done
```

I would compare the key type and full SHA256 fingerprint with the SSH prompt and accept the key only if both match. The [host fingerprint](https://man.openbsd.org/ssh.1#VERIFYING_HOST_KEYS) identifies the server. My login password authenticates my user account to that server.

After entering my Ubuntu password, I got a shell on the HP Envy. A quick way to check which machine and account a terminal is using is to run:

```bash
hostname
whoami
```

That was the first milestone. I could now run commands on the server from a different machine.

## 4. Keeping the server running with the lid closed

I wanted to close the lid without suspending the server and losing SSH access. I added a separate configuration file for [systemd-logind](https://www.freedesktop.org/software/systemd/man/latest/logind.conf.html) rather than editing the main configuration.

```bash
sudo mkdir -p /etc/systemd/logind.conf.d
sudo tee /etc/systemd/logind.conf.d/99-lid.conf > /dev/null <<'EOF'
[Login]
HandleLidSwitch=ignore
HandleLidSwitchExternalPower=ignore
HandleLidSwitchDocked=ignore
EOF
sudo systemctl restart systemd-logind
```

These settings tell logind to ignore the lid switch on battery power, on external power, and when docked. They do not prevent every other cause of suspend or shutdown.

The SSH connection appeared to stay up after I closed the lid. The simplest test is to run `uptime` from the other laptop after closing the lid. A fresh SSH login is a second check that the server can still accept connections.

For closed-lid use, I plan to keep the laptop plugged in and leave the vents clear. Since closing the lid no longer puts it to sleep, I need to shut it down before putting it in a bag.

## 5. Disconnecting, restarting, and shutting down

One question I had was whether I could turn off the server and still keep SSH available. The distinction is between ending my session and stopping the machine that runs the SSH service.

| Command in the SSH session | Result |
| --- | --- |
| `exit` | Ends my session. The server stays on and can accept another connection. |
| `sudo reboot` | Restarts the server. I need to reconnect when networking and SSH are available again. |
| `sudo poweroff` | Shuts down the server. SSH cannot start it again. |

For everyday use, I only need `exit`. I have not configured or tested remote power-on for this laptop.

## Networking follow-up

[Home networking: following one TCP connection](networking.md) records my route checks, socket experiment, and what changes when a packet crosses one or two NAT gateways.

## What I want to learn next

The server is reachable over my home network. Before changing the SSH configuration, I want to understand the path between the two laptops.

1. **IP addresses and DHCP:** Find out how the server gets its address, how long it keeps it, and whether a DHCP reservation would make reconnecting easier.
2. **Subnets, routing, and DNS:** Compare `ip -br address` and `ip route` on both machines. Work out when traffic stays on the local network and when it needs a gateway. Then test whether the server's hostname resolves.
3. **Services and ports:** Use `sudo ss -lntp` on the server to see which process is listening for SSH connections and which addresses it listens on.
4. **SSH authentication:** Set up [SSH keys](https://ubuntu.com/server/docs/how-to/security/openssh-server/), test a second login while keeping the original session open, and only then consider disabling password-based SSH access. Direct root login is a separate setting to check.

Password login still works at this stage. I have not verified a fixed address or changed the SSH authentication policy. Containers, virtual machines, and Kubernetes are future experiments on this server.
