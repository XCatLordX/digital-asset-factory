Execute the daily autonomous production pipeline by strictly following these 5 sequential steps:

### Step 1: Claim Next Task
1. Read `backlog/roadmap.json`.
2. Find the FIRST item where `"status"` is `"pending"`.
3. If no `"pending"` items exist, output `"NO_PENDING_TASKS"` and stop immediately.
4. Update that item's `"status"` to `"in_progress"` in `backlog/roadmap.json`.

### Step 2: Build Core Product & Automated Verification
1. Create the directory `products/<slug>/` (with subfolders `src/`, `tests/`, `demo-data/`, and `marketing/`).
2. Implement all technical specifications defined in the roadmap item inside `src/`. Ensure clean architecture, strict typing, and clear inline comments.
3. Generate realistic, industry-specific sample data (at least 30 records) inside `demo-data/` so the buyer sees immediate value upon launch.
4. Write an end-to-end verification test suite inside `tests/` that simulates a fresh buyer installation (checking `.env.example` loading, core workflows, and edge cases).
5. Run the test suite. **If any test fails, debug and fix the code until 100% of tests pass.** Do not proceed to Step 3 until all tests are green.

### Step 3: Write Buyer Documentation
Create a comprehensive, beginner-friendly `products/<slug>/README.md` containing:
- Value proposition & architecture overview (include a clean Mermaid diagram).
- Prerequisites & 5-minute Quickstart guide (exact terminal commands).
- Configuration guide explaining every variable in `.env.example`.
- Troubleshooting FAQ (top 3 common setup errors and fixes).

### Step 4: Generate Conversion-Focused Marketing Copy
Act as a direct-response SaaS copywriter and create `products/<slug>/marketing/launch-kit.md` containing:
1. **Product Title & Tagline** (benefit-driven, high clarity).
2. **Sales Page Copy (for LemonSqueezy/Gumroad):** Hook, problem agitation, bulleted feature-to-benefit list, "Who this is for / not for", and FAQ.
3. **X (Twitter) Launch Thread:** A 5-tweet technical breakdown thread showcasing how it works (Build in Public style).
4. **Reddit Value Post:** A non-spammy educational post tailored for `r/SideProject` or `r/IndieHackers` sharing architectural lessons learned while building this tool.

### Step 5: Package & Finish (Goal Condition)
1. Run a packaging script (or `zip` command) to bundle `src/`, `demo-data/`, `README.md`, and `.env.example` into `dist/<slug>-v1.0.0.zip` (exclude `tests/`, `marketing/`, `.git`, `node_modules`, and `__pycache__`).
2. Verify that `dist/<slug>-v1.0.0.zip` exists and is non-empty.
3. Update `backlog/roadmap.json`: set the item's `"status"` to `"ready_for_review"` and record the output zip path.
4. Output a structured completion report (Product Name, Test Results, Token/File Summary, and Next Steps for Human Review) and **STOP IMMEDIATELY**.
