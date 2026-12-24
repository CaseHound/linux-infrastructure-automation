# Implementation notes

## 1. Provisioning

I created the virtual hardware in VMware first (CPU, memory, thin virtual disks and a NAT adapter). I then prepared an Ubuntu-based WSL workspace. One autoinstall YAML supplied a local account, SSH, DHCP, disk layout and updates. Python generated a separate CIDATA ISO for every hostname. The main Ubuntu ISO remained the bootable installer; the small seed ISO was a second optical drive.

I tested the workflow on one VM before deploying the remaining servers. The installer recognized the seed and asked for confirmation before writing the disk. When the installer encountered an unmount error at the end, I verified that the installed filesystem and hostname existed before rebooting from disk. This was not a reason to ignore unrelated installation errors.

## 2. Configuration management

I installed Ansible on WSL, recorded DHCP leases in an inventory and tested SSH connections and sudo with the Ansible ping module. I kept password prompts interactive instead of placing passwords in the inventory. I used separate playbooks for the server roles so a failure in one role did not require reinstalling everything.

For example, the web playbook installed Apache and the NFS client, deployed a simple page and checked its HTTP response. I repeated the package installation playbook for Zabbix and observed a run with no changes, which illustrated repeatability.

## 3. Service workflows

| Role | Deployment approach | Verification |
|---|---|---|
| Web | Install Apache and NFS client with apt, deploy content using an Ansible copy task; prepare a backup account and install Kopia | HTTP response, user UID, installed package list |
| Monitoring | Install version-specific Zabbix repository package, server, frontend, local agent and MySQL. Create database and import schema as a separate phase | Service status, frontend login, package version |
| Security monitoring | Retrieve Wazuh's version-specific installation assistant and execute the all-in-one installer | Manager, indexer, dashboard and Filebeat active; dashboard access |
| Log management | Download an authorized Splunk Enterprise DEB, install it, initialize via the dedicated service account and enable systemd boot-start | Service active/enabled, web login, empty index |
| DNS | Install BIND9 and DNS tools; test local recursion, diagnose DNSSEC failures and configure local resolver | named-checkconf, dig, resolvectl |
| Client | Provision base Ubuntu only | OS, hostname, DHCP, SSH, sudo and VM resources |

Some tasks remained interactive, such as frontend initialization and checking licenses. I did not claim a completely unattended deployment. I also kept offline agent packages separate from installed agents, because preparing software for a later configuration step is not the same as enabling it.

## 4. Clone and snapshot workflow

For the second web server, I made a full clone of the first **before** applying the first server's additional backup preparation. I regenerated its machine identity and SSH host keys, checked both servers' identity and tested HTTP again. VMware's generated MAC address and guest-side identity are separate concerns.

I used powered-off baseline snapshots to make repeated lab exercises easier. A snapshot is not an independent backup, and a copied VM does not automatically receive a fresh commercial trial license.

## 5. What I would improve

- Use dynamic inventory or a controlled DNS naming scheme instead of maintaining DHCP lease addresses manually.
- Use role defaults and validated variables for vendor versions and optional features.
- Prefer credentials stored in a vault and SSH keys over shared passwords.
- Add installer checksum/signature validation and explicit package version pinning.
- Treat external vendor installers as potentially non-idempotent, with clear preconditions and postconditions.
- Add isolated integration tests for new OS images and record outcomes in CI.
- Run a final configuration audit and keep a separate recoverable backup, not only snapshots.
