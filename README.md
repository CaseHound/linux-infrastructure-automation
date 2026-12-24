# Linux Infrastructure Automation

**Provisioning Ubuntu Server VMs with Autoinstall, cloud-init and Ansible**

A hands-on infrastructure lab by Lucas Jamison, a Systems and Network Administration student at HOGENT. I wanted to move beyond manually installing and configuring individual servers and learn how to build a repeatable deployment process.

## The project

I used VMware Workstation to create seven Ubuntu Server 24.04 LTS virtual machines. Starting with empty virtual disks, I automated the operating system installation with reusable cloud-init seed media, then configured the machines centrally from Ubuntu running in WSL using Ansible over SSH.

The lab included monitoring, security monitoring, log management, web hosting, DNS and a basic Linux client. One web server was deployed as a full clone of another before their configurations diverged.

This repository contains **sanitized, reusable examples and a technical write-up** of that work. It is not a copy of the original course instructions or an export of my private lab.

## Architecture

```mermaid
flowchart TD
    A["Windows host · VMware Workstation"] --> B["Ubuntu Server ISO + per-host CIDATA seed"]
    B --> C["Ubuntu VMs · DHCP · SSH"]
    D["Ubuntu on WSL · Ansible controller"] -->|"SSH + sudo"| C
    C --> M["Monitoring · Zabbix"]
    C --> S["Security · Wazuh"]
    C --> L["Logging · Splunk"]
    C --> W["Web · Apache / NFS client / Kopia"]
    C --> N["DNS · BIND9"]
    C --> U["Ubuntu client"]
    W --> K["Full clone · second web server"]
```

All lab guests used VMware NAT and DHCP during deployment. WSL acted as the management workstation; no Ansible agent was installed on the guests.

## What I implemented

| Area | Work completed in the original lab |
|---|---|
| Provisioning | Reusable Ubuntu autoinstall configuration and per-host seed ISOs generated with Python and xorriso |
| Configuration management | Inventory, SSH host verification, privilege escalation and role-specific Ansible playbooks |
| Monitoring | Zabbix 7.0 LTS, MySQL, PHP/Apache and local agent; frontend and service checks |
| Security monitoring | Wazuh all-in-one deployment, dashboard and version-matched offline agent artifacts |
| Log management | Splunk Enterprise package installation; non-root service account, systemd startup and empty event index |
| Web and backup preparation | Apache, NFS client, a separate backup user, Kopia and offline agent packages |
| DNS | BIND9, recursive resolution testing, DNSSEC troubleshooting and Netplan resolver configuration |
| Virtualization | Full clone, unique guest identity and SSH keys, shutdown and baseline snapshots |

The original lab used versions of Ubuntu 24.04 LTS, Zabbix 7.0, Wazuh 4.x and Splunk Enterprise available at the time. This repository does not pin old vendor installers, distribute proprietary binaries, or assume trial licenses can be reset by cloning.

## Deployment evidence

The following screenshots are from my actual lab, captured during provisioning and configuration in December 2026.

**Ansible connectivity — all six initial managed hosts responding successfully**

![Ansible ping returns pong for six hosts](docs/screenshots/03-ansible-connectivity.webp)

**Repeatable configuration — Zabbix installation rerun with zero changes**

![Zabbix play recap with changed=0 and failed=0](docs/screenshots/04-zabbix-idempotency.png)

[View all eight deployment screenshots and explanations](docs/screenshots.md).

## What I learned

- **Provisioning and configuration are different layers.** Autoinstall creates the OS; Ansible configures the running system.
- **One template can deploy multiple VMs.** A small, host-specific seed supplies identity; the VMware display name is not automatically the Linux hostname.
- **Configuration should be repeatable.** Modules such as `apt`, `copy` and `service` express desired state instead of relying on a sequence of blind shell commands.
- **Automation still needs verification.** I checked login, services, HTTP responses, DNS queries and package versions rather than relying only on a successful play recap.
- **Troubleshooting is part of automation.** I encountered incorrect repository URLs, unknown SSH host keys, slow package installations, DNSSEC failures and service-account permission issues.

## Repository layout

```text
autoinstall/
  generate_seeds.py         # reusable seed generator
ansible/
  inventory.example.ini    # example DHCP addresses, never live credentials
  playbooks/
    verify.yml             # connectivity, identity and OS checks
    web.yml                # Apache + NFS client
    dns.yml                # BIND9 + loopback DNS check
docs/
  implementation.md        # original lab workflow and lessons
  troubleshooting.md       # actual problems and diagnostic approach
  screenshots.md           # original deployment evidence
  screenshots/             # original terminal captures
tests/
  test_seeds.py            # offline tests for rendered YAML
.github/workflows/
  validate.yml             # proposed CI: YAML, unit tests, Ansible syntax
```

## Reproduce the core workflow

### 1. Prepare the controller

On an Ubuntu/WSL controller:

```bash
sudo apt update
sudo apt install -y ansible sshpass xorriso openssl python3-yaml
git clone <your-repository-url>
cd linux-infrastructure-automation
```

### 2. Generate installation seeds

```bash
python3 autoinstall/generate_seeds.py --output output web01 dns01 client01
```

Choose a strong **lab-only** password when prompted. The generator creates a salted password hash separately for each seed. Do not commit generated ISOs or their contents.

Create empty test VMs, attach the Ubuntu Server 24.04 ISO as the primary CD/DVD and the relevant seed ISO as a second CD/DVD. Boot the installer and confirm the automatic installation.

**Warning:** the autoinstall uses the entire selected system disk. Use only disposable, single-disk test VMs with no valuable data. Do not attach these seeds to existing systems. Keep DHCP on the management network and disconnect both ISOs when installation completes.

### 3. Prepare the Ansible inventory

```bash
cd ansible
cp inventory.example.ini inventory.ini
```

Replace the example addresses with each VM's actual DHCP lease. Establish an SSH connection to each host first and verify its host fingerprint using the VM console.

```bash
ansible -i inventory.ini all -m ping -k -K
ansible-playbook -i inventory.ini playbooks/verify.yml -k -K
```

The example inventory uses SSH password authentication to demonstrate the lab workflow. In a long-lived environment I would prefer key-based authentication and secret management; never disable host-key verification just to make a connection succeed.

### 4. Apply role-specific configurations

```bash
ansible-playbook -i inventory.ini playbooks/web.yml -k -K
ansible-playbook -i inventory.ini playbooks/dns.yml -k -K
```

These examples configure the web and DNS roles only. The DNS playbook does not change the host's default resolver; it verifies BIND locally first. See the [implementation notes](docs/implementation.md) for the monitoring, logging and backup workflows and [troubleshooting notes](docs/troubleshooting.md) for the reasoning behind them.

### 5. Verify, then repeat

```bash
ansible-playbook -i inventory.ini playbooks/web.yml -k -K
```

Look for tasks that report no changes on a second run. Idempotency means the desired state is preserved without unnecessary changes; it is not guaranteed for every task or third-party installer.

## Scope and reproducibility

The original deployment was performed in a student lab, and the successful and unsuccessful steps documented here reflect that experience. The code in this repository is a cleaned-up reconstruction rather than a byte-for-byte export of the original WSL workspace. It should be reviewed and tested in a fresh lab before reuse. The core examples are intentionally smaller than the original deployment: they do not automatically install the full vendor stacks or prepare course-specific assets.

No real IP addresses, passwords, password hashes, VM images, assessment material or installation packages are included. The selected original screenshots retain my lab hostnames, terminal username and local project paths.

## References

- [Ubuntu Server autoinstall](https://canonical-subiquity.readthedocs-hosted.com/en/latest/tutorial/providing-autoinstall.html)
- [Ansible documentation](https://docs.ansible.com/projects/ansible/latest/)
- [Zabbix documentation](https://www.zabbix.com/documentation/7.0/en/manual)
- [Wazuh documentation](https://documentation.wazuh.com/)
- [Splunk documentation](https://help.splunk.com/)
- [BIND 9 documentation](https://bind9.readthedocs.io/)
- [Kopia documentation](https://kopia.io/docs/)

## AI-Assisted Development

I am a Systems and Network Administration student at HOGENT with a particular interest in Digital Forensics and Incident Response (DFIR).

AI was used to assist with writing Ansible playbooks, generating automation scripts and documenting this project. My involvement focused on infrastructure deployment, configuration, troubleshooting and validating the results in a virtualized lab environment.

The goal was not to demonstrate independent software development skills, but to develop a practical understanding of infrastructure automation and build a foundation for future security monitoring, log analysis, digital forensics and incident response projects.
