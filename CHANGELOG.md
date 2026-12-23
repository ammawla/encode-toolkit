# Changelog

All notable changes to the ENCODE Toolkit will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Removed

- `CLONE.md`, and the steps in the clone-count workflow that committed it and pushed to `main`.
  The workflow still updates the gist behind the README badge.

## [0.4.0] - 2026-12-22

### Added

- **`encode_get_facets` takes `search_type="FunctionalCharacterizationExperiment"`** and reports
  in `truncated_facets` which facets have more than the 50 terms shown, with their total.
- **CUT&RUN takes `--adapter`** (`auto`, the default, `illumina` or `nextera`). **WGBS takes
  `--genome_fasta`** to name the genome FASTA when the genome folder holds more than one.
- The plugin manifest in `plugin/` has a display name, an icon, documentation, support and
  privacy links, and the list of hosts the plugin reaches. `plugin/README.md` and
  `plugin/LICENSE` ship with the plugin.
- **An eval suite for `claude plugin eval`** under `plugin/evals`: ten cases with graders. The
  MCP mocks are real tool replies recorded from the public ENCODE API by
  `.github/scripts/gen-eval-mocks.py`, which never reads stored credentials.
- `.github/scripts/mcp-handshake.py` starts a server command and checks its name, its tool count
  and the tool annotations.
- `.github/scripts/make-synthetic-data.py` and `.github/scripts/e2e-pipelines.sh` run each of
  the seven pipelines end to end on a small synthetic genome inside its image.
- New tests: `tests/test_plugin_packaging.py` keeps the bundled server and skills identical to
  their originals, the launch command exact, the lockfile complete, the versions in agreement and
  every file within the directory's size and type limits. `tests/test_checkers.py` covers the two
  doc and version checkers, `tests/test_eval_suite.py` the eval cases,
  `tests/test_functional_characterization.py` the functional characterization searches and
  `tests/test_pipeline_naming.py` the names of the seven workflows.

### Changed

- **Breaking: `encode_list_files` returns `{files, total, has_more, next_offset}` and takes
  `offset`.** It returned a bare list cut off at `limit` (200 by default), with no sign that
  files were missing.
- **Breaking: the MCP server is named "ENCODE Toolkit"** (was "ENCODE Project"). Clients that
  match on the server name see the new one.
- **Breaking: the plugin in `plugin/` carries the server and starts it with uv.** It bundles the
  server source (`plugin/encode_connector`) and runs it with
  `uv run --frozen --isolated --no-build` from `plugin/uv.lock`, instead of fetching
  `encode-toolkit@latest` with `npx -y` at every start. It needs `uv` and Python 3.10 or later.
  Two optional, sensitive plugin options (`encode_access_key`, `encode_secret_key`) pass ENCODE
  credentials to the server through the environment.
- **Breaking: the root `.claude-plugin/plugin.json` and `.cursor-plugin/plugin.json` start
  `encode-toolkit@0.3.4` instead of `@latest`.** The root manifest's hand-kept `tools` list,
  which had drifted from the server, is removed.
- **Breaking: credential handling.** `encode_manage_credentials(action="clear")` can now return
  `success: false` when the keyring or the fallback file could not be emptied. After a clear,
  nothing is read back in that process (environment, keyring or file) until new credentials are
  stored. `ENCODE_ACCESS_KEY` and `ENCODE_SECRET_KEY` now take priority over stored credentials
  and are kept in memory only; they used to be copied into the keyring or the encrypted file and
  kept being used after they were removed from the configuration. When they hold a key pair, the
  reply to `action="store"` carries an `environment_note`: the stored keys are used for the rest
  of the session, and the environment wins again from the next start.
- **Breaking: five commands are removed.** `search-encode`, `download-encode`, `cite-encode`,
  `cross-reference` and `track-experiments` had the same names as skills, so each name was
  offered twice under `/encode-toolkit:`. The skills answer to those names. The commands that
  remain are `browse-files`, `compare-experiments`, `log-provenance`, `manage-credentials` and
  `quality-check`.
- **Breaking: ChIP-seq, ATAC-seq and RNA-seq publish MultiQC data as `multiqc_report_data/`**
  (was `multiqc_data/`). Their report now has a title like the other four workflows, and MultiQC
  names the data folder after the report file.
- **`encode_download_files` and `encode_batch_download` are annotated `destructiveHint: true`.**
  They replace a file already at the target path once the new download has passed its MD5 check.
- **Paging reads results from the top.** ENCODE answers 403 to a search that skips hits with
  `from`, so every page with an offset failed. A page is now cut from the first `offset + limit`
  hits; offsets stop at 1,000 results, and a reply that cannot give a `next_offset` carries a
  `paging_note` asking for narrower filters. A page that reaches past result 1,000 stops there
  and says so (`has_more: true`, `next_offset: null` and the `paging_note`).
- `encode_search_files` and `encode_batch_download` with an organism report `total_note` only
  when the total is a lower bound. With an organism, `status` applies to the files, not to the
  experiments that are read.
- **The assay titles follow ENCODE's catalog** (80 in `ASSAY_TITLES`): GRO-seq, Micro-C, HiChIP,
  PLAC-seq, CUT&RUN and CUT&Tag, which ENCODE has no experiments for, are removed; "FlowFISH
  CRISPR screen" is "Flow-FISH CRISPR screen"; FACS CRISPR screen, the three control assays,
  the two perturbation assays and pooled clone sequencing are added. The output types add the
  sparse gene, peak and transcript count matrices.
- `encode_get_facets` keeps every facet and shows its 50 most frequent terms. Facets with more
  than 200 terms (for example `target.label`) were dropped without notice.
- The npm wrapper runs `uvx encode-toolkit==<its own version>`, so uv can no longer start an older
  cached release. The package descriptions and keywords on npm and PyPI describe the toolkit.
- **IDR runs on relaxed peak calls** in ChIP-seq and ATAC-seq. It was given MACS2 peaks already
  thresholded at q < 0.05, which IDR does not support. A second MACS2 call at p < 0.01 keeps the
  500,000 (ChIP-seq) or 300,000 (ATAC-seq) strongest peaks, as the ENCODE pipelines do; the
  published peaks are still the q < 0.05 calls.
- **ChIP-seq publishes the whole alignment.** The aligned BAM and its flagstat used to drop
  unmapped and MAPQ < 30 reads, so the mapping rate always read about 100%. The MAPQ 30 filter
  now applies at the filtering step only. DNase-seq publishes `alignment/<sample>.raw.flagstat.txt`
  from the unfiltered alignment and passes it to MultiQC.
- **WGBS needs exactly one `.fa` in `--genome_dir`** (or `--genome_fasta`). MethylDackel took the
  first FASTA it found, so a folder with one file per chromosome gave calls for one chromosome.
- All seven pipelines run their tasks under `bash -euo pipefail`, so a command that fails inside
  a pipe fails the task instead of leaving a truncated file. Every pipeline that trims runs Trim
  Galore with `--gzip`. Generated `nextflow.config` headers and the CUT&RUN MultiQC title name
  the workflows "ENCODE Toolkit" pipelines: they are this project's, not the ENCODE DCC's.
- The Hi-C MultiQC report covers FastQC only: MultiQC 1.21 has no pairtools module. The pairtools
  statistics are still published under `pairs/` and `qc/`.
- **Image and environment pins.** numpy 1.26.4 is pinned on every pip line of the Hi-C image and
  in its conda environment; the ChIP-seq and ATAC-seq environments pin numpy 1.23.5 as their
  images do; DNase-seq pins numpy 1.26.4 and SciPy 1.13.1 for RGT in both. bedGraphToBigWig comes
  from UCSC's v479 directory in five images instead of the rolling one. The Hi-C image is built
  for linux/amd64, the only platform with pairtools 1.1.2 wheels. The CUT&RUN environment adds
  SEACR 1.3, and the Hi-C environment takes cooltools, hic-straw and pyGenomeTracks from bioconda.
- **CI**: `validate.yml` checks that the plugin's copy of the server and its license match the
  originals, that `plugin/uv.lock` matches `plugin/pyproject.toml`, and that the command in
  `plugin/.mcp.json` starts a server listing all 20 tools; it parses both manifests and fails on
  a skill without `SKILL.md`. `pipelines.yml` runs each pipeline end to end on synthetic data
  and keeps the Nextflow log on failure. `release.yml` checks PyPI for the exact version (a
  substring match took 0.4.0 for published once 0.4.0b1 existed), publishes to npm only after
  PyPI, and makes a beta tag a GitHub prerelease.
- `check-skill-docs.py` no longer checks a record's `life_stage` (ENCODE's life stage and age
  text) against the filter values. `check-tool-versions.py` compares the new numpy pins.

### Fixed

- **CRISPR screens, MPRA and STARR-seq were not found.** ENCODE stores the 12 functional
  characterization assay titles as `FunctionalCharacterizationExperiment` objects, so
  `encode_search_experiments` and `encode_get_facets` matched nothing for them. Both now read
  that object type for these titles, and `encode_get_experiment` and `encode_list_files` read
  their files by the object's own path.
- Files of a functional characterization series had no experiment accession, so
  `organize_by="experiment"` saved them flat. They now carry the series accession, and series
  fields that ENCODE returns as lists are read.
- **A search with no matches returned an HTTP 404 error.** It now returns an empty result. File
  searches with an organism no longer stop at the first experiment without a matching file.
- `encode_list_files` on an accession ENCODE does not know returned an empty list; it now reports
  that there is no dataset with that accession.
- `genetic_modification="CRISPR"` or `"RNAi"` matched nothing because the filter used the
  modification category. It now filters on the method.
- `encode_get_facets(search_type="File", organism=...)` failed with an HTTP error. It now explains
  that files have no organism field, and an unknown `search_type` is rejected the same way.
- **`encode_track_experiment` recorded the wrong pipeline software.** It took the current steps
  of every pipeline an analysis names (for example BWA for ENCODE4 histone runs that used
  Bowtie 2). It now reads the software from the analysis step version of each analysis's files.
- **Citation exports.** BibTeX and RIS split author lists ending in ", and Name" into an empty
  author (`and and`, `AU  - and Name`); the trailing "and" is dropped. All authors are kept
  instead of the first 10. A paper linked to several tracked experiments is one entry that
  lists all of them, and BibTeX keys that would repeat get a `_2`, `_3` suffix. Author lists
  joined with "&" are split too, and BibTeX writes `&` and `%` as `\&` and `\%`.
- **A file listed twice in one download call** is downloaded once, and both entries report the
  result. Two copies used to write to the same path at the same time.
- `encode_compare_experiments` warned "Different organs/tissues" when the portal listed the same
  organ slims in another order, and collection summaries split them into separate groups. Organs
  are now compared and grouped as sets.
- `encode_get_provenance` returned the oldest record for a file path logged more than once; it
  returns the newest.
- Linking a reference that was already linked left a transaction open, so the next write (for
  example tracking the experiment again) failed with "cannot start a transaction within a
  transaction".
- **A failed download deleted the existing file.** Downloads stream to a temporary `.part` file and replace
  the target only after the MD5 check; a failed or corrupt download leaves an existing file as
  it was.
- **`~` in `download_dir` was not expanded**, so files went to a folder named `~`. It is expanded
  now, and a relative `download_dir` starts at `CLAUDE_PROJECT_DIR` when the client sets it (the
  plugin starts the server in its own install folder), otherwise at the working directory.
- Downloads of revoked, in-progress, replaced or deleted files failed with "Redirect host not
  allowed". Redirects to ENCODE's `encode-private` bucket are accepted.
- Empty credential values and unfilled `${...}` placeholders in `ENCODE_ACCESS_KEY` and
  `ENCODE_SECRET_KEY`, which a client passes when a plugin option is left blank, are ignored
  instead of being sent as keys.
- `encode_manage_credentials` said credentials were stored securely and encrypted even when they
  could only be kept in memory. Its reply now says where they went and what that protects.
- **Tool annotations and descriptions.** `encode_get_metadata` is marked as making no network
  request and `encode_log_derived_file` as not idempotent (every call adds a record). The
  descriptions no longer say DNase-seq or histone ChIP-seq have IDR thresholded peaks, explain
  `total_note` and `paging_note`, and use a free-text example that returns results.
- **ATAC-seq**: a fragment of exactly `--nfr_max` bp went to both the nucleosome-free and the
  mono-nucleosome BAM; it now goes to the mono-nucleosome set only. A mistyped `--blacklist` is
  reported at start instead of after alignment (also in ChIP-seq).
- **ChIP-seq**: a `--control` FASTQ with the same file name as a `--reads` FASTQ overwrote its
  reports and made MultiQC fail at the end; the run now stops at start and names the files. The
  sort buffer scales with the task's memory, so a lower `--max_memory` no longer gets the
  alignment killed.
- **CUT&RUN**: Trim Galore always ran with `--nextera`, so TruSeq adapters were never trimmed;
  the adapter is now detected. A `--seacr_threshold` of 1 or more (meant as a percentage) made
  SEACR call nearly every region and is rejected. A sample whose R1 or R2 did not match
  `--reads` was dropped without a message; the run now stops and names it.
- **DNase-seq**: Hotspot2 failed on every run because Debian installs `starch` as
  `bedops-starch`; the image links it. RGT replaced bedGraphToBigWig with an old copy that needs
  libpng12, which broke the signal track. HINT footprinting failed because nothing created its
  output folder, it stops with a message on an RGT data directory built on macOS, and footprints
  are published as plain BED6. Each Hotspot2 task gets its own temp folder, so a shared `TMPDIR`
  cannot mix samples.
- **Hi-C**: cooler 0.9.3 ran with NumPy 2, so `cooler cload` failed and no `.mcool` was written.
  Juicer `pre` gets `--mthreads` for its normalization step. Juicer `pre` and HiCCUPS kill the
  JVM when the heap runs out, so the task is retried with more memory instead of stopping or
  silently dropping regions. When HiCCUPS finds no loops, an empty loop file is published with
  a warning instead of failing the run.
- **WGBS**: Bismark 0.24.2 rejects `--no_mixed` and `--no_discordant`, so alignment failed on
  every run; they are removed. The FASTA is indexed once inside the work folder, not in the
  user's genome folder. MethylDackel uses the task's CPUs, a run that writes no CpG calls stops
  with an error, and the bedMethyl sort spills to the task folder instead of `/tmp`.
- **Aggregation validators**: the peak validators check the score, strand, p- and q-value and
  summit columns, and treat `nan` and `inf` values as malformed. The accessibility validator
  accepts the fixed summit offset of ENCODE's Hotspot2 narrowPeak files and no longer reports
  MACS2 multi-summit rows as Tn5 bias. `validate_methylation.py` streams its input (a
  whole-genome file no longer needs several GB of memory) and rejects `inf` coverage and `nan`
  values. All four count every suppressed column error in the total.
- `install-r-packages.R` printed a package that failed to install or to load and still ended
  with "Installation complete" and exit status 0. It now lists the failed packages and exits 1.
- `install-r-packages.R` rejects an unknown category, and prints the GitHub install line for
  BisqueRNA, which CRAN archived, so `--all` and `--deconvolution` no longer fail.
  `install-nextflow.sh` stops before downloading or replacing anything when Java is missing,
  older than 17 or unreadable, rejects a mistyped mode and removes a partial download.
  `install-python-packages.sh` installs with `python3 -m pip` and rejects more than one category.
- **The organism-filtered file search only looked inside released experiments.** It is what
  `encode_search_files` runs when given an organism and what `encode_batch_download` runs with
  its default organism. It now reads experiments of every status the caller can see; the file
  status filter (default `released`) still applies to the files.
- **A failed dataset lookup listed a CRISPR screen, MPRA or STARR-seq as having no files.** The
  lookup is retried on connection errors and on 429, 502, 503 and 504, and `encode_list_files`
  returns an error when it still fails; it used to fall back to the experiment path and return
  an empty listing.
- **`encode_track_experiment` with an alternate (merged) accession** stored the notes,
  references, publications and pipelines under the requested accession, not the one ENCODE
  returned and the experiment is stored under. They now go under the returned accession, and
  the reply carries a `redirect_note`.
- **Tracking an experiment again while a software lookup failed replaced the stored pipeline
  software with empty lists.** Pipeline info stored by an earlier tracking is now left
  unchanged, and the reply has `software: null` for that pipeline and a `pipelines_note`.
- **`encode_batch_download` counted failed downloads in `summary.total_downloaded`.** It now
  counts successful downloads only.
- **The DNase-seq conda environment could not be installed.** F-Seq2's `setup.py` imports NumPy
  without declaring it, so pip could not build it from the environment's `pip:` section. F-Seq2
  2.0.4 is now installed with a second command (`pip install --no-build-isolation`, from the
  upstream source archive pinned to a commit), and the environment pins `setuptools<82` because
  RGT 1.0.2 imports `pkg_resources`. CI creates the environment, installs F-Seq2 that way and
  runs `rgt-hint` and `fseq2 callpeak`.
- The F-Seq2 entry in the `scientific-writing` software table named the first author as Zhao H;
  it is Zhao N.

### Security

- **Downloads used a predictable temporary file.** Each download now streams to a uniquely
  named `<name>.<random>.part` file created exclusively beside the target. A link planted at
  the old fixed `<name>.part` path could redirect the write, and two downloads of one target
  shared the file.
- **Clearing credentials reported success when the keyring could not be reached.**
  `encode_manage_credentials(action="clear")` now returns `success: false` when a keyring
  backend exists but is locked or unreachable. Storing and clearing ask such a keyring again;
  they used to treat it as absent for the rest of the session.
- Every workflow declares its token permissions: read-only by default, with `contents: write`
  only on the job that creates the GitHub release.
- **Path-style `s3.amazonaws.com` redirects are limited to ENCODE's buckets.** The host alone
  was accepted, so a redirect to any bucket was followed. Now the first path segment must be
  `encode-public`, `encode-files` or `encode-private`, and a path with `.` or `..` segments
  (percent-encoded or not) or a doubled leading slash is refused, so it cannot step out of the
  bucket.
- **The fallback credential file is described as what it is.** It is readable only by its owner
  and encrypted with a key derived from the machine and user name: that keeps the keys out of
  plain text but does not protect them from someone who can read the owner's files. The tool
  reply, docstrings, README, PRIVACY, SECURITY and the security guide no longer call it secure
  storage.
- A credential clear deletes each keyring entry on its own and checks that the keyring and the
  file are empty afterwards, so a store that could not be emptied is reported and cannot hand the
  keys back in the same session.
- The clone-count workflow runs a third-party script pinned to a commit and checked against its
  SHA-256, and keeps `GITHUB_TOKEN` out of `.git/config`.

### Documentation

- **SHOWCASE, the walkthrough, the submission examples and the nine vignettes are rebuilt from
  live data**: real, released accessions and replies recorded from the server replace made-up
  examples, placeholder accessions, invented output and a fabricated citation. The walkthrough's
  download examples use absolute paths.
- `docs/api-reference.md` describes every tool's parameters and reply as implemented, including
  the credential messages and the BibTeX key fallback.
- **Example replies in the skills match what the tools return**: the `encode_list_files` shape,
  the organ warnings of `encode_compare_experiments`, the `auto_linked_references` of
  `encode_track_experiment`, empty search results instead of a 404, and no quality metrics from
  `encode_get_experiment` (for example `batch-analysis`, `jaspar-motifs`,
  `multi-omics-integration`).
- **Claims about ENCODE follow the portal as of December 2026**: there are no CUT&RUN, CUT&Tag,
  GRO-seq, HiChIP, Micro-C or PLAC-seq experiments; histone ChIP-seq peaks are replicated or
  pseudoreplicated peaks and DNase-seq peaks are `peaks`; the H1 cell line is "H1".
  `functional-screen-analysis`, `search-encode` and `regulatory-elements` use the tools for
  CRISPR screens, MPRA and STARR-seq instead of sending users to the portal.
- **QC thresholds follow the current ENCODE data standards**: ChIP-seq NRF > 0.9, PBC1 > 0.9,
  PBC2 > 10 and depth of 20M usable fragments (45M for broad marks); the ATAC-seq standards for
  NRF, PBC, mapping rate, IDR peaks and TSS enrichment; one set of RNA-seq and WGBS bands. FRiP
  of 1% is attributed to Landt et al. 2012 (`quality-assessment`, the pipeline skills, agents).
  The pipeline QC tables say whose each threshold is: an ENCODE standard, a published guideline,
  or this project's working value.
- **What ENCODE's own pipelines do is stated correctly** where the pipeline skills compare
  themselves with them: ENCODE4 ChIP-seq aligns with Bowtie 2, RNA-seq runs STAR in one pass,
  ATAC-seq calls peaks on all fragments, WGBS uses gemBS, and H3K4me1 is a broad mark in ENCODE's
  histone standards.
- **Peak file guidance follows the portal**: IDR thresholded peaks are the preferred default for
  TF ChIP-seq only. ATAC-seq has them, but its preferred default is pseudoreplicated or
  replicated peaks, as for histone ChIP-seq; DNase-seq has none.
- **Skill, agent and command descriptions are limited to what each one does with ENCODE data.**
  Trigger words that would match unrelated requests are gone, the variant, ClinVar, gnomAD,
  GWAS and disease skills say their output is research annotation and not clinical
  interpretation, and PubMed, bioRxiv, ClinicalTrials.gov, Open Targets and Consensus are named
  as separate MCP servers used only when connected. `publication-trust` checks publications,
  and looks at an author's other papers only when asked.
- **Citations are checked against Crossref and NCBI**: every PMID, PMC ID and DOI in the skills
  and their reference files resolves to the paper it is attached to. DOIs, PMIDs, PMC IDs and
  author lists are corrected (for example Yardimci et al. 2019, the pairtools paper, Schultz et
  al. 2015, Nordin et al. 2023, the ENCODE pipelines preprint), and summaries no longer credit
  papers with figures they do not report. `cite-encode` follows
  encodeproject.org/help/citing-encode, and the citation examples in `track-experiments` show a
  real paper.
- **External APIs**: GWAS Catalog v2 endpoints (the legacy API answers 410), gnomAD and Open
  Targets field names, the current JASPAR and UCSC hosts, Ensembl liftover coordinates, and the
  Consensus connector's real tool name in `publication-trust`.
- **Pipeline skills and agents name only what the workflows do**: no `--nextera` for CUT&RUN, no
  `--no_mixed`/`--no_discordant` for Bismark, no `--paired-end` for HINT, no TAD calling for
  Hi-C. The workflows are described as this project's Nextflow implementations, not the ENCODE
  pipelines; `pipeline-guide` lists the official ENCODE WGBS pipeline (gemBS, WDL) and no longer
  claims to write WDL. Reference commands are corrected (rRNA rate, median loop size, the
  suspect list download, the lambda conversion-rate recipe).
- **README**: the assay table and counts follow the server's catalog, the plugin installs in one
  line with its requirements (uv, Python 3.10+), the dead Smithery badge is gone, the VS Code and
  Windsurf configs are corrected, and the project is described as independent of the ENCODE
  Consortium.
- **Install hints no longer pipe a remote script into a shell**: they link to the uv and Docker
  installation docs, and HOMER 4.11 comes from bioconda instead of `configureHomer.pl` over HTTP.
- The setup skill puts the plugin first and passes credentials through the plugin options.
- **PRIVACY** gives the real local paths (`~/.encode_connector`), the hosts the server, skills
  and plugin contact, and how credentials are kept. **SECURITY** and `docs/security.md` list the
  supported versions, all 20 tools in the privilege table and only protections the code
  implements, and say that a download overwrites a same-named file. CONTRIBUTING lists the
  checks CI runs.
- The RNA-seq workflow states, with the STAR source line, why it reads `Signal.*.str1.out.bg` for
  unstranded libraries too: STAR names the first pair of signal files `.str1` in every mode.

## [0.3.4] - 2026-09-20

Bug-fix release for the MCP server, with the pipeline skills, their images and conda environments, the validation scripts and all documentation checked against the code.

### Fixed

- **`encode_track_experiment` failed for every experiment.** The tool passed the experiment's
  assemblies to the tracker as a list, which SQLite cannot store, so tracking stopped with
  `Error binding parameter 13: type 'list' is not supported`. The tests did not see it because
  they mocked the tracker. Assemblies are now stored as joined text, two experiments count as
  compatible when they share an assembly, and a test runs the tool against a real tracker.
- **Search results lost half their fields.** `encode_search_experiments` asked the API for
  `frame=object`, which returns linked objects as paths, so every hit had an empty organism,
  organ and assembly list, and targets and labs came back as slugs (`H3K4me1-human`,
  `bradley-bernstein`) that the tool's own `target` and `lab` filters do not accept. The search
  now names the fields it needs. Checked against a live ENCODE response.
- **Publications without a PMID overwrote each other.** ENCODE lists some papers by PMCID only;
  they collided on the `(experiment, pmid)` key, so one survived while the count reported all of
  them. They are now kept apart, and storing them again does not duplicate them (including a
  row that an older version stored with an empty PMID).
- **`encode_search_files` with an organism ignored `offset`** and reported the number of files
  it had collected as the total, so every page was the first page and `has_more` was false.
  `encode_batch_download` always took that path. Pages now advance and `total` is a lower bound
  that exceeds the page when more files exist. The search also stopped after the first 200
  experiments, and after the first 200 files of each experiment, so later files were never
  found; it now reads further pages of both until the requested page is full (at most 1,000
  experiments, and it says so when it stops there, also in `encode_batch_download`'s replies).
- A negative `offset` in `encode_search_experiments` and `encode_search_files` is treated as 0,
  in the request, in the reported `offset` and in `has_more` / `next_offset`, instead of hiding
  or repeating pages.
- **`encode_get_experiment` always reported zero audit flags.** It asked ENCODE for
  `frame=embedded`, which leaves out the `audit` property, so every experiment looked free of
  errors and warnings (the search tool was not affected). It now asks for `frame=page`. Checked
  against the portal: ENCSR133RZO has 8 warnings and 2 internal-action flags, not 0.
- BibTeX export joined author names with commas, which BibTeX reads as a single author; they
  are joined with `and`.
- **`encode_list_tracked` and `encode_export_data` ignored a filter that matched nothing** and
  returned every tracked experiment. They now return none.
- `encode_batch_download` reported `next_offset` but had no `offset` parameter to continue with;
  it has one now.
- The description of `encode_get_experiment` promised quality metrics. It returns audit counts,
  replicate counts and possible controls, and now says so.
- The value lists behind `encode_get_metadata` named three values ENCODE does not have (file
  format `dat`, output type `stable peaks`, output category `quality metric`) and lacked eleven
  file formats (among them `h5ad`) and eight assemblies. File formats, assemblies and output
  categories now match ENCODE's file schema, and the output types include the single-cell
  sparse gene count matrices.
- `encode_connector.__version__` was a hard-coded `0.2.1`; it now reports the installed version.
- **Four pipelines failed at their last step.** MultiQC names its report after `--title`, so
  CUT&RUN, DNase-seq, Hi-C and WGBS never produced the `multiqc_report.html` they declare. They
  now pass `--filename multiqc_report` (checked against MultiQC 1.21).
- **WGBS**: `MethylDackel extract` was given `--maxDepth`, which 0.6.1 does not accept, so
  extraction could not start. The `--nOT/--nOB` values excluded the 3' ends of reads rather than
  the end-repair bias they were documented to remove (Trim Galore's `--clip_R2 10` already does
  that), so they are gone. The M-bias report captured stdout while MethylDackel prints its
  suggested bounds on stderr. The final sorted BAM was never published. `--min_coverage` now
  filters the bedMethyl files only, so the coverage statistics describe every covered CpG.
- **RNA-seq**: plus- and minus-strand signal tracks were swapped for reverse-stranded (dUTP)
  libraries, the default. Track naming now follows `--strandedness` the way ENCODE's
  `STAR_RSEM.sh` does, and unstranded libraries get a single track. `--strandedness` is
  validated. The kallisto index and the RSeQC gene model were hard-wired to file names in the
  launch directory; they are now `--kallisto_index` and `--rseqc_bed`.
- **DNase-seq**: insert sizes used Picard `CollectInsertSizeMetrics`, which needs R for its
  mandatory histogram and the image has none. It now uses `samtools stats`.
- **ChIP-seq**: `--chrom_sizes` is required up front instead of failing on a missing
  `chrom.sizes` file, the BWA index directory is a parameter (`--bwa_index`), and duplication
  metrics are published (the `publishDir` pattern never matched the file name).
- **ATAC-seq**: the Bowtie2 index directory is a parameter (`--bowtie2_index`), the
  mitochondrial statistics are published, and two parameters that nothing read are removed.
- **CUT&RUN** publishes the fragment BED and the spike-in counts. **Hi-C** publishes the
  pairtools parse statistics and passes the normalization to HiCCUPS explicitly.
- **Cloud profiles**: every pipeline takes `--gcp_project`/`--gcp_workdir` and
  `--aws_queue`/`--aws_workdir`, and stops with a clear message when `-profile gcp` or `aws` is
  used without them. All seven configs now come from one template, so resource limits, SLURM
  queue/account and report settings no longer differ between pipelines.
- `install-nextflow.sh` accepted any Nextflow already on the PATH, which skipped both the pinned
  version and the checksum. It now accepts only the pinned release.
- Trimmed-read FastQC reports are kept and passed to MultiQC in every pipeline that trims.
- Conda environments: `idr` added to ATAC-seq, `picard` added to DNase-seq, BWA 0.7.18.

- **The four validation scripts that ship in the aggregation skills had no tests and several
  bugs.** `validate_methylation.py` rescaled every methylation value at or below 1 by 100, so in
  an ENCODE bedMethyl (percentages) a CpG at 1% was reported as 100% methylated and every real
  file triggered a "mixed formats" warning; the scale is now decided once per file (`--scale`).
  Reversed intervals entered the statistics in the histone and Hi-C scripts, 9- and 10-column
  bedMethyl files were read with the wrong columns, percentages were taken over malformed lines
  too, gzipped inputs crashed, and an empty file passed. All fixed, with 37 tests that run the
  scripts on synthetic files. The skills now say how to run them.

### Changed

- **One version of every tool.** The ChIP-seq, ATAC-seq and RNA-seq images move to the versions
  the other four images and all seven conda environments already pinned: samtools 1.19, Picard
  3.1.1 (Java 17), MultiQC 1.21, cutadapt 4.6, Trim Galore 0.6.10, FastQC 0.12.1, STAR 2.7.11b,
  kallisto 0.50.1, RSeQC 5.0.3. Bowtie2 is 2.5.4 in every image. A kallisto index has to be
  built with 0.50.1; older index files are rejected.
- **FRiP is computed** by the ChIP-seq, ATAC-seq and CUT&RUN workflows
  (`qc/<sample>.frip_mqc.tsv`, shown as a table in MultiQC).
- **IDR compares every pair of replicates** instead of only the first two. Outputs are named
  `peaks/idr/<sampleA>_vs_<sampleB>.idr_peaks.txt`.
- **Hi-C honours `--resolutions`**: the cooler base bin is the smallest requested resolution,
  and the new `--hiccups_resolutions` selects the loop-calling resolutions. Both lists are
  validated before anything runs (positive integers with no empty fields, multiples of the
  smallest), and HiCCUPS
  gets one peak width, window width and merge radius per resolution (juicer_tools exits when
  the `-d` list has a different length).
- The conda environments pin every tool with `==` (a single `=` is a prefix match in conda) and
  add cutadapt 4.6 and OpenJDK 17, as in the images; they resolved to cutadapt 5.2, samtools
  1.19.2 and Java 22 before. Every pin now resolves as written. cutadapt 4.6 has no
  Python 3.11 build, so all seven environments use Python 3.10. The Hi-C and WGBS images
  install `openjdk-17-jre-headless` like the other five instead of Ubuntu's `default-jre`
  (Java 11), and the image smoke tests assert Java 17.
- ATAC-seq publishes `samtools idxstats` (which MultiQC reads) in place of a text line that
  needed `bc` and failed on genomes without the mitochondrial contig.
- WGBS coverage statistics also report the run's `--min_coverage`; deduplication reports reach
  MultiQC. RNA-seq publishes the unique-mapper signal bedGraphs and kallisto's HDF5 output.
- In WGBS, Hi-C, DNase-seq and CUT&RUN every process asks for more memory on a retry.

### Documentation

- Every pipeline skill was reconciled with its workflow: parameters, example commands, output
  layouts, step lists and QC tables now describe what the workflow does. Analyses it does not
  run (for example FRiP, NSC/RSC, TSS enrichment, TAD and compartment calling, bisulfite
  conversion rate) are labelled as manual steps instead of being listed as outputs.
- `encode_*` tool calls in 40 skills used 135 parameter names the server does not have (for
  example `encode_list_files(accession=...)` instead of `experiment_accession=`). All are
  corrected.
- Reference commands were checked against the pinned tool versions (Hotspot2, MethylDackel,
  SEACR, Juicer tools, pairtools, RGT, MPRAflow) and corrected.
- **`docs/`, the README, `agents/` and `commands/` were never checked against the code.** The
  API reference, showcase, walkthrough and vignettes showed invented response shapes (facets as
  `key`/`doc_count`, a nested `audit` object, `href`, `files_found`, wrong compatibility verdicts);
  all are corrected to what the server returns, and the API reference documents all 20 tools
  instead of 16. The seven pipeline agents described steps the workflows do not run (Arrowhead
  TAD calling, a WGBS conversion-rate stage, RNA-SeQC, Trimmomatic) and flags they do not use.
  The doc checker now covers all of these folders, and CI also compares `agents/` and
  `commands/` with their copies under `plugin/`.
- The pipeline vignettes and the pipeline-execution walkthrough told users to run
  `nextflow run ENCODE-DCC/chip-seq-pipeline2` (the official ENCODE pipelines are WDL, not
  Nextflow), to pull images that were never verified, and to pass options that no longer exist
  (`--motif_db`, `--restriction_site`, `--gtf`, `--lambda_genome`, `--single_end`). They now
  build the image from the skill's Dockerfile and run the toolkit's own workflows with real
  parameters, outputs and versions; DNase-seq is documented as paired-end only, and WGBS
  conversion rate as a manual check.
- Examples used values ENCODE does not have: the assay title `RNA-seq` (it is `total RNA-seq`,
  `polyA plus RNA-seq`, ...), and the output types `chromatin interactions` (it is `loops`) and
  `filtered feature barcode matrix`. Four `encode_link_reference` calls omitted the experiment.
  The WGBS CpG-coverage one-liner piped BAM output into `awk`; it uses `bedtools coverage` now.

### CI

- The seven `nextflow.config` files are generated by `.github/scripts/gen-pipeline-configs.py`, and CI fails
  when a config differs from what the generator writes.
- `check-tool-versions.py` fails the build when a pipeline image and its conda environment pin
  different versions of the same tool, when the image pins a package the environment does not,
  or when both install a tool the environment leaves unpinned. It compares Java too and rejects
  an unversioned `default-jre`. Dockerfile comments do not count as evidence, and the few
  deliberate exceptions (packages from the Ubuntu base) are printed.
- `check-skill-docs.py` fails the build when a skill shows a tool call the server would reject
  or a `nextflow run` example with a parameter or profile the pipeline does not declare, and
  when an example output uses a field the server never emits (model fields, dict keys and
  SQLite columns, read from the source with `ast`). It also rejects a call that omits a required
  argument, and filter values ENCODE does not use (`assay_title="RNA-seq"`), in calls to the
  tools that query the portal and in example outputs (single values, lists and facet terms).
  Example outputs are checked against the fields that the documented tool itself can return,
  followed through the code it calls, its models and the SQL rows it reads, not against one
  list for the whole server.
- Image smoke tests start FastQC and Trim Galore; the preview suite covers the new parameters
  and the cloud-profile checks.

## [0.3.3] - 2026-09-20

Pipeline skills release. The Python package (MCP server) is functionally identical to 0.3.2.

### Fixed

- **All seven Nextflow pipelines now run on current Nextflow (validated on 26.04.6).** The
  workflows mixed top-level statements with process definitions and four configs defined a
  function, both of which the strict parser rejects. Validation and channel setup moved into the
  `workflow` block, and `check_max` was replaced by `process.resourceLimits`.
- **ChIP-seq**: the workflow called each process twice (samples, then controls), which Nextflow
  does not allow, so it could not start. Controls now go through the same calls and are split
  off before peak calling, where they are pooled. `--control` is optional. Signal tracks now
  receive the sample ID they were missing.
- **CUT&RUN**: SEACR was given the control BAM instead of a control bedGraph; spike-in scale
  factors were computed but never applied to the signal track; `--seacr_mode` was ignored;
  MACS2 peak calling always failed on a no-op `mv`; fragments were extracted from a
  coordinate-sorted BAM, which drops most read pairs; `--control` and chromosome sizes were
  not staged into tasks.
- **DNase-seq**: Hotspot2 was called with options it does not have and without its mandatory
  center-sites file; the image pinned a Hotspot2 tag that does not exist and lacked `modwt`
  and `bc`. Footprinting could pair a BAM with another sample's peaks. `--hotspot_index` is
  replaced by `--hotspot_center_sites` and `--hotspot_mappable`.
  HINT footprinting needs an RGT data directory that the container's unprivileged user could
  never find; it is now an explicit input, `--rgt_data`, checked before the run starts.
- **WGBS**: the bedMethyl conversion divided by zero on MethylDackel's header line, so
  extraction always failed; only CpG was converted although CHG and CHH were promised;
  `--no_overlap` toggled `--mergeContext`, which is unrelated to mate overlap (renamed
  `--merge_context`). bedMethyl score and strand now follow the ENCODE format.
- **RNA-seq**: the RSEM reference is a file prefix but was required to be a directory.
- **ATAC-seq**: the BAM index was not passed to the Tn5 shift step, which `alignmentSieve`
  requires; the mitochondrial fraction used `bc`, which the image lacked, and silently wrote an
  empty value; duplication metrics were never published. The workflow now states that it needs
  paired-end reads instead of filtering every single-end read away.
- **Hi-C**: `pairtools sort` was given a temporary directory that was never created. HiCCUPS
  now runs its CPU mode by default, because the image has no CUDA runtime (`--hiccups_gpu`).
- **IDR** (ChIP-seq, ATAC-seq) picked two peak files in arbitrary order and crashed with a
  single replicate. The pair is now sorted, and IDR is skipped below two replicates.
- **Pipeline images had never been built.** Beyond missing `build-essential`, `unzip`, `bc`, and
  Boost: `idr`, `trim-galore`, and `phantompeakqualtools` are not PyPI packages; `deeptools
  3.5.4` was never published; BWA 0.7.17 does not link with current GCC (now 0.7.18); Picard 3
  needs Java 17; MethylDackel needs libBigWig; SEACR could not find its R script through a
  symlink; RGT 0.13.2 and pairtools 1.0.3 no longer install (now 1.0.2 and 1.1.2). Index
  prefixes are resolved from staged files, so cloud executors work.
- **Conda environment files** pinned packages that do not exist (`hotspot2`, `hint`, `f-seq2`)
  or cannot be installed together. All seven now solve, and the Anaconda `defaults` channel is
  no longer used.
- Pipelines referenced container images that do not exist. Each config now uses an image built
  from the skill's own Dockerfile, with a fixed tag and a `--container` override.
- `gcp` profiles used the retired `google-lifesciences` executor; they now use `google-batch`.
- QC references: `samtools view` needs `-L` for a BED file; the WGBS coverage one-liner never
  counted bases at 5x or more.

### Changed

- **Removed parameters that had no effect**: `--aligner` and `--lambda_genome` (WGBS),
  `--motif_db` (DNase-seq), `--restriction_site` (Hi-C), `--gtf` (RNA-seq). The skills now
  describe what the workflows actually do.
- `install-nextflow.sh` installs a pinned Nextflow release and verifies its SHA-256 before use,
  instead of piping a remote script into a shell. It no longer fails when the install
  directory is not on the `PATH`.
- `install-python-packages.sh` installs against `constraints.txt`, a lock file with exact
  versions for Python 3.10+, generated from `requirements.in`.
- The pipeline guide now separates the official ENCODE WDL pipelines from this toolkit's own
  Nextflow implementations, and no longer cites repositories or images that do not exist.
  Pipeline images are no longer labelled as maintained by the ENCODE DCC.

### Added

- `Pipelines` CI workflow: `nextflow lint`, `nextflow run -preview` across parameter
  combinations, profile resolution, a Docker build of every pipeline image with checks that
  the tools each workflow calls are present and actually start, a dry-run solve of every conda
  environment, shellcheck, and a `skills/` vs `plugin/skills/` identity check.

## [0.3.2] - 2026-09-20

Maintenance release. The Python package is functionally identical to 0.3.1.

### Fixed

- `bioinformatics-installer` skill: the ChIP-seq walkthrough pointed at `scripts/chipseq-env.yml`
  (the file lives in `environments/`) and at an `annotation-env.yml` that did not exist. The first
  path is corrected and the second is replaced with an explicit `conda create` command.

### Changed

- Removed local tooling configuration files from the repository and ignored them going forward.
- `CONTRIBUTING.md` and `docs/SHOWCASE.md` now use the ENCODE Toolkit name and the current skill
  count (47).

## [0.3.1] - 2026-09-20

### Fixed

- **Server failed to start on fresh installs.** The `mcp` dependency had no upper bound, so new
  environments resolved `mcp` 2.x, which removed `mcp.server.fastmcp`. Startup then crashed with
  `ModuleNotFoundError: No module named 'mcp.server.fastmcp'`. The dependency is now capped at
  `mcp[cli]>=1.0,<2`. Existing installs that already had `mcp` 1.x were not affected.

  If you hit this error, uv may have cached the broken environment. Refresh it once with
  `uvx --refresh encode-toolkit` (or `uv cache clean encode-toolkit`); pip users can run
  `pip install --upgrade encode-toolkit`.

### Security

- The ChIP-seq, ATAC-seq, and RNA-seq pipeline Dockerfiles now download the UCSC
  `bedGraphToBigWig` executable over HTTPS instead of plain HTTP.

### Changed

- The source distribution now contains only the Python package, tests, and project documents.
  It previously bundled the whole repository, including editor configuration and a duplicate
  copy of the plugin tree (1.6 MB down to 118 KB). The wheel is unchanged.
- Updated dead GREAT links in the `peak-annotation` and `multi-omics-integration` skills.

### Added

- Packaging regression test that fails if the `mcp` dependency loses its upper bound.

## [0.3.0-beta.1] - 2026-03-08

Initial public beta release.

### Features

- **20 MCP tools** for searching, downloading, and tracking ENCODE data
  - Search experiments and files with comprehensive filters and pagination
  - Download files with MD5 verification, concurrent downloads, and directory organization
  - Local experiment tracking with SQLite (publications, pipelines, quality metrics)
  - Cross-reference with PubMed, bioRxiv, ClinicalTrials.gov, GEO
  - Citation export (BibTeX, RIS) for reference managers
  - Data provenance chain for derived files
  - Batch download with dry-run preview

- **47 skills** across 10 categories
  - Core: setup, search, download, track, cross-reference
  - Analysis: quality assessment, integrative analysis, regulatory elements, epigenome profiling, compare biosamples, visualization, motif analysis, peak annotation, batch analysis
  - Functional genomics: CRISPR/MPRA/STARR-seq screen analysis
  - Data aggregation: histone, accessibility, Hi-C, methylation
  - External databases: UCSC, GEO, gnomAD, Ensembl, GTEx, ClinVar, CELLxGENE, GWAS Catalog, JASPAR
  - Workflows: provenance, citations, variant annotation, pipelines, single-cell, disease research, publication trust, bioinformatics installer, scientific writing, liftover coordinates
  - Pipeline execution: ChIP-seq, ATAC-seq, RNA-seq, WGBS, Hi-C, DNase-seq, CUT&RUN (Nextflow + Docker)
  - Meta-analysis: scRNA-seq meta-analysis, multi-omics integration

- **Async ENCODE API client** with retry logic, 1-hour TTL cache, and rate limiting
- **OS keyring credential management** with Fernet-encrypted file fallback
- **Thread-safe SQLite tracker** with full transaction safety
- **Streaming downloads** with 64KB chunks and SSRF-safe redirect validation
- **568 tests** with 98% code coverage
- **34 literature reference documents** (~320 papers cataloged with DOI, PMID, key findings)
- **9 scientist-facing vignettes** with real ENCODE API output
- **GitHub Actions CI/CD** (pytest across Python 3.10–3.13, ruff lint, plugin validation)
