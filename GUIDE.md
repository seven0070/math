# Renaissance 28 • Proof studio

Open Studio28/ProofStudio.html locally. Select a research terminal, choose Altered claim and press Play. The first false formula agrees at zero. The integer table shows where the equality breaks. Select the Lean section to inspect the statement, proof and file digest. Use Separate terminal to keep a second case visible. The source shelf searches ten reading notes and links to the referenced works. The notes are modern paraphrases and applications. Full historical texts are not bundled. Save research notes exports the active claim, source link and your text. Browser notes are local to a terminal and browser origin.

## Custom calculations and chalkboards

Use Python 3.10+ in the extracted Renaissance28 folder. The new stage needs no language model or provider account. The existing optional model features are unchanged.

    python3 -m pip install -r requirements28.txt
    python3 dashboard.py

Open Proof studio and expand Check your own polynomial identity. Enter the two sides separately. The checker accepts one variable x, integer literals up to 10000, addition, subtraction, explicit multiplication, parentheses and positive integer powers up to 8 on variable expressions. Each side is limited to 160 characters with a conservative degree bound of 12. Use an ASCII minus. Expressions are parsed by a restricted grammar. No user code is executed. Continue in chalk room sends the claim and result to the matching member in that dashboard tab. Save custom work before leaving the page. Separate terminal opens the preset case for that member.

    python3 algebra28.py --check "(x+1)^2" "x^2+1"
    python3 algebra28.py --check "(x+1)^2" "x^2+2*x+1"

SymPy expands the difference. A second method evaluates each original expression with Python integers at d+1 distinct inputs for an upper bound d on the degree of the difference. A nonzero polynomial over the rationals has at most d distinct roots. An unequal pair gives a counterexample. These methods share the input parser. The labels identify simulated proposer and reviewer roles. Calculations are deterministic. The roles do not hold an AI conversation.

## Formal verification

The supplied Studio28/Seminar.lean file was checked with Lean 4.19.0 and Mathlib v4.19.0 using Mathlib.Tactic.Ring. The 20 theorems consist of ten integer identities and ten negations of deliberately perturbed universal claims. The negations are proved by selecting explicit counterexamples. Studio28/results.json contains the inputs, arithmetic checks, statements and SHA-256 of the checked Lean source. This is a local build record. Verify the source independently when relying on it.

Lean and Mathlib binaries are not included. With elan and Git available, prepare the pinned project once. This downloads dependencies.

    cd ProofProject
    lake update
    lake exe cache get Mathlib/Tactic/Ring.lean
    lake env lean ../Studio28/Seminar.lean
    cd ..

From the Renaissance28 directory a custom proof can then be checked in the prepared project.

    python3 algebra28.py --check "(x+1)^2" "x^2+1" --lean --project ProofProject
    python3 algebra28.py --lean --project ProofProject

With a matching Lean and Mathlib already available on PATH and LEAN_PATH, omit --project. Running without --check builds a fresh bundle under RENAISSANCE_HOME/ProofStudio or ~/RenaissanceJournal/ProofStudio. Omitting --lean labels the rebuilt bundle unchecked. The dashboard uses the shipped benchmark file and marks all interactive custom claims as unchecked by Lean. The saved digest covers the original benchmark source only.

## Notebooks, scope and tests

Studio28/Terminal01.ipynb through Terminal10.ipynb are editable Jupyter notebooks with saved outputs. Each includes a historical reading note, two modern exercises, symbolic residuals, integer checks and Lean examples. The release cells were run in separate IPython processes, one per notebook. The Jupyter socket transport was unavailable in the build environment. Use JupyterLab with SymPy to edit a copy. After edits update the degree bound and regenerate any corresponding Lean statements. The prewritten proofs apply only to the original claims.

Stage 21 remains deferred by design. Stages 22–28 cover symbolic and formal checking, ten workspaces, source lookup, independent arithmetic review, line-by-line playback, benchmark tests and dashboard integration. This is a bounded algebra workshop. It does not establish general research ability or a result on P versus NP.

    python3 -m unittest test28
    python3 -m unittest discover

The optional browser28.py integration test requires Playwright and Chromium. The earlier modules and their dependencies are documented below.

## Renaissance 20 • Ten research terminals

Open Institute20.html in a browser to explore a completed experiment. No account, installation or network is needed. Select a terminal, choose a round and press Replay. Open several separate terminals to compare their forecasts. The colored history buttons jump to past calculations.

## Run on your computer

Use Python 3.10+ in the extracted Renaissance28 directory. On Windows substitute py for python3. No extra packages are needed for the new experiment.

    python3 dashboard.py

Select Research observatory and Run local round. Choose a terminal and Continue in chalk room to write on the checked calculation. The browser archives the previous text and transfers the current draft. Screenshot important freehand work first. The supplied report is a snapshot, separate from your own journal.

    python3 research20.py run --rounds 60
    python3 research20.py status
    python3 research20.py memory --member 6
    python3 research20.py report

Run the first command with a fresh RENAISSANCE_HOME to reproduce the supplied experiment from the beginning. The report shows the most recent 60 completed rounds. The SQLite file room20.db keeps older rounds under RENAISSANCE_HOME or ~/RenaissanceJournal. Forecasts, peer responses and checked results are separate records. The memory command prints the selected member's checked results. Local models stay fixed for meaningful testing. They do not learn from earlier answers.

## Continuous local work and recovery

    python3 research20.py run --rounds 0 --delay 30

This foreground worker repeats the local experiment until interrupted. It does not install a system service. Only one worker should run per journal. The delay is in seconds between rounds. The same 60 cases cycle indefinitely with rotating review assignments. Longer operation consumes disk space and creates repeated observations. Use a second terminal in the same environment to request a pause.

    python3 research20.py stop
    python3 research20.py unlock
    python3 research20.py run

Wait until the first process exits before unlocking. A stop request takes effect between saved steps, after any active request or sleep. Ctrl+C also stops the worker. Restarting run resumes any incomplete round and skips saved steps. A response lost before commit may be billed again. Use report to rebuild the HTML at any time. Reload the dashboard to see the latest completed work. No worker is running in the delivered files.

## Optional language-model terminals

Use the seminar fields in models12.json or RENAISSANCE_MODEL_1 through RENAISSANCE_MODEL_10. A shared RENAISSANCE_MODEL is a fallback. Set RENAISSANCE_URL to the full chat completions endpoint, with RENAISSANCE_KEY in the process environment if needed. A dedicated RENAISSANCE_URL_6 uses RENAISSANCE_KEY_6. Never put secrets into profiles, model labels or prompts. The default endpoint is loopback port 11434. Provider accounts and weights are not bundled.

    python3 research20.py status --mode endpoint
    python3 probe.py --members 1,2,3,4,5,6,7,8,9,10 --send
    python3 research20.py run --mode endpoint --send
    python3 research20.py report --mode endpoint

The status command is offline. The probe makes ten potentially billable arithmetic checks. A new endpoint round makes twenty potentially billable calls, ten blind forecasts followed by ten reviews. Unlimited endpoint runs are disabled. The existing per-launch request cap defaults to 21. Each request includes a simulated role profile, a six-vertex graph and up to three prior checked results for that role. Reviews also include the assigned peer's forecast and explanation. A different provider may therefore receive a peer's text. Use only approved endpoints. Keep reports private. Model labels cannot authenticate provider identity. To change endpoint configuration or profile content use a fresh journal. Operator-supplied credentials stay outside the database.

## Experiment and validation

The question is how many proper colorings a graph has using three named colors. Only six-vertex simple undirected graphs are considered. Vertex labels are distinct and colors can be unused. The program groups the 32,768 edge masks by permutation into 156 shapes, then uses a seeded split of 96 training and 60 held-out shapes. Ten small local nearest-neighbor models each fit 72 training shapes using different seeded samples and weights on sorted degrees, edge count, triangle count and four-cycle count. Each predicts the median count of its three closest training examples. Names identify workspaces and do not establish historical authenticity.

On the first pass 291 of 600 predictions were exact (48.5%). Always guessing zero, the most common training answer, gives 100 of 600 (16.7%). The ten scores share the same 60 test graphs. They are correlated. These results cannot be read as a ranking of historical figures or as evidence of improvement over time.

Each reviewer receives a different terminal's proposal, rotating through the other nine terminals over nine rounds. All offline reviewers use the same exhaustive method. Their answers are deterministic checks, not independent AI discoveries. The second method counts partitions into one, two and three nonempty independent groups. Multiplying these counts by 3, 6 and 6 gives the number of labeled colorings. Both methods agreed on all 156 shapes. Reports recheck stored counts. Only this finite claim is verified. No prose, general proof, historical reconstruction or P versus NP result is certified.

## Development coverage

| Stage | Delivered | Scope |
|---|---|---|
| 14 | Ten model assignments and endpoint probes | Local predictors tested. External routes exercised with a loopback test service only |
| 15 | Automatic predictions and individual board playback | Fixed graph experiment |
| 16 | Per-role SQLite memory | Separate local and endpoint histories |
| 17 | Rotating critiques and correction records | One review per proposal |
| 18 | Exact count verification | Two finite methods. The earlier optional Lean example remains separate |
| 19 | Continuous local worker, pause and recovery | Restart by command after process exit |
| 20 | Observatory, handoff to chalkboards and reproducibility tests | Local benchmark only. Live language-model and external scientific validation remain open |

    python3 -m unittest test20
    python3 -m unittest discover

The complete legacy suite also uses Node.js 22.22+ and optional g++ checks. To exercise the pinned Feynman CLI use npm ci --ignore-scripts and set RENAISSANCE_TEST_FEYNMAN=1 and FEYNMAN_TELEMETRY=off before discovery. Browser checks use python3 browser20.py with Playwright and a Chromium executable, optionally specified by CHROMIUM. No external language-model request is needed for the tests.

## Renaissance 13 • Chalk room

Open ChalkRoom.html in a modern browser. Select a simulated researcher, then use Open separate window to put that board beside another. All boards shows the ten latest pages together. Play remaining examples advances each scripted lesson in parallel. Play or Next line on one board advances just that example. Load example restarts it and archives the current text.

Draw with a mouse, stylus or finger. White, Gold, Eraser and Undo stroke affect the freehand layer on the current page. Type an equation and press Enter to write a line. Type a question and choose New problem to archive the current work and begin a blank board. The arrows move between pages. Save transcript exports written lines for that researcher, including earlier problems. Drawings stay in browser storage. Keep a screenshot for permanent copies. Storage and cross-window updates for local files vary by browser. Use one editor per member and prefer the dashboard for window synchronization.

## Optional model replies

Run python3 dashboard.py from this folder and open the chalkboard link. A member with a configured seminar model in models12.json or the environment can use Ask model. Each click sends one potentially billable request including that profile, the current problem and up to 4,000 characters of recent text including the input. It excludes drawings and other boards. Model lines are unverified. Examples are prewritten, manual lines are your own, and no historical person participated. The local dashboard and standalone file use separate browser storage. A new dashboard port also starts a new browser storage origin.

## Separate system terminals

Run the following commands in different terminal windows for Einstein and Newton. Use any number 1 through 10 in roster order.

    python3 terminal13.py 6
    python3 terminal13.py 7

Type equations as notes. Use /example for a worked example, /show for that member’s log and /quit to close. The command /send followed by a question sends one model request including up to 4,000 recent transcript characters. These text logs are separate from browser boards and persist under ~/RenaissanceJournal/boards or RENAISSANCE_HOME/boards. Keep them private. The terminals record mathematical work and do not execute shell commands or verify proofs.

The embedded Caveat font includes its OFL license. To rebuild the standalone file run python3 -c "import terminal13; print(terminal13.render())" > ChalkRoom.html in a UTF-8 shell.

## Renaissance 12.0 • Performance Lab

Open PerformanceLab.html in a browser. Choose a topic and try one exercise. Each of the ten topics has twelve forms. Use the retry control after a miss to practice with a different example. For manual pairs, copy the two prompts into separate fresh chats with the same model and settings. Paste the JSON replies and record the model name. Browser history stays in that browser for that page where local storage is available. Download a backup before moving files. The download is for inspection, with no import function.

## Evaluate the ten simulated roles

Use Python 3.10+ from the extracted Renaissance28 folder. The following commands make no model requests.

    python3 evaluate12.py demo
    python3 evaluate12.py list
    python3 evaluate12.py plan --members 8 --topics all --form 1

Demo creates deliberately synthetic pairs with occasional errors. Open the printed report path or use Performance Lab in the local dashboard. Personal practice, manually recorded pairs, synthetic tests and configured endpoint replies have separate histories.

In models12.json set seminar and feynman model identifiers for each member as needed. Keep credentials out of this file. Blank entries inherit defaults. RENAISSANCE_MODEL_8 and RENAISSANCE_FEYNMAN_MODEL_8 override the file for member 8. The evaluation uses seminar assignments, then the --model fallback or RENAISSANCE_MODEL. The seminar chair still needs a global model. For endpoint setup see the provider instructions below. An optional RENAISSANCE_URL_8 needs its own RENAISSANCE_KEY_8 if authenticated.

Only use --send when ready for potentially billable requests. This example sends 20 requests, one neutral and one profiled prompt per exercise in randomized order. The default without selectors tests all ten members on topic 1. The default limit is 21 requests per launch.

    python3 evaluate12.py run --members 8 --topics all --form 1 --send
    python3 evaluate12.py list
    python3 evaluate12.py report

After an interruption use python3 evaluate12.py resume 3 --send with your actual run ID. Saved replies are skipped, including malformed replies. A provider may still bill for a response lost before saving. The stored plan fixes prompts and model names. A changed endpoint address blocks resumption. Keep the journal private. It contains prompts and raw responses in evaluation12.db and the exported PerformanceLab.html under ~/RenaissanceJournal or RENAISSANCE_HOME.

Repeat the same run to compare completed pairs with earlier matching questions, profile text, instructions, model label and endpoint address. Provider changes behind a model label can go undetected. Scoring checks integer answers and requires a nonempty explanation. Review the reasoning yourself. These are practice questions with visible answer keys, so scores cannot establish general ability, historical authenticity or progress on P versus NP.

## Renaissance 11.0 • Ten workspaces and a shared reading room

## Start in the browser

Open Institute.html locally. Select any lead in the roundtable to see a claim, source excerpt and assigned reviewer. The ten worked notes are scripted teaching examples. No historical person participated. Source opens the underlying study. Select text there to attach it to your draft. Record Keep, Request revision or Dispute to save a journal entry. Earlier disagreements remain visible. Download your journal before closing the page. Browser storage for local files varies. Only the last 100 entries are included in each transfer. Export periodically if you have more.

The TenWorkspaces directory contains a prepared Feynman study for each member. Open the EvidenceDesk.html inside a member folder to see the source and assigned methods. Those copies are templates. The live dashboard stores new work in your home journal, separately from the distribution.

## Run the institute locally

Use Python 3.10+ and Node.js 22.22+ in the extracted Renaissance28 folder. On Windows use py instead of python3 if needed. The local workflow needs no model account or npm downloads.

    python3 dashboard.py

Open Institute, then load the example. It adds one shared study and one historical reading note to each member shelf. You can also paste a new text, choose a shelf and generate a roundtable or study folder. To transfer decisions from Institute.html, load the example first. Use Journal → Show transfer JSON, copy the result, then paste it under Import a shared review journal. Export a new offline roundtable to see merged entries.

Each shared discussion is tied to the exact UTF-8 text by SHA-256. The importer checks the quoted substring, role assignment, decision and required fields. It rejects the entire batch on a bad quotation, skips duplicates and keeps conflicting decisions. Quotation presence is not verification of meaning or reviewer identity. The register contains unverified operator notes. They are never treated as automatic truth or model training data.

## Command line

    python3 collective.py init
    python3 collective.py list
    python3 collective.py list --member 8
    python3 collective.py team 58afd0def782
    python3 collective.py submit Discussion.json
    python3 collective.py notes 58afd0def782
    python3 collective.py desk 58afd0def782

The example ID is 58afd0def782. The team command creates ten fresh study folders from a shared source. The desk command prints the path of the exported offline roundtable. Import your own .txt or .md file or a flat directory of up to 50 UTF-8 files using ingest. A workspace contains only the selected source, its project metadata, role templates, and any explicitly included discussion. No other shelf documents are sent automatically.

    python3 collective.py ingest ./readings --member 8
    python3 collective.py ingest ./paper.md
    python3 collective.py prepare 58afd0def782 --member 8 --discussion

Use the ID from ingest instead of the example ID to work with your own text. Empty documents, symlinks and unsupported file types are not ingested. A failed batch does not partially update the collection. Text is limited to 500,000 characters per file. Equal content shares storage even with different filenames. Shelf 0 is shared. A member can select its own documents and shared documents. Shelves organize local records and are not user access controls. Keep the database and study folders private. They are unencrypted and stored in RenaissanceJournal/collective under your home folder or under RENAISSANCE_HOME/collective.

## Optional two-pass Feynman review

Use the CLI installation and provider setup in the version 10 section below. Run init once. A single review uses run. A pair uses two sequential Feynman invocations. Both require explicit --send.

    python3 collective.py pair 58afd0def782 --member 8 --send

The example lead is Gauss and the paired reviewer is Ramanujan. Override the provider with --model provider/model and optionally --reviewer-model provider/model. If configured, both providers can see the shared source, and the second receives the first report. Check permissions, costs and confidentiality before using the command. Each invocation can make multiple provider calls. Add --discussion only to include the merged human notes. Never pass untrusted material to a tool-enabled model outside a suitable isolation boundary.

The second pass starts only after the first has produced a structurally complete review. A separate workspace receives the original article and a copy of the first report. The second assignment asks for a check against the article. The exchange folder contains both reports and their hashes. Missing files or an interrupted run leave the exchange incomplete. The two roles need not be independent models. Tool tests used a synthetic local provider, not a scientific reviewer. A human should resolve disagreements in the journal.

## New worked study

Run python3 branches.py to check all 41,356 ordered two-stage count tables. The study separates uniformly sampling a branch first from uniformly sampling one leaf from the whole tree. For a fixed label, the second probability minus the first equals the population covariance of branch size and label rate divided by average branch size. The argument assumes uniform sampling inside each branch. It does not generalize to deeper local choices without additional conditions.

## Testing

The standard suite is shown below. Set RENAISSANCE_TEST_FEYNMAN=1 after installing the locked CLI to include the synthetic loopback provider tests. The C++ checks require g++.

    python3 -m unittest test test4 test5 test6 test7 test8 test9 test10 test11 test12 test13

## Version 10 • Companion Feynman integration

## Start here

Open ExampleStudy/EvidenceDesk.html locally. Try a lead, a reviewer and a workflow. Copy the brief to an AI chat if desired. Pair selection in this view changes that prompt only. The offline page has no model, file uploads or background network access.

The software integration uses [Companion-Inc/feynman](https://github.com/Companion-Inc/feynman), version 0.5.85 from the official @companion-ai/feynman npm package. The research software and the historical Richard Feynman simulation are separate. The built-in demonstrations do not represent an assessment by the repository authors or a live AI review.

## Three ways to use it

1. Read the precomputed example without installing anything. The data, extracted sections and input fingerprints are included in ExampleStudy.
2. Generate new local workspaces with Python 3.10+ and Node.js 22.22+ using the included Feynman modules. No account or npm download is needed for this step.
3. Install the complete CLI and configure a provider only if you want model-assisted research. Provider usage can cost money and can send data to external services.

Open a terminal in the extracted Renaissance28 folder. Substitute py for python3 where appropriate on Windows.

    python3 dashboard.py

Expand Companion Feynman on the dashboard. Leave both fields blank for the worked example. For a new study paste project JSON from ResearchLab.html. You may also paste a Markdown article. The dashboard prepares files only. Open EvidenceDesk.html in the study folder reported by the dashboard. To change the two assigned researchers, change the numeric lead and reviewer IDs in your project JSON before preparing a study.

### Command line preparation

    python3 bridge.py prepare
    python3 bridge.py prepare --project project8.json
    python3 bridge.py prepare --project Project.json --paper Article.md

With no project specified the bridge reruns the local count and examines the counterexample from project9.json. A supplied project uses its own fields and receives no automatic mathematical validation. Paper input is UTF-8 Markdown or plain text of up to 500,000 characters. For best results use headings Abstract, Methods, Results, Limitations and Conclusion. Extraction merely identifies sections. Empty or missing sections are flagged.

The bridge creates a fresh study under RenaissanceJournal/feynman in your home directory or under RENAISSANCE_HOME/feynman. Keep the study private. It contains plain-text evidence and role files. The generated AGENTS.md uses Feynman's project scaffold. Feynman's section extractor produces notes/sections.json and its command reader loads the workflow descriptions. The ten role files are interpretive methods for a single lead and reviewer assignment. They do not start ten separate model agents. The example uses Gauss and Ramanujan.

### Optional full CLI

Install the pinned version and its dependencies and check the CLI. Node 24 was used for testing.

    npm ci --ignore-scripts --no-audit --no-fund
    python3 bridge.py doctor
    npm exec --offline -- feynman setup

The setup command is interactive. Configure a model you are authorized to use. The bridge disables Feynman telemetry for its own subprocesses. Set FEYNMAN_TELEMETRY=off before separate manual CLI runs if desired. The provider configuration is separate from the Python seminar's RENAISSANCE_MODEL and RENAISSANCE_URL.

Choose one workflow for each study. Each command prepares a new workspace from the supplied inputs. Preview the same inputs with prepare before running. To override the configured provider, append --model provider/model.

    python3 bridge.py run --workflow review --send
    python3 bridge.py run --workflow lit --project project8.json --send
    python3 bridge.py run --workflow compare --project Project.json --paper Article.md --send

Each invocation runs the actual Feynman CLI with a one-shot slash prompt. It can search externally and use local file and shell tools. A separate working directory is not a security sandbox. Only use trusted material in an appropriately isolated environment. The Python request cap does not bound calls or tool use within Feynman. The bridge sets a 30-minute process timeout. No CLI workflow starts from the offline HTML, dashboard or local research queue.

### Inspecting the result

Read outputs and receipt.json. Collection records output file hashes and URL strings. A review requires a plan, evidence notes and final report under the expected slug. A literature review requires matching provenance. Comparison checks for a final comparison file. The collector flags changed inputs and missing files. These are structural checks. It does not verify that citations support claims, authenticate the author, guarantee safe content or formally verify proofs. URL strings are not automatically fetched. To inspect an existing trusted study again use the actual directory in place of STUDY_PATH.

    python3 bridge.py collect --workspace STUDY_PATH --workflow review

Use the correction register for manually reviewed changes. No generated critique is promoted automatically. The version 9 result remains a finite mathematical observation. The local check independently recomputes F's legal paths and matches terminal graphs by permutation. It recounts the stored dataset rather than regenerating the 377-shape classification.

### Provenance and tests

vendor/feynman contains selected unmodified MIT-licensed files from the pinned distribution, with license and notice. The full dependencies are not included in this ZIP. Tests use a synthetic OpenAI-compatible service on loopback for the optional real CLI test. It simulates reading the article, writing three files and finishing. No live provider result is claimed. After npm ci, enable the CLI test in a POSIX shell with the following command.

    RENAISSANCE_TEST_FEYNMAN=1 python3 -m unittest test test4 test5 test6 test7 test8 test9 test10

The legacy graph tools below remain usable with Python alone. Cross-checks in C++ need a compatible compiler.

## Conjecture lab

Open ConjectureLab.html in any modern browser. The file contains its own data and runs without a model, network access or installation. Select Original shape F to answer the previous project question. Choose Counterexample to see why it fails in a broader family. Open Complete sequence audit to see the four or 121 explicit paths. Edge 23 means the edge between vertices 2 and 3. A move to a child representative can relabel vertices. The audit keeps the original labels.

In Test a conjecture, select a rule and inspect its example. Download a JSON project to import into ResearchLab.html or to submit to the director. The chosen lead and reviewer are simulated Gauss and Ramanujan roles. Those roles have not supplied an independent opinion. The included project9.json illustrates a rule contradicted by F itself. Use the existing journal and explicitly configured model workflow for a live discussion.

### Reproduce the new study

    python3 director.py init9
    python3 director.py run --steps 8
    python3 director.py lab9

Alternatively, open the dashboard, expand Research director and select Queue probability study and Run ready jobs. Refresh and expand the completed conjecture job. The eight jobs include the original five steps. Completed jobs remain in the database. Other queued projects can take priority. If some jobs remain, run the worker again. Use a new RENAISSANCE_HOME to repeat the full computation from scratch. The original init and report commands still operate the earlier five-step graph atlas study.

### Evidence

The comparison is between distributions over terminal shapes. The sample space consists of labeled sequences of single-edge deletions. Legal deletions keep the graph impossible to color with three colors. Terminal graphs have no such move. Under the first rule each available edge gets equal weight at each step. Under the second every complete sequence gets equal weight at the start. Empty terminal paths count once.

For F all four legal first moves have a single continuation, including the empty continuation. Two lead to A and two to B. For the counterexample, the starting graph is the wheel on six vertices plus one rim chord and a seventh isolated vertex. Deleting chord 23 gives the wheel immediately. Each of five other first moves leaves 24 possible sequences ending in a four-clique. The wheel receives 1/6 versus 1/121. Different path lengths alone do not decide equality.

The Python enumeration groups 640,105 labeled graphs into 377 shapes. The exact rational calculation propagates probabilities and integer counts from smaller graphs to larger ones. It checks every terminal sequence count by enumerating terminal embeddings and factorials. A separate direct search lists both worked examples without quotienting by shape. The optional C++17 cross-check visits labeled masks directly and compares terminal edge counts, which distinguish the four terminal shapes in this seven-vertex family. It uses floating point with a 1e-12 tolerance. The smallest nonzero observed maximum probability difference was above 0.02. Run python3 -m unittest test9 to repeat the checks. The C++ test skips if g++ is unavailable.

outcomes9.csv contains one row per starting shape and reachable terminal type. The starting graph size in labelings repeats across outcomes. Count each shape only once when aggregating. Shape IDs in the CSV, rules9.json sample fields and traces9.json are zero-based. The explorer numbers graphs from one and retains A–G for the seven original shapes. Terminal edge counts are 6 for the clique, 10 for the wheel, 11 for B and 12 for A.

### Limits of rule generation

The engine searches thresholds and equalities on six fixed graph features, retaining implications with at least three qualifying shapes, a consistent outcome, and fewer than all examples in the first group. Of 176 initial shapes with at most 12 edges, the engine uses those matching each condition. It tests each retained implication on the matching subset of 201 shapes with 13–21 edges. Fifteen of 41 rules had counterexamples, four survived additional checks, and 22 had no additional matches. Several rules are equivalent or overlap. These counts are exploratory, not independent statistical trials. No result here solves P versus NP or establishes improvement in the historical simulations. No provider connection or scheduled service is required.

## Earlier graph atlas

Open GraphAtlas.html for the completed study. No server is needed. Choose a shape A–G and click an edge. Each trial deletes only the selected edge from the original shape and checks all 2,187 color assignments. The last column of the table shows where deletions that still need four or more colors lead. The letters are local labels for graph isomorphism classes.

To run the local research director, open a terminal inside the extracted folder.

    python3 dashboard.py

Expand Research director, choose Queue seven-vertex study, then Run ready jobs. Refresh the journal after the batch completes. Expand the director and the completed classification to open the atlas. The study runs locally without an API. Each job writes a checkpoint in director.db under the journal directory. No permanent scheduler is installed.

## Reproduce the research cycle from the command line

    python3 director.py init
    python3 director.py list
    python3 director.py run --steps 2
    python3 director.py run
    python3 director.py report

The first command queues five jobs once. The worker selects the highest priority eligible job and breaks ties in submission order. First it filters all graphs. It can then test deletions or group equivalent graphs. Both must finish before checking representatives and building the final classification. A SQLite write transaction protects each step. If a process stops partway through, the incomplete step rolls back. Invoke run again to resume. A failing job stops that batch. Use a fresh RENAISSANCE_HOME directory for a second clean run. No prior results need to be deleted.

To change the priority and earliest start of an unfinished job and wait for it locally, use the following example before completing the study.

    python3 director.py schedule orbits --priority 95 --delay 30
    python3 director.py run --steps 5 --wait 60

Delay and wait values are in seconds. The command waits only while a future job remains scheduled. The limit covers idle waiting, not the duration of an experiment. Run accepts 1–100 steps and a wait of up to 86,400 seconds. A scheduled job stays queued if no worker is running. The dashboard runs ready steps on demand.

## New research agendas

    python3 director.py add project8.json --priority 75
    python3 director.py run --steps 1
    python3 director.py list

Run result with the printed brief ID, for example python3 director.py result BRIEF_ID, after that job finishes. Higher priority pending work may run first. The dashboard also accepts JSON exported by ResearchLab.html. A brief includes the assigned roles, local reading matches, a next action based on project state and a discussion prompt. Project text is treated as data. The director never runs generated code, sends model requests or attempts to solve arbitrary projects. Use the separate explicit --send workflow below to request a model discussion. Identical projects are deduplicated. Priorities range from 0 to 100.

## Evidence and limits

classification.json records the seven representatives, their numbers of labelings, and the color counts obtained by deleting the corresponding edges in order. The targets map uses zero-based class indices, so 0 is A and 6 is G. Each entry counts deletions on one representative, not a sum across its entire class. The python3 director.py result deletions command prints the complete deletion map after that stage finishes. A graph mask has one bit for each unordered vertex pair in lexicographic order starting with (1,2) at the least significant bit.

Of 9,390 labeled exceptions lacking a four-clique and a five-cycle with a hub, 1,470 are edge-minimal. Shape A has 840 labelings and 12 edges. Shape B has 630 labelings and 11 edges. Deletion cannot introduce either excluded subgraph. The Python test can therefore check a deletion by looking for its mask in the exception set. The C++ program with the details argument instead tests colorability directly after every deletion. To rerun the cross-check use python3 -m unittest test8 with g++ installed. It compares all 9,390 per-graph failure counts. The Python code checks all 5,040 relabelings of each representative and separately counts color assignments for the representative deletions. This is a finite computation. No novelty, formal proof or solution of P versus NP is claimed.

## Research lab

Open ResearchLab.html in a browser. You can use the standalone lab without Python or an account. It starts with a seven-vertex counterexample to a proposed extension of the six-vertex observation. Toggle any edge, check the current graph, test all single-edge deletions and select Start project with these results. This captures a snapshot. Later edits to the graph do not change the recorded evidence.

The Projects tab contains a completed example, an editable claim and a test plan. Save snapshots for later review. Local browser storage for downloaded files varies by browser. Download each important record as JSON before closing. The browser snapshots and the Python journal are separate. The project status is an operator decision. Required fields check completeness only. To avoid overwriting work, save a snapshot before switching projects.

The Researchers tab shows ten modern research protocols with source links, a suggested reviewer and an audit question. These editorial pairings do not imply historical collaboration. Change the reviewer on the project as needed. General seminars still use their existing review rotation.

## Project handoff

Copy the generated brief into a chat or pass one exported project to the Python engine. Put the JSON in the extracted folder or use its actual path. The bundled example is project7.json.

    python3 projects.py project7.json
    python3 projects.py Project.json --send --model MODEL_ID

The first command only prints a brief. The second sends the record to the configured lead, reviewer and chair using five requests under the existing budget controls. The resulting discussion enters the journal. Copy findings back to the standalone project after review. Data may cross model providers. No model or service credentials are included.

## Reproduce the seven-vertex experiment

    python3 seven.py

An optional second implementation uses a C++17 compiler with GCC-compatible population counting.

    g++ -O2 -std=c++17 verify7.cpp -o verify7
    ./verify7

The four columns are graphs admitting three colors (1,457,047), graphs containing a four-clique (610,555), remaining graphs with a wheel (20,160), and remaining graphs without one (9,390). They sum to 2,097,152. The wheel is a five-cycle plus a universal hub, with extra edges allowed. Counts are labeled, not isomorphism classes. The Python implementation uses graph bit sets and the C++ implementation uses per-graph search. The JavaScript lab tests one graph at a time by exhaustive color assignments. The tests in test7.py also check the 12 individual edge deletions. The displayed fixed counts are bundled, not recomputed by the browser. No general complexity separation follows.

To regenerate the standalone pages after changing profiles run python3 build_lab.py and python3 build_desk.py. Keep the profile lines consistent with methods.json for the researcher cards.

## Start without a model server

Open SeminarDesk.html locally. The example below the controls is a single AI simulation. The six-vertex counts are reproducible with python3 six.py. The mathematical argument is presented for human review and has not been formally verified.

Choose two or more members and a question. Copy the prompt into an existing AI chat and paste the JSON answer back into the desk. If the chat cuts off, ask for the entire response again with shorter entries. The desk validates the roster and question and pairs each opening with its incoming review. It cannot judge the truth of responses. No messages are sent automatically. Save JSON to reopen later. Save readable notes for plain text.

To add this conversation to the journal, run python3 dashboard.py, expand Import chat session and paste the transfer JSON. Use the example6.json file for a quick offline test. Reimporting an identical packet opens the existing session. Imports are unverified text. Use them as a parent only if you want the contents shared with configured models. The desk embeds the distribution profiles. After editing profiles, run python3 build_desk.py to regenerate the desk.

## Model routes and diagnostics

The automated mode requires your own compatible model endpoint. Configure the default server and model as described under Live seminar below. To route a specific role such as member 2 to a separate server, set RENAISSANCE_URL_2 to its full chat-completion endpoint, RENAISSANCE_MODEL_2 to its model ID and RENAISSANCE_KEY_2 to its optional dedicated token. A dedicated URL never inherits the default token. The chair and paired comparisons use the default endpoint. Cross-reviews and the chair see material from other providers. Check data sharing permissions and current settings before starting or resuming.

    python3 probe.py --members 0,1,2
    python3 probe.py --members 0,1,2 --send

The first command only checks configuration. Zero selects the chair. The second sends one arithmetic question per selected route, subject to the request cap. Charges may apply. A correct reply confirms that limited probe only.

Expand Research activity and paired scores in the dashboard to see completed and partial sessions by source. The score table recalculates numerical results from saved comparison data. It only counts completed pairs. Imported discussions, demo sessions and ordinary model sessions never count as benchmarks. Provider identity is not tracked in old comparisons. Identical model labels are grouped together. Exercise counts include repeated trials and do not measure historical fidelity.

## Start with the review studio

1. Open ReviewStudio.html in your browser. Select a researcher and try a practice claim. Use Load practice solution to see a proposed correction. This replaces the current fields. The practice cases are invented teaching examples.
2. Queue the proposal. Select and copy the exported JSON or download it and open the file as text. Closing the tab discards unsaved work.
3. Run python3 dashboard.py. Follow Review corrections → Import offline notes. Paste the JSON and click Import as pending. The importer accepts 1–50 records and ignores exact duplicates. Imported status fields have no effect.
4. Expand a pending item, inspect its evidence and record a reason to approve or reject. Retire an outdated approval. Reopening returns an item to pending. For a revised correction, retire the old note and submit a new one. Decisions are local operator actions with no authentication or independent peer review.
5. To start from actual session material, run the demo, refresh, and use Propose a correction below a participant's discussion. Edit the claim excerpt before submitting. The label records the originating session, not an authenticated quotation.

## Applying reviewed corrections

Only a live seminar with the correction checkbox or --lessons flag requests approved notes. The scripted demo, profile comparisons and workbook do not use them.

    python3 institute.py run --model MODEL_ID --members 1,2 --lessons --question "What can a graph coloring certificate establish?"

Each role can receive up to three approved corrections from its own notebook. Matching counts exact case-insensitive topic words of three or more characters after excluding common terms. Ties favor recent approvals. Use topic words likely to appear in later questions. Entries are global to this journal across research branches. The same model may see a note indirectly if another participant repeats it. For isolation start a separate RENAISSANCE_HOME.

The application selects eligible IDs at the start of a session. It checks approval again before sending each opening or review. A later approval requires a new session to enter the selection. Retiring a note cannot recall previous requests, erase transcripts or remove earlier references from parent memory. Disable parent continuation to avoid inheriting earlier discussion. The original disputed claim and the decision reason are excluded from direct correction prompts. Corrections and evidence go to your model provider when enabled. Do not include sensitive details.

The local lessons.db holds proposals and review history. The journal.db records snapshots of notes supplied to successful calls. Markdown session reports list their IDs and review events. Back up both databases together while the application is stopped. These files are unencrypted. This workflow changes model context, not model weights. It does not establish whether a correction is true or whether accuracy improved.

## Calibration and comparison

Run python3 dashboard.py and open the calibration questions. The offline workbook includes 20 modern exercises with expandable solutions. Reference links open external historical works or catalogue records. The archive has paraphrases, not full texts. The generated exercises test mathematical answers, not historical identity.

For a live comparison set RENAISSANCE_MODEL and the endpoint as described below, then restart the dashboard. Under Compare with a baseline enter member IDs, run and refresh. The default first five members cost 20 requests. Use 6,7,8,9,10 for the other half. A comparison uses one model throughout and ignores per-role overrides. The CLI equivalent is

    python3 compare.py workbook
    python3 compare.py run --members 1,2,3,4,5 --model MODEL_ID
    python3 compare.py run --members 6,7,8,9,10 --model MODEL_ID

Each pair presents the same problem to two separate calls. Only one receives the identity profile. No historical notes, session memory or answer keys are sent. The role order is shuffled using --seed (default 42), which only controls order. Model output may vary. The journal folder contains a separate comparison directory with results.json and review.html. Refresh after a run. Completed pairs survive failure, but a new comparison starts over. Treat local reports as private.

Before revealing the labels, check each explanation for a valid argument, stated assumptions and a concrete check. Record a preference or tie. The automatic score only checks the integer and requires a short explanation field. Invalid format is tracked separately. Read the labels after recording your assessment. Two questions per role are too few to infer general benefits. Profiles may reveal their identity through phrasing. Use held-out problems and additional runs for stronger evaluation.

## Request controls

RENAISSANCE_MAX_REQUESTS defaults to 21 per launch, configurable from 0 to 200. Zero blocks live requests. A comparison uses four calls per participant. A live seminar uses (2 × participants + 1) × rounds. Resume counts only missing responses. Oversized jobs are rejected before the first model call. Each new launch receives a fresh allowance. This is neither a token cap nor a cumulative spending limit. Provider billing depends on model and usage.

## Open the local dashboard

    python3 dashboard.py

Your browser opens on a temporary loopback address. If necessary copy the printed address. Choose Run offline demo, then Refresh journal. Open any researcher notebook to see prior contributions. Use Ctrl+C in the terminal after sessions finish to stop the server. Closing the browser alone does not stop a run. Use on a trusted single-user machine.

The new dashboard reads the existing version 2 journal by default. Use a separate RENAISSANCE_HOME folder before starting for a clean database. Keep a backup of earlier work. The offline demo always uses scripted text and recomputes graph counts. Its proof panel runs only the fixed theorem shown on screen using an installed Lean 4 toolchain. It never passes model output to Lean. Without Lean installed the theorem stays unchecked. Run python3 proof.py for the same check in a terminal.

## First run, offline

    python3 institute.py demo
    python3 institute.py list
    python3 institute.py show 1
    python3 lab.py
    python3 -m unittest test test4 test5 test6 test7 test8 test9

The demo combines a scripted seminar with a fresh computation. The test suite uses a temporary loopback HTTP server with synthetic answers and a simulated interruption. The lab handles simple graphs of sizes one to five. It never executes model output.

## Live seminar

Use an existing model server accepting non-streaming chat-completions JSON with system and user roles. The default address is http://127.0.0.1:11434/v1/chat/completions. Replace MODEL_ID below with a model installed on that server. Start with two roles for five calls.

    python3 institute.py members
    python3 institute.py run --model MODEL_ID --members 2,3 --question "Explain why a failed coloring cannot prove a graph impossible."
    python3 institute.py run --model MODEL_ID

The last command runs the full graph seminar. For another question add --question "Your question". Add --lab to include graph counts on custom questions. The full seminar makes 21 sequential requests and may incur provider charges. An interrupted request may be billed again on retry.

For a different server set RENAISSANCE_URL to the complete endpoint, including the chat/completions path. Use HTTPS for remote endpoints. Set RENAISSANCE_KEY in your environment if a bearer token is required. Use a key dedicated to the configured server. Never include secrets in profiles. Set RENAISSANCE_MODEL for the default model and optionally RENAISSANCE_MODEL_2 or another member number to route that role to a different model on the same server. Allow sufficient context for the editor, preferably 32k tokens or more.

## Journal and recovery

    python3 institute.py list
    python3 institute.py resume 2
    python3 institute.py show 2
    python3 institute.py run --model MODEL_ID --parent 2 --question "Which objection remains unresolved?"

Replace 2 with the actual session ID. Resume reuses stored profiles and model IDs with the current endpoint and credentials. Check those settings before resuming. Each completed answer is committed separately. Do not resume the same ID concurrently. Show regenerates the Markdown export. Save personal annotations separately. The unencrypted SQLite journal and reports live in RenaissanceJournal under your home directory. Set RENAISSANCE_HOME to change that location.

Each new round uses the direct parent's question and chair summary plus up to three ancestor sessions of each participant's own opening and outgoing review, clipped to 1,000 and 800 characters per entry. Unrelated branches stay out of prompts. The dashboard displays all local notebooks. These are stored transcripts, not training updates. Provider requests contain the question, relevant profile, optional lab and parent notes. Reviewers see one other opening. The chair sees all openings and reviews. Contributions sent onward are clipped at 5,000 characters each. Full received text is kept locally. Treat generated Markdown as untrusted text.

## Scope

This companion to the original roundtable uses modern perspectives. Edit profiles before a new run, preserving the name on line one and numeric filename prefix. Historical references are reading leads. The assigned methods are interpretive. The program does not train models, reproduce a person's mind, or verify general proofs. Isolated first-round requests prevent early copying, but shared models can still repeat the same error.


## Guided cycles and reading notes

Set RENAISSANCE_MODEL in your environment before launching the dashboard to show live controls. For example, on macOS or Linux use export RENAISSANCE_MODEL="MODEL_ID". In PowerShell use $env:RENAISSANCE_MODEL="MODEL_ID". Replace MODEL_ID with an available model name. The CLI also accepts an explicit model.

    python3 institute.py run --model MODEL_ID --members 2,3 --sources --rounds 2

This example sends ten requests. Set 1 to 5 rounds per launch. Each session becomes the parent of the next with the same question. The chair proposes a next test and participants are prompted to reconsider prior claims. No unattended scheduling. If interrupted, resume the incomplete session and launch any remaining rounds with --parent. Use list to count completed sessions.

Reading notes are opt-in for model sessions. Search ranks passages by shared words with the question and takes up to two per member, using file order for ties including zero matches. Sources enter that member's prompts and the exported Markdown. See archive/README.md for adding material. The supplied reading notes are editorial summaries. They are not a complete corpus of primary documents. Generated text may repeat any supplied material.

## Verification boundaries

The graph experiment checks all labeled simple graphs of orders one to five. It does not validate the generated discussion. Tests cover the dashboard HTTP workflow, interrupted sessions, model routing, notebook separation, reading retrieval and multiple rounds with synthetic HTTP responses. No model server or Lean toolchain is bundled.
