-- Seed rows mirroring the committed content files in content/
-- (regenerate with:  python3 render.py --db cv.db --content-dir content).
--
-- load with:  sqlite3 cv.db < seed.sql   (after mcp_server.py created the
-- schema), or run mcp_server.py once then render.py against this file.
--
-- Everything here is published = 1 (live site content).
-- Sections are ordered newest first within each type: projects, skills,
-- experience, education, hobbies. Anything personal (phone, email,
-- tax/transcript data, third-party references) is deliberately NOT in this file.

INSERT INTO projects (role, organization, start_year, end_year, end_label, description, url, sort_order, published) VALUES
  ('ticker-ml: time-series forecasting', 'Python, PyTorch', 2026, NULL, '',
   '- Built Dense, CNN and LSTM forecasting with purged splits, per-fold scaling and comparison against naive and statistical baselines.
- Added walk-forward evaluation with bootstrap confidence intervals, and documented negative results on hourly BTC prices alongside positive volatility results.',
   'https://github.com/Cairnstew-Projects/ticker-ml', 1, 1),
  ('opencode-ci: budget-gated AI agents in CI', 'Go, GitHub Actions', 2026, NULL, '',
   '- Designed a CLI and GitHub Action that checks spend limits and picks a fallback model before running a coding agent.
- Used OIDC in place of long-lived tokens and rolled the action out to 8 of my repositories.',
   'https://github.com/Cairnstew-Projects/opencode-ci', 2, 1),
  ('python-tofu: typed infrastructure as code', 'Python, OpenTofu, GCP', 2026, NULL, '',
   '- Built a Pydantic-based DSL and CLI that validates resources and renders deterministic OpenTofu configuration for around 20 GCP resource types.
- Backed it with unit tests, type checking, CI workflows and a NixOS VM integration test.',
   'https://github.com/Cairnstew/python-tofu', 3, 1),
  ('NixOS platform', 'Personal infrastructure', 2025, NULL, '',
   'Manage 7 host configurations, including x86_64, ARM64 and a GCP gateway, from one declarative repository with 70 encrypted secrets.

- Built a GitHub Actions gate covering formatting, workflow linting, evaluation of all hosts and Nix test suites.
- Set up Prometheus and Grafana monitoring, restic backups and memory-pressure hardening.
- Deployed an IPv6-only GCP recovery gateway giving SSH access over a reverse tunnel, independent of Tailscale.',
   'https://github.com/Cairnstew-Projects/nixos-config', 4, 1);

INSERT INTO skills (name, category, proficiency, description, sort_order, published) VALUES
  ('Linux & Nix/NixOS', 'Platform', '',
   'Seven-host declarative NixOS fleet (x86_64, ARM64, GCP IPv6 gateway) built with flake-parts and nixos-unified, with Home Manager, 70 agenix-encrypted secrets, restic backups and memory-pressure hardening.',
   1, 1),
  ('OpenTofu / Terraform', 'Platform', '',
   'python-tofu: typed Pydantic DSL rendering deterministic HCL for around 20 GCP resource types; tailscale-manager wraps the Tailscale Terraform provider; AWS Terraform in group coursework.',
   2, 1),
  ('Docker', 'Platform', '',
   'NixOS Docker daemon configuration and OCI container stacks (Ollama, Future AGI, ComfyUI); compose2nix-flake; Jenkins/Docker build pipeline in group coursework.',
   3, 1),
  ('GitHub Actions & CI/CD', 'Platform', '',
   'Single required gate covering formatting, workflow linting, evaluation of all hosts and Nix test suites (6,241 runs on nixos-config); author of opencode-ci, rolled out to 8 repositories.',
   4, 1),
  ('Tailscale & secrets (agenix)', 'Platform', '',
   'Declarative Tailscale networking, auth-key and ACL management via tailscale-manager, data-plane watchdog and MSS clamping; 70 agenix secrets managed via agenix-manager (NixOS module + TUI).',
   5, 1),
  ('Prometheus', 'Observability', '',
   'Node-exporter on fleet hosts, Prometheus collector scraping over Tailscale, restic backup exporter, and CPU/GPU power telemetry.',
   6, 1),
  ('Grafana', 'Observability', '',
   'Provisioned Prometheus datasource behind Caddy at /grafana with theme-aware dashboard settings.',
   7, 1),
  ('Python & PyTorch', 'ML and data', '',
   'PyTorch Dense, CNN and LSTM time-series forecasting (ticker-ml); Python CLIs and libraries including tickerkit, ticker-news-signals, researcher-python, paper-handler, python-tofu and spotify-toolkit.',
   8, 1),
  ('Walk-forward evaluation', 'ML and data', '',
   'Purged chronological splits, per-fold scaling, comparison against naive and statistical baselines, and bootstrap confidence intervals; documented negative results on hourly BTC prices alongside positive volatility results.',
   9, 1),
  ('Self-hosted LLM serving (Ollama, llama-swap)', 'ML and data', '',
   'Pinned Ollama OCI container with GPU passthrough and llama-swap gateway (OpenAI/Anthropic endpoints, on-demand model loading and idle unload); Future AGI embedding serving container.',
   10, 1),
  ('SQL & MongoDB', 'ML and data', '',
   'MongoDB data model with geographic boundaries in a Django application at Tres Reynas; SQLite-backed CV store; BigQuery SQL coursework.',
   11, 1),
  ('GCP', 'Cloud', '',
   'IPv6-only e2-micro NixOS recovery gateway; typed OpenTofu IaC for around 20 GCP resource types; Compute Engine, App Engine, Cloud Storage, IAP and BigQuery coursework.',
   12, 1),
  ('Kubernetes (minikube)', 'Coursework exposure', '',
   'Group DevOps coursework: Ansible playbooks installing kubectl/minikube and deploying a Docker image, with service creation and scaling.',
   13, 1),
  ('Ansible', 'Coursework exposure', '',
   'Provisioning and Kubernetes deployment playbooks in SE DevOps Coursework 2.',
   14, 1),
  ('Jenkins', 'Coursework exposure', '',
   'Declarative Jenkinsfile building, testing and publishing a Docker image in group DevOps coursework.',
   15, 1),
  ('Spark & BigQuery ML', 'Coursework exposure', '',
   'Big Data Platforms labs with PySpark/Databricks, Spark Streaming and MLlib; Big Data Landscape BigQuery and BQML labs.',
   16, 1);

INSERT INTO experience (role, organization, start_year, end_year, end_label, description, url, sort_order, published) VALUES
  ('Data Analyst and Research Intern', 'Tres Reynas at Nutty Brown LLC, Austin', 2024, 2025, '',
   '- Modelled property, ownership and records data in a Django and MongoDB application, including geographic boundaries.
- Researched ownership and development histories, working directly with the CEO.',
   '', 1, 1),
  ('Volunteer Analyst', 'Dripping Springs Art League', 2024, 2025, '',
   '- Automated Tableau reporting on membership, event participation and growth.',
   'https://artindripping.com', 2, 1),
  ('Data Analyst Team Lead (university capstone)', 'MyPossibilities', 2024, 2024, '',
   '- Led a team of eight, including partners from Sheffield Hallam University.
- Delivered an interactive Power BI dashboard on survey data and presented it to stakeholders.',
   'https://mypossibilities.org', 3, 1);

INSERT INTO education (role, organization, start_year, end_year, end_label, description, url, sort_order, published) VALUES
  ('MSc Big Data Technologies', 'Glasgow Caledonian University', 2026, 2027, 'expected 2027',
   'Relevant study: big data platforms, cloud computing, software engineering and DevOps, AI and machine learning. Group coursework: AWS infrastructure with Terraform, Jenkins, Docker and Kubernetes.',
   '', 1, 1),
  ('BSc Business Analytics and Artificial Intelligence', 'The University of Texas at Dallas', 2020, 2025, '',
   'Bachelor of Science in Business Analytics and Artificial Intelligence (May 2025).',
   '', 2, 1);

INSERT INTO hobbies (name, description, sort_order, published) VALUES
  ('Outside work',
   'Minecraft modding, 3D printing, Houdini/VFX, Godot experiments, and generative-system prototypes.', 1, 1);
