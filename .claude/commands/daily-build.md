Execute the daily autonomous production pipeline by strictly following these 5 sequential steps:

### Step 1: Claim Next Task
Status lifecycle: `pending` → `in_progress` → `ready_for_review` (success) or `failed` (gave up). Only a human moves an item out of `failed` or `ready_for_review`. A missing `"attempts"` field counts as `0`.

1. Read `backlog/roadmap.json`.
2. **Resume interrupted work first.** If an item has `"status": "in_progress"` (a previous run was interrupted or could not finish):
   - Increment its `"attempts"` by 1.
   - If `"attempts"` is now greater than `3`, set `"status"` to `"failed"`, set `"failure_reason"` to `"exceeded 3 attempts"` (append the previous `"last_error"` if present), then continue to sub-step 3 to claim a pending item instead.
   - Otherwise, this is today's task. Inspect the existing `products/<slug>/` and `"last_error"`, keep the work that already passes, and continue from the first unfinished step below. Do not start over from scratch. Skip to Step 2.
3. Otherwise, find the FIRST item where `"status"` is `"pending"`. Set its `"status"` to `"in_progress"`, its `"attempts"` to `1`, and `"started_at"` to the current ISO-8601 timestamp.
4. If no `in_progress` or `pending` items remain, output `"NO_PENDING_TASKS"` and stop immediately.
5. Save `backlog/roadmap.json` and commit it before writing any product code, so an interruption leaves a resumable record.

### Step 2: Build Core Product & Automated Verification
1. Create the directory `products/<slug>/` (with subfolders `src/`, `tests/`, `demo-data/`, and `marketing/`).
2. Implement all technical specifications defined in the roadmap item inside `src/`. Ensure clean architecture, strict typing, and clear inline comments.
3. Generate realistic, industry-specific sample data (at least 30 records) inside `demo-data/` so the buyer sees immediate value upon launch.
4. Write an end-to-end verification test suite inside `tests/` that simulates a fresh buyer installation (checking `.env.example` loading, core workflows, and edge cases).
5. Run the test suite. **If any test fails, debug and fix the code until 100% of tests pass.** Do not proceed to Step 3 until all tests are green.
6. **Debug budget:** If tests are still failing after 5 fix-and-rerun cycles, stop working on it. Leave `"status"` as `"in_progress"`, write a short description of the failing tests and suspected cause into the item's `"last_error"`, commit the current work, output a short failure report, and **STOP**. The next run resumes it (Step 1), and Step 1 marks it `failed` after 3 attempts.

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
3. Update `backlog/roadmap.json`: set the item's `"status"` to `"ready_for_review"`, set `"output_zip"` to the zip path, set `"completed_at"` to the current ISO-8601 timestamp, and remove `"last_error"` if present.
4. Output a structured completion report (Product Name, Test Results, Token/File Summary, and Next Steps for Human Review) and **STOP IMMEDIATELY**.
