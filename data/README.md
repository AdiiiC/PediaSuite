# PediaSuite — Training Data

Curated, **public** pediatric datasets for training the diagnostic modules. The
app ships with deterministic inference stubs; these datasets let you replace a
stub with a real trained model behind the same interface.

> ⚠️ Use only public, de-identified data. Never commit downloaded data or PHI.
> Each source has its own license — review before use.

## Datasets by module

### Trainable ML modules

| Module | Dataset | Source | Size | License |
|--------|---------|--------|------|---------|
| Bone age | RSNA Pediatric Bone Age | Kaggle `kmader/rsna-bone-age` | ~12k hand X-rays + ages | Research/Challenge |
| Bone age | RSNA Bone Age (full challenge) | Kaggle `tarunsolanki/rsna-bone-age-dataset` | ~14k images | Research |
| Pneumonia | Chest X-Ray Images (Pneumonia) | Kaggle `paultimothymooney/chest-xray-pneumonia` | 5,856 pediatric CXRs | CC BY 4.0 |
| Pneumonia | Guangzhou Women & Children's CXR | Kaggle `tolgadincer/labeled-chest-xray-images` | ~5.8k images | CC BY 4.0 |
| Sepsis | PhysioNet 2019 Sepsis Challenge | `physionet.org/content/challenge-2019` | 40k ICU stays (vitals/labs) | ODC-BY |
| EEG seizure | Helsinki Neonatal EEG | Zenodo `10.5281/zenodo.4940267` | 79 neonates, multichannel EEG | CC BY 4.0 |
| Cry analysis | Donate-a-Cry corpus | GitHub `gveres/donateacry-corpus` | ~450 labeled cries | MIT |
| ROP | Retinopathy of Prematurity | Kaggle `ipremtim/retinopathy-of-prematurity` | Graded fundus images | Verify |

### Reference-standard modules (deterministic calculators)

These tools are driven by authoritative reference tables, not learned models.
The "data" is the standard itself; we validate the calculator by checking it
reproduces held-out rows of the published table (see **Validation** below).

| Module | Reference | Source | License |
|--------|-----------|--------|---------|
| Growth percentile | WHO Child Growth Standards (weight-for-age) | who.int | Public |
| Immunization | CDC Child & Adolescent Schedule | cdc.gov | Public |
| Weight-based dosing | WHO Model Formulary for Children | who.int | Public |
| Jaundice | Bhutani hour-specific bilirubin nomogram | AAP Pediatrics 1999 | Reference |

## How to download

### 1. Kaggle datasets (bone age, pneumonia)

Install the Kaggle CLI and set up your API token (`~/.kaggle/kaggle.json`):

```bash
pip install kaggle
# Place your kaggle.json (from kaggle.com → Account → Create New API Token)
chmod 600 ~/.kaggle/kaggle.json
```

Then run the downloader:

```bash
cd PediaSuite/data
python download_datasets.py --module bone_age
python download_datasets.py --module pneumonia
python download_datasets.py --all
```

### 2. PhysioNet (sepsis) — requires a free PhysioNet account

```bash
pip install wfdb
wget -r -N -c -np https://physionet.org/files/challenge-2019/1.0.0/
```

### 3. Reference tables (growth, vaccine) — direct download

WHO/CDC tables are fetched with `curl`/`wget` automatically:

```bash
python download_datasets.py --module growth
python download_datasets.py --module vaccine
```

Dosing (WHO Model Formulary) and the Bhutani jaundice nomogram are manual PDF
downloads — the script prints the URL and the target folder.

## Validation strategy

Every module ships with a held-out validation step so results are reproducible
and auditable.

**ML modules** — split each dataset **70% train / 15% validation / 15% test**,
stratified by label (and by `sex` for bone age). Guidelines:

- Split at the **patient** level, never the image level, to avoid leakage.
- Tune on the validation split; report final metrics **once** on the test split.
- Metrics: pneumonia / ROP / seizure -> ROC-AUC, sensitivity, specificity;
  bone age -> mean absolute error (months); cry -> macro-F1.
- Save the split manifest to `data/splits/<module>.json` (gitignored) so runs
  are reproducible.

**Reference-standard modules** — validate the calculator against the published
table: hold out a sample of rows (e.g. every 6th age row of the WHO table),
recompute z-scores / doses / risk zones, and assert agreement within tolerance
(z-score +/-0.01, dose +/-5%, jaundice risk-zone exact match). These checks live
in `backend/tests/` and run in CI alongside the unit tests.

## Folder layout (after download)

```
data/
├── download_datasets.py
├── datasets.yaml          # machine-readable registry
├── splits/                # train/val/test manifests (gitignored)
├── raw/
│   ├── bone_age/
│   ├── pneumonia/
│   ├── sepsis/
│   ├── rop/
│   ├── growth/
│   └── vaccine/
└── README.md
```

## Plugging a trained model into a module

Each module in `backend/app/services/modules.py` is a function
(`_bone_age`, `_pneumonia`, `_sepsis`, `_rop`, `_eeg_seizure`, `_cry`) that maps
a `ModuleRequest` to a `ModuleResult`. To use a real model:

1. Train on the dataset above (e.g. an EfficientNet for pneumonia).
2. Save weights to `backend/app/models_store/<module>.pt` (gitignored).
3. Load it once at import in `modules.py` and call it inside the module
   function, returning the same `ModuleResult` shape.

The API, auth, RBAC, dashboard and tests stay unchanged.
