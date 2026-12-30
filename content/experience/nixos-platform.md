+++
title = "NixOS platform"
weight = 1
date = 2025-01-01
draft = false

[extra]
organization = "Personal infrastructure"
start_year = 2025
url = "https://github.com/Cairnstew-Projects/nixos-config"
+++
Manage 7 host configurations, including x86_64, ARM64 and a GCP gateway, from one declarative repository with 70 encrypted secrets.

- Built a GitHub Actions gate covering formatting, workflow linting, evaluation of all hosts and Nix test suites.
- Set up Prometheus and Grafana monitoring, restic backups and memory-pressure hardening.
- Deployed an IPv6-only GCP recovery gateway giving SSH access over a reverse tunnel, independent of Tailscale.
