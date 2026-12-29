-- Seed rows mirroring the committed content files in content/
-- (regenerate with:  python3 render.py --db cv.db --content-dir content).
--
-- load with:  sqlite3 cv.db < seed.sql   (after mcp_server.py created the
-- schema), or run mcp_server.py once then render.py against this file.
--
-- Everything here is published = 1 (live site content).
-- Facts grounded in Sean's own resumes / AWS certificates; anything personal
-- (phone, email, tax/transcript data, third-party references) is deliberately
-- NOT in this file.

INSERT INTO skills (name, category, proficiency, description, sort_order, published) VALUES
  ('Nix / NixOS', 'Systems', 'Advanced',
   'Long-standing personal NixOS configuration ([Cairnstew/nixos-config](https://github.com/Cairnstew/nixos-config)) — a multi-host fleet (laptop, desktop, server, WSL) built on flake-parts and nixos-unified, with Home Manager and agenix secrets. Also several published Nix tooling repos: agenix-manager, tailscale-manager, dscnix, nixos-projectzomboid-servers, nixos-minecraft-modpacks, my-flake-templates, compose2nix-flake, uup-converter.',
   1, 1),
  ('NixOS module & tooling development', 'Systems', 'Advanced',
   'Author of published NixOS modules and tools: agenix-manager (declarative agenix secret management — NixOS module + TUI CLI), tailscale-manager (NixOS module + CLI managing Tailscale auth keys via Terraform), dscnix (Nix → DSC tooling), and nixos-projectzomboid-servers (declarative Project Zomboid dedicated servers + modpack catalogue).',
   2, 1),
  ('Linux administration & self-hosted infrastructure', 'Systems', 'Advanced',
   'Runs a private NixOS fleet: laptops, a desktop workstation, a headless server, and WSL instances. Self-hosted services include declarative Minecraft / Satisfactory / Project Zomboid game servers (nixos-minecraft-modpacks, nixos-projectzomboid-servers), packwiz modpack pipelines, Tailscale networking, and CI deployments via GitHub Actions.',
   3, 1),
  ('Python', 'Programming', 'Intermediate',
   'Used professionally for data work (Pandas) and web apps (Django) at an Austin research firm, and in published projects: python-tofu (typed Python DSL/CLI for GCP infrastructure with OpenTofu), uup-builder (Windows ISO tooling), uup-dump-api-py, kraken-python, x-python-api, comfyscripting, nixos-deploy-tool, overwatch_voice_lines, video-processing, and the SQLite-backed MCP tooling behind this site.',
   4, 1),
  ('Data science & machine learning', 'Data', 'Intermediate',
   'MSc Big Data Technologies coursework plus AWS Skill Builder courses (Fundamentals of Machine Learning and AI; Exploring AI Use Cases and Applications). Hands-on analytics: applied AI/ML coursework, the MyPossibilities capstone, sports analytics (sports-ml), ML dataset pipelines (video-processing, overwatch_voice_lines), a local Ollama/Qwen NixOS agent (nixos-manager), and a trading-bot framework with RL pipeline (kraken-trading-bot).',
   5, 1),
  ('Data visualization (Power BI & Tableau)', 'Data', 'Intermediate',
   'Built an interactive Power BI dashboard for the MyPossibilities capstone and automated Tableau reports and dashboards for the Dripping Springs Art League — membership trends, engagement patterns, and social media impact.',
   6, 1),
  ('SQL & databases (SQL, MongoDB)', 'Data', 'Intermediate',
   'Designed and managed a MongoDB database for property records at Tres Reynas, and used SQL with Pandas for data cleaning and transformation in capstone and volunteer analytics work.',
   7, 1),
  ('CI/CD & developer tooling', 'Programming', 'Intermediate',
   'GitHub Actions pipelines (Nix builds, GitHub Pages deployments, flake checks), flake-parts development shells, packwiz modpack tooling pipelines, reproducible dev environments for VS Code, Jupyter, Ollama, and Docker, and a Jenkins/SonarQube CI pipeline on Terraform-provisioned AWS EC2 (Group_4_Coursework_1).',
   8, 1),
  ('Minecraft modding (NeoForge / Fabric)', 'Game Development', 'Intermediate',
   'Minecraft mod development (tutorialmod, ProceduralDynamicTrees) and large-scale packwiz modpack administration (nixos-minecraft-modpacks, including the ~250-mod NeoForge 1.21.1 AllTheTech pack) for custom dedicated servers.',
   9, 1);

INSERT INTO experience (role, organization, start_year, end_year, description, url, sort_order, published) VALUES
  ('Data Analyst & Research Intern', 'Tres Reynas at Nutty Brown LLC', 2024, 2025,
   'Built a property-based web application in Django that integrates historical records with GIS tools to support municipal research.

- Designed and managed a MongoDB database for efficient property-record storage and retrieval
- Automated data-processing workflows in Python, improving research efficiency and data accessibility
- Research-backed data insights on ownership and development histories, working directly with the CEO',
   '', 1, 1),
  ('Nix ecosystem tooling (open source author)', 'Independent / open source', 2023, NULL,
   'Author of public Nix tooling that powers a personal multi-host fleet:

- agenix-manager — declarative agenix secret management (NixOS module + TUI)
- tailscale-manager — Tailscale auth-key management (NixOS module + CLI)
- dscnix — Nix to DSC translation
- nixos-projectzomboid-servers — declarative Project Zomboid dedicated servers for NixOS, plus a modpack catalogue
- nixos-minecraft-modpacks — packwiz modpack content and build helpers
- nixos-deploy-tool, my-flake-templates, compose2nix-flake, uup tooling',
   'https://github.com/Cairnstew', 2, 1),
  ('MSc Big Data Technologies', 'Glasgow Caledonian University', 2026, 2027,
   'Postgraduate study in big data technologies (School of Computing, Engineering & Built Environment; accredited by BCS, ACM, IEEE, QAA). Modules include Cloud Computing & Web Services, IoT, Big Data Platforms, Data Visualisation, Big Data Landscape, Software Development for Data Science, AI & Machine Learning, and Data Ethics & Research Methods — plus a 60-credit dissertation.',
   '', 3, 1),
  ('BSc, Business Analytics & Artificial Intelligence', 'The University of Texas at Dallas', 2020, 2025,
   'Bachelor of Science in Business Analytics and AI: data analytics, machine learning, business intelligence, and applied statistical modelling, capped by a survey-analytics capstone project for a local non-profit.',
   '', 4, 1),
  ('Data Analyst Team Lead (Capstone)', 'MyPossibilities', 2024, 2024,
   'Led a team of eight, including international partners from Sheffield Hallam University, to deliver an interactive Power BI dashboard analysing 2023 survey data for a non-profit serving people with intellectual and developmental disabilities.

- Automated data cleaning and transformation in Python (Pandas, SQL)
- Presented actionable insights and recommendations to stakeholders',
   'https://mypossibilities.org', 5, 1),
  ('Academic group projects (DevOps & cloud/web)', 'Glasgow Caledonian University', 2026, NULL,
   'Collaborative group coursework alongside the MSc: version-controlled team repositories covering software-engineering DevOps practice (SE DevOps Coursework 1 & 2, including a Jenkins/SonarQube CI pipeline on Terraform-provisioned AWS EC2) and cloud & web services coursework (GCP Compute Engine and App Engine).',
   'https://github.com/Cairnstew/SE-DevOps-Coursework-1', 6, 1),
  ('Volunteer Analyst', 'Dripping Springs Art League', 2024, 2025,
   'Automated Tableau reports and visualisations tracking membership trends, event participation, and growth; built maps and dashboards analysing member engagement, registration patterns, and social media impact; assessed Founding Circle membership benefits.',
   'https://artindripping.com', 7, 1),
  ('Game server administration', 'Self-hosted infrastructure', 2023, NULL,
   'Declarative Minecraft, Satisfactory, and Project Zomboid dedicated servers on NixOS, with packwiz-managed modpacks and shipped player defaults (public: nixos-projectzomboid-servers, nixos-minecraft-modpacks) — reproducible, Nix-built infrastructure for community servers.',
   'https://github.com/Cairnstew', 8, 1);

INSERT INTO hobbies (name, description, sort_order, published) VALUES
  ('Minecraft modding & modpacks',
   'Mod development for NeoForge and Fabric, plus building and shipping large packwiz modpacks (including the ~250-mod NeoForge 1.21.1 AllTheTech pack in nixos-minecraft-modpacks) with shipped configs, datapacks, and keybinding defaults.', 1, 1),
  ('3D printing & digital fabrication',
   'CAD work in FreeCAD (including macro development) and CADQuery, print projects, and terrain generation with Gaea.', 2, 1),
  ('Digital art & VFX pipelines',
   'Houdini addon development (PXL-Render), ComfyUI / Stable Diffusion workflows, procedural VFX, voice-cloning dataset tooling (overwatch_voice_lines), and VOD-to-transcript pipelines (video-processing).', 3, 1),
  ('Game development',
   'Godot experiments (godot-python-template using py4godot, game-template, Card-Assets) with procedural generation and asset pipelines.', 4, 1);