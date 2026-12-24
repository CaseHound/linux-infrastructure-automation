# Deployment screenshots

These are original terminal screenshots captured during the December 2026 VMware/WSL lab. They show the actual deployment, not a fresh run of the reconstructed example playbooks in this repository. A successful installation does not necessarily mean every application feature was tested.

## 1. Automated provisioning

![Five additional host-specific seed ISOs generated successfully](screenshots/01-seed-generation.webp)

The seed generator produced separate CIDATA images for the remaining machines. This let me reuse the installation configuration while providing individual host identities.

## 2. SSH readiness

![MON01 SSH socket active, enabled and listening on port 22](screenshots/02-ssh-verification.png)

I verified the SSH socket before using the VM as a managed Ansible host.

## 3. Ansible connectivity

![Six Ubuntu hosts return SUCCESS and pong from Ansible](screenshots/03-ansible-connectivity.webp)

All six initial Linux hosts responded to Ansible's ping module. This verifies remote execution and Python availability, not ICMP reachability alone.

## 4. Zabbix: repeatable installation

![Second Zabbix playbook run with five successful tasks, zero changes and zero failures](screenshots/04-zabbix-idempotency.png)

The initial run reported two changes. On the second run, the five tasks reported `changed=0` and `failed=0`. This is a practical example of idempotency for that installation sequence.

## 5. Zabbix: database and service configuration

![Zabbix database creation, schema import, password configuration and service restart recap](screenshots/05-zabbix-configuration.png)

I separated the application installation from database initialization and service setup. The configuration play completed without failures. The password prompt is visible, but the password itself is not.

## 6. Splunk Enterprise installation

![Ansible Splunk package installation recap with three successful tasks and zero failures](screenshots/06-splunk-installation.png)

The playbook installed the downloaded package. Service startup still required separate configuration.

## 7. Splunk service verification

![Splunkd systemd service enabled and active](screenshots/07-splunk-service.webp)

After resolving the non-root execution requirement, I verified that Splunkd was running and enabled at boot.

## 8. BIND DNS installation

![BIND configuration play recap with three successful tasks and zero failures](screenshots/08-bind-installation.png)

Ansible installed BIND and DNS utilities and ensured the service was started. Later DNSSEC troubleshooting and query checks are described in [troubleshooting.md](troubleshooting.md).

---

[Back to the project overview](../README.md)
