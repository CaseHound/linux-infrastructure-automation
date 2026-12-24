# Troubleshooting lessons

These are problems I encountered in the lab and the diagnostic reasoning I learned. Examples use generic names and do not contain real lab credentials.

| Symptom | Finding / action | Lesson |
|---|---|---|
| VM falls back to PXE | Bootable Ubuntu ISO and non-bootable seed were in the wrong optical drive order | Check virtual hardware before debugging installer YAML |
| Password field invalid | The YAML password placeholder remained unchanged | Validate configuration before generating the seed |
| Installer appears stuck | Package logs showed updates were still being applied | Check activity before interrupting an installation |
| SSH service inactive | Socket activation was listening on port 22 | Inspect both service and socket |
| Ansible cannot authenticate unknown host | WSL had its own known_hosts database | Verify fingerprints in the console, then register them |
| Wazuh installer returns 403 | Generic installer URL replaced with a version-specific vendor URL | Verify vendor download paths |
| Zabbix repository returns 404 | Corrected the package location using the official repository index | Verify download URLs before automating |
| Splunk refuses root or reports permissions errors | Started with its dedicated service account, corrected ownership in the fresh installation and configured boot-start after stopping it | Distinguish application credentials from Linux service accounts |
| BIND returns SERVFAIL | Log showed a broken DNSSEC trust chain; query with checking disabled succeeded. Public forwarders restored resolution with validation retained | Isolate the failure rather than disabling DNSSEC globally |

## Useful diagnostics

On fresh Ubuntu guests:

```bash
hostname
ip -br address
systemctl is-active ssh.socket
sudo ss -lntp
sudo tail -n 30 /var/log/dpkg.log
```

For BIND:

```bash
sudo named-checkconf
sudo journalctl -u named -n 40 --no-pager
dig @127.0.0.1 example.org
dig @127.0.0.1 example.org +cdflag
resolvectl status
```

The second DNS query is a diagnostic only: it requests that DNSSEC checking be skipped for that query. It is not a recommendation to globally disable validation. Before switching Netplan to a local resolver, verify that BIND can resolve names and that the configured interface remains reachable. Systemd-resolved may report its stub address (127.0.0.53) in dig output even when its upstream is local BIND (127.0.0.1).

For Ansible from the controller:

```bash
ansible-inventory -i inventory.ini --graph
ansible -i inventory.ini all -m ping -k -K
ansible-playbook -i inventory.ini playbooks/web.yml --syntax-check
```

A successful ping means Ansible can authenticate and execute its module; it does not prove that the intended application is healthy.
