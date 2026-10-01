# Research notes and reproducibility limits

These notes describe the code and artifacts present in this repository. They distinguish implemented experiments from intended research scope and identify issues to review before reproducing or interpreting results. The review inspected notebook source and dataset headers; it did not rerun the research experiments or validate saved numerical results.

## Working directories and execution model

The project is a collection of interactive notebooks. It has no shared command-line runner, configuration layer, or integrated questionnaire/audio/text model.

| Work | Notebook location | Required working directory |
| --- | --- | --- |
| Questionnaire preparation and experiments | `Questionares/*.ipynb` | `Questionares/` |
| Diarization, transcription, transcript classification | `Audio/*.ipynb` | `Audio/` |
| Optional spectrogram exploration | `Audio/data/melspectogram.ipynb` | `Audio/data/` |
| Intended testimony preparation | `text/clean_data.ipynb` | No implemented workflow |

Relative data paths are resolved against the kernel's working directory. Opening a notebook does not guarantee that every kernel starts in the expected folder. Check that directory before running cells.

The notebook metadata reports Python 2.7.6, although the source uses Python 3 features. The existing local environment was observed to use Python 3.12.6; this is an environment observation, not a verified dependency lock or a guarantee that every experiment runs successfully.

## Questionnaire preparation

[`Survey_data.ipynb`](../Questionares/Survey_data.ipynb) reads the long-named `Unveiling Red Flags_...csv` export in `Questionares/data/`. It performs the following operations in source order:

1. Drop columns containing only missing values.
2. Attempt to exclude a non-consenting response using the fifth remaining column, then discard the first five remaining columns.
3. Capitalize and trim string values; map frequency and agreement responses to numbers.
4. Encode selected categorical columns by the order in which their distinct values appear.
5. Average selected questionnaire blocks into numbered groups and discard their original columns.
6. Drop further columns by position; scale values with `MinMaxScaler`.
7. Remove another positional set of columns; average the first eight remaining columns into `Demographic_Average`.
8. Merge selected positively correlated feature pairs by their average, using a correlation threshold of 0.65.
9. Export `data/clean_data` and `data/non_normalized_data` as CSV files without filename extensions.

The notebook does not implement missing-value imputation, despite comments discussing it. Dropping all-null columns is different from resolving missing values in retained columns.

### Feature definitions and existing exports

Group names are implementation labels. The source supplies column ranges but no authoritative domain interpretation for them. The ranges below use zero-based, end-exclusive positions after the earlier cleaning and encoding cells, before any grouping changes the column layout.

| Group | Source-column slice | Group | Source-column slice |
| --- | --- | --- | --- |
| `group 1` | `[14:19]` | `group 2` | `[19:25]` |
| `group 3` | `[25:36]` | `group 4` | `[36:47]` |
| `group 5` | `[47:53]` | `group 6` | `[53:57]` |
| `group 7` | `[57:67]` | `group 8` | `[67:73]` |
| `group 10` | `[77:87]` | `group 11` | `[87:94]` |
| `group 12` | `[94:102]` | `group 13` | `[102:107]` |

Each group is the row-wise mean of its source columns. There is no `group 9` definition in this notebook. A questionnaire codebook is needed to assign validated construct names or interpret these composites.

The current `Questionares/data/clean_data` header contains nine features:

```text
group 2, group 5, group 6, group 8, group 10, group 11,
group 12, Demographic_Average, ((group 7)+(group 3))+(group 4)
```

This is the header of the existing export, not an independently verified rerun result. The composed feature name records successive pair merges; its nested averages should not be assumed to give every constituent group equal weight.

`Questionares/data/non_normalized_data` is an intermediate 26-column export before scaling and later feature reduction. The copy at `Questionares/non_normalized_data` is byte-identical. In contrast, `Questionares/clean_data` has 16 columns and differs from `Questionares/data/clean_data`; the reviewed notebooks use the latter.

The two original CSV exports in `Questionares/data/`, including `survey_results.csv`, are byte-identical. Existing `best_parameters.csv` and `top_results.csv` contain search summaries and labels, but the current Combine notebook does not save these files.

## Questionnaire experiments and interpretation

| Notebook | Actual input | Main experiment |
| --- | --- | --- |
| [`k-means.ipynb`](../Questionares/k-means.ipynb) | `data/clean_data` | Standardize numeric features; inspect an elbow curve; fit two clusters; visualize PCA and calculate clustering metrics. |
| [`k-means_full_data.ipynb`](../Questionares/k-means_full_data.ipynb) | `data/non_normalized_data` | Fit two clusters; inspect PCA, UMAP and t-SNE; predict generated labels with random forest and decision tree. |
| [`DBSCAN_full_data.ipynb`](../Questionares/DBSCAN_full_data.ipynb) | `data/clean_data` | Search DBSCAN parameters; fit a manually selected configuration; explore UMAP and classifiers with/without SMOTE. |
| [`Hierarchical_Clustering_full_data.ipynb`](../Questionares/Hierarchical_Clustering_full_data.ipynb) | `data/clean_data` | Ward linkage for features and samples; ten sample clusters; projections and label-prediction classifiers. |
| [`Combine_data.ipynb`](../Questionares/Combine_data.ipynb) | `data/clean_data` | Average feature subsets; search DBSCAN configurations; inspect candidate clusters and random forest label prediction. |

The names containing `full_data` do not consistently mean unnormalized input. Follow the actual input paths in the table.

The classifiers use `Cluster` labels produced by clustering the questionnaire features. Their accuracy measures agreement with those generated labels. It does not establish accuracy against independently annotated victim status, abuse categories, or a clinical outcome.

### Issues requiring review

- **Positional preprocessing:** consent checks, demographic selection, removals and group definitions depend on column positions. A changed export or different all-null columns can change their meaning. Verify headers against the intended questionnaire before processing another export.
- **Categorical distances:** category codes depend on encounter order. Numeric distances and means of these arbitrary codes need a methodological justification; no reusable fitted encoding map is saved.
- **Label contamination:** full-data K-means appends `Cluster` to the same dataframe before PCA, silhouette/Davies–Bouldin scoring, UMAP and t-SNE. The generated label therefore becomes an input feature. Initial DBSCAN and hierarchical projections also include `Cluster`; review these calculations before interpreting plots or comparing metrics.
- **Hierarchical execution:** the notebook imports `utils`, but no project module with that name was found. It also references `correlations` while the cell that would create that variable is commented out. It cannot be assumed to run from a clean kernel as stored.
- **Combine candidate mapping:** the parameter table is sorted and its index reset, then those new indexes are used to select from the original candidate-dataframe list. This can associate the wrong data with parameters or labels. Later classification also assumes all candidate frames contain `Cluster`, although only selected frames receive it.
- **DBSCAN selection:** the final model uses hard-coded `eps=0.50` and `min_samples=2`, rather than automatically adopting the best search result. Search scoring includes noise labels even though the cluster-count filter excludes noise.
- **Reported metric table:** the final DBSCAN comparison table contains manually entered numbers. Its “Linear Regression” entries refer to implemented `LogisticRegression` experiments. Treat this table as a saved presentation artifact pending recomputation.
- **Small clusters:** stratified splitting and default SMOTE require sufficient members in each class. They can fail for sparse cluster labels; resampling cannot by itself validate the generated targets.
- **Search cost:** Combine considers every subset of at least two features and 700 DBSCAN parameter pairs per candidate. The current nine-feature export implies 502 candidates and potentially 351,400 fits. Inspect this loop before running it unattended.

## Audio execution and interpretation

[`Clean_data.ipynb`](../Audio/Clean_data.ipynb) performs speaker diarization with pyannote 3.1, writes RTTM turn annotations, and slices a corresponding WAV recording into speaker-labelled segments. Its active example selects `podcast008.mp3` and explicitly uses CUDA.

The matching `data/wav/<stem>.wav` must already exist and have a timeline compatible with the recording used for diarization. WAV preparation is a manual prerequisite. The RTTM destination `data/edited/` must also exist. Diarization identifies who speaks when; slicing those turns does not separate simultaneous overlapping voices.

[`tranform_into_text.ipynb`](../Audio/tranform_into_text.ipynb) contains Whisper `large` and Google speech-recognition alternatives, with Portuguese processing through spaCy's `pt_core_news_lg`. Google recognition uses `pt-PT` and sends audio to an online third-party service; choose the transcription method according to the recording's permitted use.

The transcription notebook contains an old absolute path under `C:\Users\leona\Documents\Uni\Audio\speakers_segments_segmented` and references singular `vitima`, while the inspected folders use `vitimas`. Adapt those paths before a batch run. Victim/non-victim labels are assumed from manual folder organization, not inferred by diarization.

[`lstm.ipynb`](../Audio/lstm.ipynb) models transcript text with 100-dimensional Word2Vec representations and a bidirectional LSTM. It is not a waveform-feature classifier. One cell moves clips shorter than three seconds into a `lixo` directory; inspect that mutation before running the notebook.

Early threshold/bin experiments fit vocabulary or embeddings before random transcript splits. The later baseline-versus-augmentation experiment fits them using training data, but still splits transcripts rather than grouping by participant or episode. Segments from the same source could consequently occur in both training and test sets. Reported performance needs a source-grouped evaluation before claims about generalization.

The positive-only `CalarNuncaEspecial` source has no established provenance in the reviewed code. Some cells depend on previously created global model/tokenizer state. No trained-model persistence call was found, and the audio workflow has not been verified end to end.

## Text status and ancillary files

[`text/clean_data.ipynb`](../text/clean_data.ipynb) has one empty code cell, and `text/data/` contains no files. The intended APAV testimony work is not implemented in this checkout. There is no recovered testimony corpus, text-cleaning workflow, or integration with the other research sections here.

The root also contains unrelated or auxiliary experiments:

- [`test.py`](../test.py) plots hard-coded annual domestic-violence counts for 2014–2023. Its source supplies no data citation; it is not an automated test suite.
- [`result.py`](../result.py) compares two embedded Pascal compiler test logs.
- [`sebas.ipynb`](../sebas.ipynb) reads a sports-injury spreadsheet and separately builds a Portuguese dessert-menu image with Pillow.
- `injuries.xlsx` includes sports injury fields and player identifiers. Its presence does not establish a connection to the dissertation pipeline.

## Research-data handling and reproducibility

Original questionnaire headers include respondent IDs, email/name fields, timestamps, demographic details and sensitive abuse-related questions. Cleaned numeric exports can retain individual-level sensitive information even after direct identifiers are removed. Saved notebook outputs may contain dataframe previews and other records; inspect them as carefully as standalone datasets before wider sharing.

Consent wording and the intended access scope must be checked against the original study documentation. Dataset availability in this checkout does not itself establish permission for redistribution. Do not infer that removing names alone anonymizes questionnaire or audio material.

No automated validation suite, locked reproducible environment, persisted questionnaire transformer, or combined multimodal model was found in the reviewed research code. A reliable reproduction requires confirming inputs and labels, correcting the noted execution/interpretation issues, and rerunning experiments from clean kernels with a recorded environment and evaluation protocol.
