# Domestic Violence Research: Questionnaires, Audio, and Text

A dissertation research workspace for exploring domestic-violence questionnaire responses and Portuguese audio recordings. The project brings together questionnaire preprocessing and clustering, speaker diarization, transcription, and exploratory transcript classification in Python notebooks.

The implemented work is concentrated in **questionnaires** and **audio**. The dedicated **text/APAV testimony** section is currently an empty notebook scaffold. There is no implemented multimodal fusion stage, packaged application, or unified command-line runner.

![Overview of the three research sections](docs/diagrams/project-overview.png)

**Research status:** exploratory and notebook-driven. Questionnaire classifiers learn algorithm-generated cluster labels; they do not establish independently validated detection of abuse. Audio classification depends on pre-existing victim/non-victim labels. Existing charts and metrics require the methodological checks described below before scientific interpretation.

## Contents

- [Repository structure](#repository-structure)
- [Installation](#installation)
- [Questionnaire workflow](#questionnaire-workflow)
- [Audio workflow](#audio-workflow)
- [Text / APAV testimony section](#text--apav-testimony-section)
- [Data and generated results](#data-and-generated-results)
- [Limitations and reproducibility](#limitations-and-reproducibility)
- [Privacy, credentials, and reuse](#privacy-credentials-and-reuse)

## Repository structure

Original folder and notebook spellings are retained so existing paths remain recognizable.

```text
projeto_tese/
├── Questionares/                       Questionnaire analysis
│   ├── Survey_data.ipynb                Cleaning, recoding, aggregation, normalization
│   ├── k-means.ipynb                    Normalized-feature K-means exploration
│   ├── k-means_full_data.ipynb          Unnormalized-feature K-means and classifier experiments
│   ├── DBSCAN_full_data.ipynb           DBSCAN parameter search and comparisons
│   ├── Hierarchical_Clustering_full_data.ipynb
│   ├── Combine_data.ipynb               Feature-combination/DBSCAN exploration
│   └── data/                           Survey CSVs and extensionless processed CSVs
├── Audio/
│   ├── Clean_data.ipynb                 Diarization and consecutive speaker-turn grouping
│   ├── tranform_into_text.ipynb         Portuguese transcription and spaCy exploration
│   ├── lstm.ipynb                       Word2Vec + bidirectional LSTM on transcripts
│   ├── data/
│   │   ├── melspectogram.ipynb          Optional signal-cleaning/spectrogram branch
│   │   ├── edited/                     RTTM speaker annotations; local edited audio
│   │   └── wav/                        Matching WAV inputs, kept locally
│   ├── speaker_groups_sequential*/     Grouped turns; local WAVs and small artifacts
│   ├── speaker_segments/               Speaker segments; local WAVs and artifacts
│   └── speakers_segments_segmented/    Labeled recordings and transcript folders
├── text/
│   └── clean_data.ipynb                 Empty scaffold; no text-processing implementation
├── docs/
│   ├── diagrams/                       PNG diagrams, editable SVGs, and generator
│   └── research-notes.md                Detailed execution and interpretation caveats
├── requirements.txt                    Shared/questionnaire notebook dependencies
├── requirements-audio.txt              Additional audio/transcript dependencies
└── .gitignore                          Local media, environments, caches, and credentials
```

The root also retains historical/scratch files. `result.py` and `Audio/test.py` compare Pascal-parser output; `sebas.ipynb` contains unrelated injury-data and image experiments. `injuries.xlsx` is a sports-injury dataset. `test.py` creates a chart from hardcoded annual counts without an accompanying source citation. These are not dissertation pipeline entry points or an automated test suite.

## Installation

### 1. Clone and create a Python environment

Access to this private repository is required. The existing local environment records **CPython 3.12.6**; use Python 3.12 as the starting point. Old notebook metadata claiming Python 2.7 is stale.

```powershell
git clone https://github.com/Leonerdo15/projeto_tese.git
cd projeto_tese
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m ipykernel install --user --name projeto-tese --display-name "Python (projeto_tese)"
```

On Linux/macOS, create the environment with `python3.12 -m venv .venv` and activate it with `source .venv/bin/activate`. If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` directly instead of changing system-wide execution policy.

The requirement files pin direct dependencies found in the recovered environment. They are a reconstruction aid, **not a validated lockfile**. The research notebooks have not been re-executed to establish end-to-end reproducibility.

The combined requirements and build constraint were checked successfully with pip's fresh-environment dry-run on Windows/Python 3.12. This validates dependency resolution, not model inference or notebook results.

### 2. Install audio dependencies when needed

Install FFmpeg separately and ensure `ffmpeg -version` works in your terminal. The transcription notebooks use it through Whisper/pydub. See [Whisper's official installation instructions](https://github.com/openai/whisper#setup).

For the CUDA 12.6 PyTorch build observed locally:

```powershell
python -m pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cu126
python -m pip install --build-constraint build-constraints.txt -r requirements-audio.txt
python -m spacy download pt_core_news_lg
```

Choose a wheel appropriate to your hardware using the [official PyTorch version instructions](https://pytorch.org/get-started/previous-versions/#v260). A CPU build uses `--index-url https://download.pytorch.org/whl/cpu`, but the diarization notebook explicitly requests CUDA and needs its device selection adjusted for CPU execution. Whisper `large` also has substantial compute and memory requirements.

The audio installation uses pip's build-constraint option (pip 25.3 or later). `build-constraints.txt` preserves `pkg_resources` for the retained Whisper release's legacy source build without fixing the main environment's build-tool version.

The Hugging Face Hub dependency is pinned to the recovered version because this pyannote release calls its older `use_auth_token` API.

The recovered Portuguese spaCy model is `pt_core_news_lg` version 3.8.0. Models downloaded by Whisper, pyannote, or spaCy are external resources, not bundled project models.

### 3. Configure gated diarization access

The diarization notebook uses `pyannote/speaker-diarization-3.1`. Follow its [official model-card prerequisites](https://huggingface.co/pyannote/speaker-diarization-3.1), including access terms for that model and `pyannote/segmentation-3.0`.

Set a Hugging Face read token in the same shell that starts Jupyter:

```powershell
$env:HF_TOKEN = "your-hugging-face-read-token"
```

On Linux/macOS, use `export HF_TOKEN="your-hugging-face-read-token"`. The notebook reads `os.environ["HF_TOKEN"]`. Keep token values out of source files and saved outputs. A `.env` file is not loaded automatically.

## Questionnaire workflow

![Questionnaire preprocessing and exploratory modeling pipeline](docs/diagrams/questionnaire-pipeline.png)

Launch Jupyter **from `Questionares`** so its relative `data/...` paths resolve:

```powershell
cd Questionares
python -m jupyter lab
```

Select the `Python (projeto_tese)` kernel. Review paths and cells before running them. Each analysis notebook is a separate experiment; there is no requirement to run all clustering methods in sequence.

1. Open [`Survey_data.ipynb`](Questionares/Survey_data.ipynb). It reads the original survey CSV, removes all-null/administrative fields, filters a consent response, trims and recodes answers, aggregates feature groups, and applies normalization and correlation-based reductions. Many transformations select columns by position, so the original export schema matters.
2. This notebook writes the extensionless CSVs `data/clean_data` and `data/non_normalized_data`. Their current stored versions have **9** and **26** columns respectively. Group numbers are present in code; their substantive meanings are not documented sufficiently to rename them.
3. Open the experiment corresponding to your question:

| Notebook | Actual input | Main implemented analysis |
|---|---|---|
| [`k-means.ipynb`](Questionares/k-means.ipynb) | `data/clean_data` | Standardization, elbow plot, two-cluster K-means, PCA, cluster summaries |
| [`k-means_full_data.ipynb`](Questionares/k-means_full_data.ipynb) | `data/non_normalized_data` | K-means, projections, random-forest/decision-tree prediction of cluster labels |
| [`DBSCAN_full_data.ipynb`](Questionares/DBSCAN_full_data.ipynb) | `data/clean_data` | Parameter search, DBSCAN, UMAP, SMOTE and classifier comparisons |
| [`Hierarchical_Clustering_full_data.ipynb`](Questionares/Hierarchical_Clustering_full_data.ipynb) | `data/clean_data` | Ward linkage, agglomerative clustering, projections and classifier experiments |
| [`Combine_data.ipynb`](Questionares/Combine_data.ipynb) | `data/clean_data` | Averaging feature combinations, DBSCAN parameter exploration and candidate analysis |

Despite their names, not all `*_full_data` notebooks read unnormalized data. Also, `Questionares/clean_data` is a separate older 16-column export; the current analysis input is **`Questionares/data/clean_data`**.

The combination search can perform hundreds of thousands of DBSCAN fits. Start with selected cells and a reduced search when exploring execution cost. Existing output files include correlation/boxplot images, clustering projections, parameter summaries, and model-comparison CSVs.

## Audio workflow

![Audio diarization, manual labeling, transcription and transcript classification](docs/diagrams/audio-pipeline.png)

Restore the required local recordings before processing audio. MP3/WAV files are deliberately excluded from the current Git snapshot; cloning alone does not supply them.

Launch Jupyter **from `Audio`** for the main audio notebooks:

```powershell
# From the repository root
cd Audio
python -m jupyter lab
```

### Speaker diarization and segment grouping

[`Clean_data.ipynb`](Audio/Clean_data.ipynb) selects an input such as `data/podcast008.mp3`, runs pyannote diarization, and writes `data/edited/audio_<stem>.rttm` speaker/timing annotations. Subsequent code reads the corresponding **pre-existing** `data/wav/<stem>.wav`, groups consecutive turns attributed to the same speaker, and exports grouped WAV files under `speaker_groups_sequential/<stem>/`.

Prepare matching WAV inputs separately: the active notebook does not perform this conversion. Diarization estimates **who spoke when**; it is not guaranteed isolation of simultaneously speaking voices. Review the recording choice, CUDA availability, model access, output paths, and the annotation/WAV pairing before running.

### Labeling and Portuguese transcription

Victim/non-victim folders are pre-existing labels used by downstream experiments. Their assignment is a manual prerequisite; the repository does not implement automatic labeling.

[`tranform_into_text.ipynb`](Audio/tranform_into_text.ipynb) provides Portuguese transcription experiments with Whisper `large`, mono/16 kHz conversion, UTF-8 text exports, and spaCy sentence/part-of-speech exploration. Separate cells use Google's SpeechRecognition backend with `pt-PT`.

The notebook includes an outdated absolute Windows path and inconsistent `vitima`/`vitimas` directory names. Update those cell paths to the intended local folder before execution. Select the transcription route deliberately: **Google-backed cells transmit audio to an external service**, whereas Whisper performs inference locally after downloading its model.

### Transcript classification

[`lstm.ipynb`](Audio/lstm.ipynb) works on labeled transcripts, rather than directly classifying waveforms. It tokenizes text, trains 100-dimensional skip-gram Word2Vec embeddings, freezes an embedding layer, and trains a bidirectional LSTM with dropout and a sigmoid output. Experiments include minimum transcript-length thresholds, length bins, and augmentation with the pre-existing `CalarNuncaEspecial` transcript set.

Outputs include evaluation CSVs, confusion matrices, ROC/accuracy figures, and classification reports. The notebook does not persist a trained model. The provenance of `CalarNuncaEspecial` and its relationship to APAV are not established by the code.

**Before running all cells:** one cleanup cell moves recordings shorter than three seconds into a `lixo` folder. Inspect this cell and back up your recordings before selecting it.

### Optional signal-cleaning and spectrogram branch

[`Audio/data/melspectogram.ipynb`](Audio/data/melspectogram.ipynb) resamples to mono 16 kHz, normalizes amplitude, trims silence, applies noise reduction and a 300–3400 Hz band-pass, then creates cleaned WAVs and 128-bin mel-spectrogram PNGs. Run this notebook with **`Audio/data`** as the working directory and check its relative label-folder paths. This is an optional experiment, not a required stage of the transcript classifier.

## Text / APAV testimony section

[`text/clean_data.ipynb`](text/clean_data.ipynb) currently contains a single empty code cell. Its local `data` directory is empty. No dedicated APAV testimony collection, ingestion, cleaning, or modeling implementation was found in this section or its tracked history.

The text branch in the overview diagram represents the intended research section, not a working feature. The audio transcription notebooks do process text, but they do not replace a documented APAV testimony dataset pipeline.

## Data and generated results

- **Versioned:** Python/notebook sources, existing survey/processed datasets, transcript TXT files, RTTM annotations, small results and charts, documentation, and diagrams. Saved notebook outputs are retained.
- **Kept locally:** MP3/WAV recordings and their derived audio segments, the downloaded SepFormer checkpoint cache, Python environments, and editor/cache state. `.gitignore` enforces this policy. Existing local files remain in place.
- **Not supplied by a new clone:** excluded recordings/checkpoints, external model downloads, and any private data held outside the repository. Recreate the expected paths and obtain appropriate data access before rerunning dependent cells.
- **Historical artifacts:** `Questionares.rar` is a retained questionnaire archive, not the canonical source for current notebook execution. Existing TXT placeholders and historical processed exports may be empty or stale.

The recovered local audio collection was approximately 31 GB. Keeping it local avoids an oversized Git history and paid large-file storage. Older Git commits can still contain recordings that were tracked previously; this policy applies to the current branch snapshot and future additions.

## Limitations and reproducibility

The original research calculations and recorded outputs are preserved. Documentation does not certify the saved metrics or claim that every notebook runs top to bottom.

- There is no automated test suite, orchestration layer, implemented fusion stage, or exported reusable preprocessing/model pipeline.
- Some projections and clustering metrics include the generated `Cluster` column as a feature. Classifiers use derived cluster labels rather than independently established outcome labels.
- The hierarchical notebook references a missing `utils` module and a `correlations` variable whose initialization is commented out.
- The feature-combination notebook has candidate/index alignment issues that can mismatch data, parameters, and labels.
- Several parameter choices and a final comparison table are hardcoded. Stored results may not correspond to the current source or inputs.
- Small clusters, positional survey-column selection, hardcoded paths, notebook state, unavailable local audio, and GPU/model-access requirements can prevent clean reruns.

Read [the detailed research notes](docs/research-notes.md) before interpreting figures or modifying experiments. Resolve these limitations and validate data partitions and target definitions before using results in dissertation claims.

## Privacy, credentials, and reuse

Raw survey headers include direct identifiers and sensitive responses. Saved notebook outputs can also contain individual records. Keep the repository private and restrict access according to the participants' consent and the project's research permissions. No claim of anonymization or permission for public redistribution is made here.

Hugging Face access is configured through `HF_TOKEN`. Credentials previously embedded in notebook sources were removed from the current version; older commits may still contain them. Revoke/rotate previously embedded tokens and review history before any public release.

No project license or verified blanket redistribution permission was found. Dataset, recording, pretrained-model, and source-code rights must be checked separately before reuse. Refer to the original model cards and data permissions rather than assuming a common license.

Diagrams are provided as PNGs for README rendering and editable SVGs in [`docs/diagrams`](docs/diagrams/). Their deterministic generator can recreate the figures without processing questionnaire or audio data.

To regenerate them from the repository root with Pillow installed:

```powershell
python docs/diagrams/generate_diagrams.py
```

Edit the generator when changing figure content; regeneration overwrites its PNG/SVG outputs. It uses Segoe UI on Windows or DejaVu Sans on Linux.
