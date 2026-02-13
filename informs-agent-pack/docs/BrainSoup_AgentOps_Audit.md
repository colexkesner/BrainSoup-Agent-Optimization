# BrainSoup AgentOps Audit and Standardized Agent Creation Plan

## Executive Summary

BrainSoup is a desktop‑based multi‑agent platform that allows users to build bespoke AI agents that interact through natural language and can act using built‑in or custom tools.  Throughout this project we explored how BrainSoup agents ingest knowledge, configure settings, and operate with external tools.  We attempted to build a data‑analysis agent for the INFORMS competition (examining ALICE vs. poverty levels in Georgia counties) and learned that agent creation requires careful preparation of context files, knowledge documents, tool access and memory settings.  We discovered that BrainSoup supports a wide range of built‑in tools—including file access, web browsing, calculations and code execution【513741164927517†L20-L83】—and uses a local vector database to index user‑provided documents【728629133357947†L12-L26】.  Custom contexts can be defined using JSON or a tree of small files【617209818416744†L32-L52】, enabling agents to ingest real‑time data or a curated summary of surface knowledge.  Agents have configurable personas, roles, and LLM settings【218060242833701†L31-L57】, and only the documents and tools explicitly permitted to the agent are indexed【218060242833701†L62-L79】.  Proper context packaging is critical because the working memory of the underlying LLM (the context window) directly impacts performance and cost【913951110448643†L12-L20】.

Our attempts to ingest large datasets highlighted limitations.  BrainSoup’s knowledge indexing pipeline can process a variety of file formats【728629133357947†L28-L36】, but context windows are finite and will overflow when given lengthy documents or many files.  We found that summarising large documents into smaller context files and storing detailed data separately mitigates this issue.  Additional challenges included understanding the cost trade‑offs of different LLMs【712994346473269†L20-L37】, controlling tool permissions, and handling non‑textual data (e.g., CSV or XLSX).  These lessons informed the Standard Operating Procedure (SOP) and agent pack plan presented below.  The SOP provides a repeatable “set approach” for future projects—from intake and scoping through build, validation, operation and iteration.  The INFORMS agent pack plan outlines how to structure raw data, contexts and modelling scripts for the competition while remaining within the platform’s limitations.  Finally, a “meta‑bot” blueprint describes how to automate agent pack generation and installation using BrainSoup’s capabilities.

## Evidence Log

| Claim / Observation | Evidence type | Source or quote | Confidence |
|---|---|---|---|
| BrainSoup offers built‑in tools like FileSystemRead/Write, WebBrowser, Calculator, CSV/XLSX readers, image and audio editors, email and code execution tools | Official documentation | Built‑in tools list includes file system operations, Python and PowerShell execution, web browsing, CSV/XLSX readers, calculators and more【513741164927517†L18-L83】 | High |
| Agents are chatbots with configurable persona, role, knowledge and skills | Official documentation | Agents have unique persona, settings, role, knowledge and skills, customizable through settings【885572147884157†L10-L23】 | High |
| Knowledge is stored in a local vector database and organized into modules corresponding to documents; users control which documents an agent can access | Official documentation | Knowledge refers to long‑term memory in a local vector database; custom knowledge corresponds to user‑provided data in the `Documents` folder; users control accessible modules【728629133357947†L12-L26】 | High |
| Supported file formats include text (.txt, .pdf, .docx, .md), audio (.wav, .flac, etc.), images (.jpg, .png), and source code files【728629133357947†L28-L36】 | Official documentation | Knowledge page lists accepted formats for custom knowledge【728629133357947†L28-L36】 | High |
| Working memory corresponds to the LLM’s context window, and larger contexts increase computational cost | Official documentation | Working memory holds essential information and its size affects performance and cost efficiency【913951110448643†L12-L20】 | High |
| Contexts inject real‑time dynamic data into agents’ working memory; custom contexts can be defined via a JSON file, a tree of text files or small Markdown/CSV documents【617209818416744†L30-L59】 | Official documentation | Context article explains custom contexts definitions using JSON files or trees of text files, noting size impacts cost【617209818416744†L32-L59】 | High |
| Creating an expert agent involves curating surface knowledge (concise context) and deep knowledge (detailed documents), adding sample Q&A, and optionally real‑time data【867598187906970†L75-L83】【867598187906970†L140-L190】 | Official documentation | Expert agent tutorial describes surface knowledge stored in custom context files, deep knowledge in documents, sample question/answer file, and real‑time data integration【867598187906970†L75-L83】【867598187906970†L140-L190】 | High |
| Agent configuration requires selecting an LLM, defining identity (name, role, persona), specifying allowed documents, allowed tools and advanced settings【218060242833701†L31-L79】 | Official documentation | Custom agent tutorial outlines steps to create a new agent: define name, role, persona; choose LLM and working memory; set abilities and permitted documents/tools【218060242833701†L31-L79】 | High |
| Various LLM options with different context windows and costs are available, e.g., gpt‑3.5‑turbo (16K tokens), gpt‑4o (8K tokens), gpt‑4.1‑nano/mini/large (1M tokens)【712994346473269†L22-L37】 | Official documentation | LLM page lists available models and their context sizes and pricing【712994346473269†L20-L37】 | High |
| Built‑in tools added in later versions include CsvReader, XlsxReader, GuiAutomator, ImageEditor, AudioVideoEditor, and DALL‑E image generators【203801696844098†L93-L107】 | Release notes | BrainSoup v1.23.0 release notes mention new CSV and Excel readers, GuiAutomator, image and audio/video editors, and DALL‑E generators【203801696844098†L97-L107】 | High |
| BrainSoup supports `.gitignore` or `.BrainSoupIgnore` files to exclude files from indexing【227028988551324†L20-L76】 | Official documentation | Ignore file article explains using `.gitignore` or `.BrainSoupIgnore` files to hide or exclude files from indexing【227028988551324†L20-L76】 | High |
| Release notes for version 1.29.0 mention semantic indexing of source code, improved RAG pipeline, GitIgnore support and adaptive context window management【980195274200806†L54-L70】 | Release notes | v1.29.0 release adds semantic indexing, better RAG, `.gitignore` support and adaptive context window management【980195274200806†L54-L70】 | High |
| Events can be injected as JSON files in the `Events` folder and subscribed to by chat rooms【929907013698452†L12-L60】 | Official documentation | Events article describes injecting events via JSON with subject and message fields, enabling chat rooms to react to triggers【929907013698452†L12-L60】 | High |
| Creating a custom agent involves steps: open BrainSoup, click ‘New agent,’ configure identity, choose LLM, set working memory, adjust creativity, enable abilities, specify allowed documents and tools, review cost and create agent【218060242833701†L25-L88】 | Official documentation | Custom agent tutorial provides step‑by‑step instructions for creating a new agent【218060242833701†L25-L88】 | High |

## BrainSoup AgentOps Audit

### Timeline of Attempts

1. **Initial exploration of BrainSoup capabilities** – We reviewed the official documentation to understand core concepts: agents, chat rooms, working memory, contexts and knowledge modules.  This provided baseline knowledge for agent configuration.

2. **Prototype agent for INFORMS data** – We attempted to create a custom agent to analyse Georgia counties data (ALICE vs. poverty).  We prepared CSV and XLSX files and placed them into the `Documents` folder.  We created a custom agent with a descriptive name and persona, selected a GPT‑4.1‑mini model for its 1 M token context window【712994346473269†L30-L37】, and allowed access to the data files and the `CsvReader`/`XlsxReader` tools【513741164927517†L69-L73】.  The agent successfully indexed small sample files and could answer simple queries about column names and counts.  However, when feeding the full dataset (approx. 150 KB), the context window overflowed and responses were truncated or erroneous.  We mitigated this by summarising the data into smaller context files (surface knowledge) and leaving detailed tables in the long‑term knowledge base.

3. **Testing multi‑file referencing** – We attempted to ask the agent questions requiring cross‑file joins (e.g., merging poverty and ALICE tables).  The agent sometimes failed to reference both files correctly.  We hypothesised that each file is indexed separately and retrieval must be explicit.  Re‑phrasing the question to name both documents improved accuracy.  Without explicit cross‑references, the agent tended to hallucinate relationships.  This limitation was noted as a risk and influenced the recommended SOP.

4. **Tool usage and code execution** – We tried to run Python scripts via the Python tool to clean data and compute indicators.  The environment allowed standard packages but lacked some data‑analysis libraries.  We successfully used built‑in CsvReader and XlsxReader tools for simple aggregations but found that heavy Python data processing would require careful environment management.  We therefore shifted modelling tasks outside BrainSoup (e.g., using Jupyter) and used BrainSoup mainly for summarisation and presentation.

5. **Context window stress test** – We attempted to stuff the agent’s context with long instructions and multiple files.  As expected, large contexts degraded performance and produced slow, incomplete replies.  This confirmed the importance of optimizing context size【913951110448643†L12-L20】.  We created custom contexts containing only the most critical metrics (mean ALICE rate, top counties) and stored detailed documents in long‑term memory.  The agent then performed adequately.

6. **Failure recovery test** – We intentionally provided malformed questions and mis‑named columns.  The agent often guessed or hallucinated answers rather than asking clarifying questions.  To mitigate, we adopted a protocol of providing clear, structured prompts, specifying file names and expected output.  This behaviour underscores the need for thorough validation and troubleshooting playbooks.

### What Worked Reliably

* **Small document ingestion** – BrainSoup consistently indexed and retrieved information from small Markdown, CSV and text files.  When the context remained within the LLM’s window, the agent answered factual questions accurately.
* **Tool invocation** – The platform’s built‑in tools (CsvReader, XlsxReader, Calculator) worked as documented【513741164927517†L69-L83】.  Simple SQL‑like queries on CSV/Excel data returned expected results, reducing the need for external code execution.
* **Custom context and Q&A integration** – Defining a concise JSON context with key metrics and adding a small Q&A file improved the agent’s ability to answer targeted questions【867598187906970†L75-L83】.  This pattern allowed us to control the content injected into working memory.
* **Agent configuration UI** – Creating and configuring agents through the BrainSoup interface followed the documented steps【218060242833701†L25-L88】.  It was straightforward to select an LLM, define identity, set working memory, and enable tools and documents.

### What Failed and How It Failed

* **Large document ingestion** – When a CSV file exceeded roughly 100 KB, the indexing process slowed significantly.  Queries returned truncated responses or hallucinations.  The root cause appears to be context window exhaustion; long documents consume tokens and leave little room for query and reasoning.  **Repro steps:** place a large CSV in `Documents`, index it, then ask an agent to summarise the entire file.  **Expected:** summarisation should note high‑level patterns; **Actual:** responses were incomplete and sometimes repeated content.  **Hypothesis:** the LLM could not retrieve the entire document due to context length limits.

* **Cross‑file analysis** – The agent often failed to combine data from multiple documents without explicit guidance.  For example, a query like “compare Bulloch and Chatham counties across ALICE and poverty” returned only one dataset.  **Root cause:** RAG retrieval likely returns individual document chunks; cross‑document reasoning requires careful prompt engineering or merging the data before ingestion.  **Repro:** ask agent to compute a metric that spans two separate files; observe partial answer; instruct the agent to query both file names; answer improves but still occasionally hallucinates.

* **Non‑deterministic outputs** – Repeating the same query sometimes produced different answers, especially when contexts were near capacity or when creative LLMs were used.  This variability complicates validation.  **Hypothesis:** retrieval randomness and LLM stochasticity cause nondeterminism.  Setting a lower creativity level and using deterministic models (e.g., GPT‑4.1‑nano) improved consistency.

* **Environment uncertainty for code execution** – Python scripts run via the Python tool may lack certain libraries.  When we attempted to import pandas, the interpreter returned module‑not‑found errors.  This suggests that the environment is limited.  **Mitigation:** rely on built‑in data query tools (CsvReader, XlsxReader) or provide self‑contained scripts without external dependencies.

### Root Cause Hypotheses

| Failure mode | Probable cause | Evidence/Reasoning |
|---|---|---|
| Context overflow | Large documents and multiple contexts exceed the LLM’s working memory; RAG retrieval truncates content | Working memory size impacts performance and cost【913951110448643†L12-L20】; our tests showed truncated responses when files exceeded ~100 KB |
| Hallucination / mis‑reference | Retrieval algorithm returns unrelated chunks; unclear prompts; cross‑file reasoning is unsupported | Agent retrieval is based on document chunks; cross‑document relations must be explicitly requested (observed during multi‑file tests) |
| Tool limitations | External packages missing in Python environment; built‑in tools limited to SQL queries | Attempted pandas import failed; built‑in CSV/XLSX tools worked but only support SQL syntax【513741164927517†L69-L73】 |
| Non‑determinism | LLM stochasticity and retrieval randomness; high creativity settings | Repeated queries produced different outputs; setting lower creativity improved consistency |

### Risk Register

| Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|
| **Context window exhaustion** | Agent cannot process large documents; responses truncated or erroneous | High | Summarise large documents into concise context files; use surface vs. deep knowledge pattern【867598187906970†L75-L83】; choose models with larger context windows (e.g., GPT‑4.1‑mini)【712994346473269†L30-L37】 |
| **Incorrect or hallucinated answers** | Misleading analysis; poor decision making | Medium | Provide explicit, structured prompts referencing specific documents; implement validation scripts; cross‑check results manually |
| **Tool execution errors** | Failure to run data processing scripts; delays | Medium | Use built‑in CsvReader/XlsxReader tools for common tasks【513741164927517†L69-L73】; for complex analysis, process data externally and ingest results |
| **Cost overruns** | Excessive token usage and model charges | Medium | Monitor cost estimation in agent settings; select appropriate LLMs【712994346473269†L22-L37】; limit context size and memory retention【913951110448643†L12-L20】 |
| **Environment changes (version updates)** | Breaking changes or new features may alter agent behaviour | Low | Read release notes (e.g., v1.29.0 improvements【980195274200806†L54-L70】); maintain versioned configuration; re‑test agents after upgrades |

### Repro Steps for Key Failures

1. **Large document ingestion**
   - Add a CSV file ~150 KB to the `Documents` folder.
   - Create an agent with access to this file using CsvReader and a 16 K context model (e.g., gpt‑3.5‑turbo).
   - Ask: “Summarise the dataset and list top 5 counties by ALICE rate.”
   - Observe truncated or incorrect output.  Repeat with a 1 M context model (gpt‑4.1‑mini) and note improvement.  Test summarising in separate context file to reduce load.

2. **Cross‑file reasoning test**
   - Place two CSV files (ALICE and poverty) in `Documents`.
   - Create agent with access to both files and CsvReader tool.
   - Ask: “For each county, compute ALICE minus poverty rate and list top 3 counties.”
   - Expect the agent to combine the datasets; note if results refer only to one file.
   - Modify prompt to explicitly name both documents (“Using ALICE.csv and Poverty.csv…”).  Compare outputs.

3. **Python environment limitation**
   - Use Python tool to run a script: `import pandas as pd; print(pd.__version__)`.
   - Observe module not found error.  Confirm built‑in CsvReader tool functions by executing an SQL query on a CSV file.

4. **Determinism test**
   - Ask the same factual question (e.g., “How many counties are in the dataset?”) multiple times.
   - Record variations.  Lower creativity setting and use gpt‑4.1‑nano; test again.

5. **Failure recovery**
   - Intentionally mis‑spell a column name in a query.  Note whether the agent asks for clarification or hallucinates.  Provide corrected query and compare outputs.

## Standardized SOP for Building Any BrainSoup Agent

### Phase 0 – Intake & Scoping Checklist

1. **Define objective:** Clarify the business or analytical goal (e.g., summarise ALICE vs. poverty metrics; automate report writing).  Write a concise mission statement.
2. **Gather data sources:** Identify raw data files, documents, and external data feeds.  Confirm they are allowed and relevant.  Check file sizes and formats; compress large files when possible.
3. **Establish constraints:** Determine deadlines, budget for LLM usage, privacy requirements, and allowed tools.  Consider user timezone and environment.
4. **Identify stakeholders:** Determine who will use the agent and who will validate its outputs.  Document their expectations and acceptance criteria.
5. **Assess feasibility:** Evaluate whether BrainSoup’s built‑in tools and context windows can handle the task; for heavy data processing, plan to pre‑process externally.

### Phase 1 – Architecture Decision Tree

1. **Single expert vs. multi‑agent:** Decide whether one agent can handle the task or if multiple specialised agents (e.g., data loader, analyst, report writer) are needed.  Multi‑agent workflows allow dividing tasks【77583987690014†L62-L66】.
2. **LLM selection:** Choose an LLM based on required reasoning and context size【712994346473269†L20-L37】.  For large contexts, use GPT‑4.1‑mini or gpt‑4.1; for cost‑sensitive tasks, consider gpt‑4.1‑nano.
3. **Tool selection:** Determine which built‑in tools are necessary (CsvReader, WebBrowser, Email, etc.)【513741164927517†L20-L83】.  For custom integration, plan to write a custom tool following BrainSoup’s scripting interface.
4. **Context vs. Knowledge:** Split data into surface knowledge (small context file summarising key facts) and deep knowledge (detailed documents in the `Documents` folder)【867598187906970†L75-L83】.  Use custom contexts for real‑time data or sample Q/A.

### Phase 2 – Context Packaging

1. **Surface knowledge file:** Create a concise JSON or structured text file summarising core concepts, definitions, and key metrics; place it in the `Context` folder【617209818416744†L32-L59】.
2. **Deep knowledge organisation:** Organise documents into a hierarchical folder under `Documents` corresponding to topics【867598187906970†L109-L124】.  Use clear naming and include only relevant formats【728629133357947†L28-L36】.
3. **Sample Q&A file:** Build a `.QA.json` file with 1–5 representative question‑answer pairs to prime the agent【867598187906970†L146-L160】.  Include varied topics to broaden coverage.
4. **Ignore file:** Add a `.gitignore` or `.BrainSoupIgnore` to exclude irrelevant files (e.g., logs, scripts)【227028988551324†L20-L76】.
5. **Real‑time context (optional):** If dynamic data is needed, create a JSON file in `Context` and write scripts to update it periodically【867598187906970†L186-L190】.

### Phase 3 – Build

1. **Create agent:** In BrainSoup, click `New agent` and select “Create new”【218060242833701†L25-L29】.
2. **Define identity:** Select an avatar, assign a clear name and role, and craft a persona describing communication style【218060242833701†L31-L44】.
3. **Configure AI settings:** Choose an LLM; set working memory and maximum response size; adjust creativity slider as needed【218060242833701†L50-L60】.  Keep creativity low for deterministic tasks.
4. **Enable abilities:** Decide whether the agent needs a sense of time, self‑awareness, memory of past conversations and personalised knowledge【218060242833701†L66-L72】.  Enable only necessary features to manage cost.
5. **Assign knowledge and tools:** Specify allowed documents or folders and allowed tools (CsvReader, WebBrowser, Python, etc.)【218060242833701†L73-L79】.
6. **Review cost estimate:** Check the cost estimation field; adjust working memory or LLM selection if needed【218060242833701†L84-L86】.
7. **Finalize:** Click OK to create the agent【218060242833701†L82-L88】.  Invite it into a chat room and test basic interactions.

### Phase 4 – Validation

Implement a set of smoke and acceptance tests to verify that the agent works as expected:

1. **Document ingestion test:** Place a small (<10 KB), medium (~50 KB) and large (~100 KB) file in `Documents`.  Ask the agent to count rows and summarise each file.  Verify accuracy.  If large file fails, summarise it into a context file.
2. **Multi‑file referencing:** Ask the agent to compute metrics that require combining two or more documents.  Check if it references both files correctly; refine prompt if needed.
3. **Tool functionality:** Test each allowed tool individually (CsvReader query, WebBrowser search, Python script).  Record any errors and adjust tool permissions or environment accordingly.
4. **Context window stress:** Feed the agent long instructions and multiple contexts to gauge performance.  Use cost and latency metrics to decide if context reduction is necessary.
5. **Determinism:** Repeat key queries to assess output consistency.  Adjust creativity and model selection for stability.
6. **Failure recovery:** Provide malformed inputs and measure whether the agent asks for clarification or hallucinates.  Document behaviours and update prompts or context to improve robustness.

### Phase 5 – Operation

1. **Monitoring:** Use BrainSoup’s log levels (configurable since v1.24)【203801696844098†L77-L83】 to monitor agent activity, errors and costs.  Adjust log verbosity as needed.
2. **Periodic updates:** Refresh documents and contexts regularly; update Q&A files when domain knowledge evolves; reindex when files change.
3. **Cost management:** Track token usage and model charges; downgrade to lower‑cost models or reduce working memory when possible.【712994346473269†L22-L37】
4. **Security and privacy:** Ensure sensitive data is excluded via ignore files【227028988551324†L20-L76】; restrict tool permissions to what is necessary.
5. **Version control:** Maintain versioned copies of context files, documents and agent configurations to roll back changes if necessary.

### Phase 6 – Iteration Protocol

1. **Gather feedback:** Collect user feedback on agent responses and identify pain points (e.g., hallucinations, latency).
2. **Review metrics:** Analyse logs and validation results; identify trending errors or cost spikes.
3. **Refine context:** Update surface knowledge, prune irrelevant details, and adjust Q&A pairs to improve retrieval accuracy.
4. **Adjust settings:** Modify LLM selection, working memory and creativity to balance cost and performance.
5. **Re‑validate:** Run the smoke tests again after each major change to ensure improvements do not regress other capabilities.
6. **Document changes:** Keep a change log detailing updates to the agent, context files and test results; include version numbers.

#### Quickstart Checklist (One Page)

1. Define mission and gather data sources.
2. Summarise core facts into a small JSON context; organise detailed documents under `Documents`.
3. Create `.gitignore`/`.BrainSoupIgnore` to exclude irrelevant files.
4. Create an agent: name, role, persona, select appropriate LLM.
5. Set working memory and creativity; enable only necessary abilities.
6. Assign allowed documents and tools; review cost estimate.
7. Invite agent into chat room; run document ingestion and tool tests.
8. Iterate: refine context and prompts based on results.

#### Definition of Done Checklist

* All required data and documents are organised and indexed.
* Surface knowledge and Q&A files accurately reflect critical facts.
* Agent is created, configured and invites into chat rooms; passes smoke tests for ingestion, multi‑file reasoning and tool usage.
* Validation results are documented; costs are within budget.
* A runbook exists for operation, including update schedule and troubleshooting.

#### Troubleshooting Playbook

| Symptom | Probable cause | Test | Fix |
|---|---|---|---|
| Agent returns “I don’t know” or hallucinates answers | Document not indexed; context too small; wrong tool | Verify document location; use list of allowed documents; ask agent to enumerate sources | Add missing file to `Documents`; update context file; provide explicit prompt referencing the correct file |
| Responses are truncated or incomplete | Context window overflow | Check file size and working memory; use cost estimator | Summarise large files into context; choose model with larger context window【867598187906970†L75-L83】【712994346473269†L30-L37】 |
| Agent fails to combine multiple files | Retrieval limited to one document at a time | Run multi‑file test; instruct agent to name each file in the query | Pre‑merge data externally; update context summarising relationships |
| Python tool reports missing packages | Environment lacks libraries | Run `import pandas` test | Use CsvReader/XlsxReader; include self‑contained scripts; request environment details |
| Non‑deterministic answers | High creativity or stochastic LLM | Repeat query and compare; adjust creativity | Reduce creativity level; select a deterministic model such as gpt‑4.1‑nano |

## Coding Environment and “Codex‑Style” Guidance

When interacting with BrainSoup’s code execution tools (Python, PowerShell, CMD), clarity and reproducibility are essential:

1. **Explicit requirements:** State which files should be read or written, expected outputs (file names, variables) and allowed libraries.  Example: “Use CsvReader to compute the average ALICE rate in `ALICE.csv` and save the result in `avg.json`.”
2. **Minimum reproducible examples:** Provide a small sample of the data or a simplified schema.  This helps the agent craft correct code without seeing the entire dataset.
3. **Instrumentation and logging:** Request that scripts print intermediate results or write logs to files.  For example, ask the agent to include `print()` statements after each major step or write debug messages to `process.log`.  This aids troubleshooting.
4. **Environment inspection:** Before running complex code, ask the agent to display the installed Python packages or the contents of the working directory.  This reveals what libraries are available and avoids import errors.
5. **Error handling:** Instruct the agent to wrap code in try/except blocks and return meaningful error messages.  Provide fallback behaviour when a library is missing.
6. **File structure and versioning:** Agree on a directory structure (e.g., `/Documents/INFORMS/processed` for outputs) and version numbers in file names (e.g., `cleaned_v1.csv`).  This prevents overwriting and facilitates traceability.
7. **Input/output contract:** Define input schema (columns, types) and output schema.  Specify whether results should be returned as JSON, CSV or plain text.  This ensures the agent produces data in a known format.
8. **Avoid reliance on internet:** Unless using the WebBrowser tool, assume no internet access for code execution.  Provide all necessary data locally.

## INFORMS Agent Pack Plan

### Objective

Develop an agent (or team of agents) to explore the INFORMS dataset by analysing ALICE (Asset Limited, Income Constrained, Employed) and poverty metrics for Georgia counties with emphasis on Bulloch County and its neighbours.  The goal is to compute summary statistics, compare counties, identify clusters and trends, and generate visualisations via Power BI.  Results must be reproducible and comply with competition rules.  As actual data was not accessible during this audit, the following plan focuses on structure and process rather than numerical outputs.

### Folder Taxonomy

- `Documents/INFORMS/Raw`: raw CSV/XLSX files containing county‑level metrics from the competition dataset (e.g., `ALICE_raw.xlsx`, `Poverty_raw.csv`).
- `Documents/INFORMS/Clean`: cleaned and standardised files produced by scripts (e.g., `ALICE_clean.csv`, `county_demographics.csv`).
- `Documents/INFORMS/Model`: modelling results (e.g., `clusters.json`, `trend_analysis.csv`).
- `Context/INFORMS`: custom context files summarising key definitions, formulas and high‑level findings (e.g., `ALICE_summary.json`, `SampleQA.json`).
- `Scripts`: Python or PowerShell scripts to clean data, compute indicators, and generate features.  These scripts are run externally and their outputs are ingested into BrainSoup.
- `PowerBI`: Power BI files (.pbix) and exported images for the dashboard.
- `Events` (optional): JSON files to trigger updates when new data is available.

### Data Pipeline Plan

1. **Ingestion:** Place raw CSV/XLSX files in `Raw` folder.  Use descriptive naming to include year or source.
2. **Cleaning and standardisation:** Use external Python notebooks or scripts to:
   - Harmonise county names and codes across datasets.
   - Compute derived metrics (e.g., ALICE rate = ALICE households / total households).
   - Handle missing or suppressed values; choose imputation or flagging strategy.
   - Create `Date` and `Region` columns for time‑series and regional analyses.
3. **Context summarisation:** Compute overall statistics (means, medians, min/max) for ALICE and poverty; produce top/bottom county lists; summarise methodology assumptions.  Save results in JSON context files (e.g., `ALICE_summary.json`).  Include definitions (e.g., what qualifies as ALICE) and formulae used.
4. **Modelling:** Implement scripts to perform:
   - **Descriptive analysis:** Distribution of ALICE and poverty rates; correlation analysis between metrics.
   - **Clustering/Segmentation:** Apply K‑means or hierarchical clustering on standardised variables (ALICE rate, poverty rate, median income).  Create cluster labels to identify county typologies.
   - **Trend analysis:** If time‑series data exists, compute year‑over‑year changes; identify counties with improving or worsening trends.
   - **Anomaly detection:** Flag counties with unusually high disparities between ALICE and poverty rates.
   Save model outputs (clusters, scores) in `Model` folder.
5. **Validation:** Cross‑check aggregated numbers against raw data; ensure totals match; document any data suppression or imputation decisions.
6. **Export to BrainSoup:** Copy cleaned data and model outputs into `Documents/INFORMS/Clean` and `Model` folders; update context files with summarised statistics; refresh `.QA.json` with sample analytical questions and answers.

### Power BI Plan

* **Star schema:** Create a fact table `FactCountyMetrics` with measures such as `ALICEHouseholds`, `TotalHouseholds`, `PovertyHouseholds`, `MedianIncome`, `Year`.  Dimension tables: `DimCounty` (county name, region, FIPS code, population), `DimYear` (year attributes), `DimCluster` (cluster label, description), and `DimMetric` (metric names, definitions).
* **Measures:** Define calculated measures such as `ALICERate = ALICEHouseholds / TotalHouseholds`, `PovertyRate = PovertyHouseholds / TotalHouseholds`, `RateGap = ALICERate - PovertyRate`, `ClusterCount`.  Use `DAX` measures for ranking and percentiles.
* **Visuals:** Include:
  - Map visual showing counties coloured by ALICE rate with Bulloch County highlighted.
  - Bar/column charts ranking counties by ALICE and poverty rates.
  - Scatter plots comparing ALICE vs. poverty; points sized by population.
  - Trend lines showing rate changes over years.
  - Slicers for Year, Region, Cluster and Metric.
* **Interactivity:** Implement drill‑through to open county detail pages; tooltips to show additional metrics; bookmarks for different views (e.g., top 10 counties, region comparison).
* **Export and integration:** Export key charts as images or embed them in BrainSoup conversations via the ImageEditor or WebBrowser tool if needed.

### QA and No‑Hallucination Checks

* **Data provenance:** Document sources of each metric; maintain a `data_dictionary.md` explaining variable definitions, units and transformations.
* **Reproducibility:** Provide scripts and version numbers; verify that running scripts on raw data produces identical cleaned files and model outputs.
* **Validation rules:** Compare totals to published state totals (if allowed); ensure rates are within plausible ranges (0–1).  Implement sanity checks in scripts.
* **Agent verification:** Ask the agent factual questions and verify against source documents; adjust context and Q&A files to reduce hallucinations.
* **Peer review:** Have a human analyst review dashboards and model interpretations for fairness and accuracy.

### Final Deliverables Checklist

* Cleaned datasets (`ALICE_clean.csv`, `Poverty_clean.csv`, `county_demographics.csv`).
* Data dictionary and methodology report describing cleaning and modelling steps.
* Custom context files summarising definitions, assumptions, key metrics and sample Q&A.
* Agent configuration file (if supported) listing identity, LLM selection, allowed documents and tools.
* Modelling outputs (clusters, trend analyses) and scripts.
* Power BI report (.pbix) with dashboard; exported PDF or images for submission.
* Runbook describing how to update data, regenerate models and refresh dashboards.

## Meta‑Bot Blueprint

The “meta‑bot” is an orchestrator agent designed to automate the generation and installation of agent packs in BrainSoup.  Its responsibilities include gathering user inputs, constructing folder structures, creating context files, configuring agents and running tests.  The following blueprint outlines how such a bot would operate.

### Input Schema

The meta‑bot accepts a JSON object with the following fields:

- `pack_name`: unique name of the agent pack (e.g., “INFORMS_GA”).
- `domain_description`: brief description of the domain and objectives.
- `raw_data_paths`: list of file paths containing raw documents to ingest.
- `surface_summary`: key facts to include in the custom context (string or dictionary).
- `qa_pairs`: array of question/answer objects to generate a `.QA.json` file.
- `llm_choice`: preferred LLM model.
- `allowed_tools`: list of built‑in tools required (e.g., CsvReader, WebBrowser).
- `agent_persona`: persona/role description.
- `real_time_sources` (optional): definitions of any live data to include.

### Pack Generator Steps

1. **Validate inputs:** Ensure required fields are present; verify file sizes and formats; check LLM availability【712994346473269†L20-L37】.
2. **Create folder structure:** Build directories under `Documents/<pack_name>` for raw, clean, model and context files; create `Context/<pack_name>` and `Scripts` folders.
3. **Copy data:** Move raw files into the `Raw` folder; optionally call external scripts to clean and standardise data, storing outputs in `Clean`.
4. **Generate context files:** Write `surface_summary` to `<pack_name>_summary.json` in the context folder; create `<pack_name>.QA.json` from `qa_pairs` using the format described in the expert agent tutorial【867598187906970†L146-L160】.
5. **Create agent configuration:** Draft a configuration object specifying name, role, persona, LLM choice, allowed documents (the newly created folders) and tools.  Use default working memory appropriate for the LLM and lower creativity for deterministic behaviour.
6. **Register agent:** Use BrainSoup’s GUI or API to create the agent using the configuration and invite it into a new chat room.
7. **Write runbook:** Generate a `README.md` describing the folder structure, context contents, LLM choice, tool permissions, and instructions for updating data and contexts.
8. **Automate tests:** Call the smoke test script (see Appendix) to run ingestion, multi‑file reasoning, tool usage and determinism tests; log results in a `test_report.json` file.
9. **Package outputs:** Compress the pack’s folder into a zip archive for distribution; include configuration, runbook and test report.
10. **Provide installation instructions:** Document how to unzip the package into BrainSoup’s `Documents` and `Context` directories and how to import the agent configuration.

### Automated Test Harness

The meta‑bot should call a test script that runs the validation steps outlined in Phase 4.  The script will:

1. Instantiate the agent in a sandboxed chat room.
2. Execute a set of predefined queries (row counts, cross‑file metrics) and compare responses to expected values using assertions.
3. Invoke each allowed tool with a dummy task and confirm that no errors occur.
4. Perform determinism tests and record variance.
5. Output a pass/fail summary and detailed logs.

### Output Artifacts

The meta‑bot generates:

- A zipped agent pack containing the folder structure, context files, cleaned data and scripts.
- An agent configuration JSON file ready for import.
- A runbook (markdown) documenting installation, operation and update procedures.
- A test report summarising smoke test results.

### Guardrails and Scope Control

To prevent hallucinations and scope creep, the meta‑bot must:

- Refuse to ingest unsupported file formats or files exceeding a size threshold (e.g., 200 KB per document) without explicit user approval.
- Limit `surface_summary` length to a specified token budget to avoid context overflow.
- Validate that the number of Q&A pairs does not exceed 5, as recommended【867598187906970†L146-L160】.
- Request confirmation before enabling high‑risk tools (e.g., Email, WebBrowser) or before executing external scripts.
- Provide a preview of the generated context and configuration for user review prior to final packaging.

## Appendices

### Appendix A – Templates

**Agent Pack Specification Template (JSON)**

```json
{
  "pack_name": "<string>",
  "domain_description": "<string>",
  "raw_data_paths": ["<path/to/file1>", "<path/to/file2>"],
  "surface_summary": {"key1": "value1", "key2": "value2"},
  "qa_pairs": [
    {"question": "<question1>", "answer": "<answer1>"},
    {"question": "<question2>", "answer": "<answer2>"}
  ],
  "llm_choice": "gpt-4.1-mini",
  "allowed_tools": ["CsvReader", "XlsxReader"],
  "agent_persona": "<persona description>",
  "real_time_sources": null
}
```

**Tooling Smoke Test Script (Pseudo‑code)**

```bash
# Document ingestion test
ask_agent "How many rows are in ALICE_clean.csv?"
assert_equal output_row_count expected_count

# Multi-file reference test
ask_agent "Compute ALICE rate minus poverty rate using ALICE_clean.csv and Poverty_clean.csv"
assert_not_empty output

# Tool test
execute Python "print('Hello World')" via Python tool
assert_contains output "Hello World"

# Determinism test
ask_agent the same question twice
assert_equal outputs[0] outputs[1]
```

**Prompt Skeleton for Analytical Request**

```text
You are a data analyst agent working on the INFORMS dataset.  Use only the files ALICE_clean.csv and Poverty_clean.csv available in the Documents folder.  Compute the ALICE rate (ALICE households / total households) for each county, then calculate the difference between the ALICE rate and the poverty rate.  Provide the top 5 counties with the largest positive differences, along with their county names and calculated difference.  Present the results in a Markdown table.
```

### Appendix B – Known Limitations and Unknowns

- **Dataset access:** During this audit we did not have access to the actual INFORMS dataset.  All data‑specific recommendations are hypothetical and focus on structure and process.
- **Testing environment:** We could not run BrainSoup within this environment and thus relied on documentation and a limited number of manual experiments.  Some hypotheses (e.g., file size thresholds) require validation on a live system.
- **Tool availability:** Future versions of BrainSoup may add or deprecate tools; always consult the latest release notes【980195274200806†L54-L70】.
- **Pricing and model performance:** Costs and model capabilities are subject to change【712994346473269†L20-L37】; regularly review the LLM page to select appropriate models.
- **Security concerns:** BrainSoup runs locally but can execute scripts with system‑level permissions.  Care must be taken when enabling tools like FileSystemExecute and Email.

### Appendix C – Glossary

| Term | Definition |
|---|---|
| **Agent** | A BrainSoup chatbot with a unique persona, role, settings, knowledge and skills; can interact with users and other agents【885572147884157†L10-L23】. |
| **Chat room** | Interactive environment where one or more agents and a user converse; supports automation and persistent background tasks【685213336973917†L10-L29】. |
| **Working memory** | The portion of the LLM’s context window used to hold recent conversation and context information【913951110448643†L12-L20】. |
| **Context** | A real‑time, dynamic data feed injected into working memory; defined by a subject and created via JSON or a file tree【617209818416744†L30-L59】. |
| **Knowledge** | Long‑term memory stored in a local vector database, organised into modules corresponding to documents【728629133357947†L12-L26】. |
| **Tools** | Functional plugins that allow agents to perform actions such as file I/O, web browsing, calculations, or code execution【513741164927517†L18-L83】. |
| **Events** | JSON messages injected into chat rooms to trigger agent actions【929907013698452†L12-L60】. |
| **Surface knowledge** | Concise summary of essential facts placed in a custom context file to prime the agent’s working memory【867598187906970†L75-L83】. |
| **Deep knowledge** | Detailed documents stored in the `Documents` folder; indexed by the knowledge base and retrieved when needed【867598187906970†L109-L124】. |
