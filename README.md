# 🌈 HM-Bench

<div align="center">
  <p><strong>A benchmark for multimodal reasoning with hyperspectral imagery</strong></p>
  <a href="https://arxiv.org/abs/2604.08884v3"><img src="https://img.shields.io/badge/Paper-arXiv-red" alt="Paper on arXiv"></a>
  &nbsp;&nbsp;
  <a href="https://arxiv.org/pdf/2604.08884v3"><img src="https://img.shields.io/badge/Appendix-arXiv-green" alt="Extended paper with appendix"></a>
  &nbsp;&nbsp;
  <a href="#dataset-download"><img src="https://img.shields.io/badge/Dataset-4%20ZIP%20parts-yellow" alt="Dataset download"></a>
  &nbsp;&nbsp;
  <a href="#quick-start"><img src="https://img.shields.io/badge/Evaluation-VSR%C2%B2-blue" alt="VSR² evaluation quick start"></a>
</div>

---

## 🎯 Overview

**HM-Bench** evaluates how multimodal models answer hyperspectral remote sensing questions. **VSR²** presents each sample through three complementary views. RGB captures scene appearance and spatial context, PCA represents spectral variation, and the report supplies quantitative spectral and spatial descriptors.

---

## 🚀 Key Features

| Feature | Description |
|:---|:---|
| 🌍 Diverse scenes | 23 public hyperspectral datasets spanning agricultural, urban, natural, and Martian scenes. |
| 📊 Benchmark coverage | 19,337 multiple-choice questions across 13 task categories. |
| 🧩 Three complementary views | RGB images, 12-component PCA images, and structured spectral reports. |
| 🧠 Task hierarchy | Six capability dimensions grouped into perception and reasoning. |
| ⚡ Training-free evaluation | VSR² uses a fusion prompt and works with models that accept image and text inputs. |

---

## 📊 Dataset Statistics

| Component | Details |
|:---|:---|
| Hyperspectral samples | 2,178 |
| Public source datasets | 23 |
| Spectral range | 0.38–3.8 μm |
| Spectral bands | 48–440 |
| Sensors | Spaceborne, airborne, UAV, and planetary |
| Multiple-choice questions | 19,337 |
| Task categories | 13 |

---

<a name="dataset-download"></a>

## 📥 Dataset Download

The repository includes the QA files for all 13 tasks. Download the four view archives, `hm-bench-views-part-01.zip` through `hm-bench-views-part-04.zip`, from the repository's **Releases** page. Compare the SHA-256 checksums with `SHA256SUMS.txt` if you want to verify the downloads. Extract each ZIP into the repository root so its `data/` directory merges with the existing `data/qa/` directory. Each archive can be extracted independently.

| 📦 Component | Contents | Location after extraction |
|:---|:---|:---|
| 📝 QA pairs | Questions, options, reference answers, and view paths | `data/qa/task_*/mcq_only.json` |
| 🖼️ RGB images | 2,178 images for visual and spatial context | `data/RGB/` |
| 🌈 PCA images | 2,178 grids of the first 12 principal components | `data/data_PCA_image/` |
| 📄 Spectral reports | 2,178 structured text reports | `data/hsi_reports/` |

### ☁️ Baidu Netdisk and Google Drive

| Data | Baidu Netdisk | Google Drive |
|:---|:---:|:---:|
| 🧊 Raw hyperspectral blocks | [Download](https://pan.baidu.com/s/167-4652sJaW1RujtNHGU4w?pwd=31yj) | [Download](https://drive.google.com/file/d/1Fhwh0AwEZmGOJZidRhXzR85HckTWH_rJ/view?usp=sharing) |
| 📊 RGB images | [Download](https://pan.baidu.com/s/1FcbC1uex5SMD3514iALogg?pwd=r4gp) | [Download](https://drive.google.com/file/d/1ekR1ikPW0k9JPzA6uWn6FDdwtBolBAk5/view?usp=sharing) |
| 🌈 PCA composite images | [Download](https://pan.baidu.com/s/1aaGZKu9632mFdUeqwHieGw?pwd=7viu) | [Download](https://drive.google.com/file/d/11-oS8Di_UsrEoUhldiMmN0eSrd-Io7Vv/view?usp=sharing) |
| 📄 Structured spectral reports | [Download](https://pan.baidu.com/s/1HxTtvBoTqn7F5TJrRID73Q?pwd=3yae) | [Download](https://drive.google.com/file/d/1jpwuMp0hTRA5Cr_0unjPz3h1gKXEH7Gh/view?usp=sharing) |

The GitHub Releases archives include the RGB views. If you get the PCA images or reports from a drive link, extract them into the corresponding directories above and run `python evaluate.py --check-data` to check the paths.

---

<a name="quick-start"></a>

## 🚀 Quick Start

### 🔧 Install and check the data

The evaluator uses Python 3.12 and Pillow. Run these commands from the repository root.

~~~sh
python -m pip install -r requirements.txt
python evaluate.py --check-data
~~~

If your views are stored elsewhere, pass the directory containing `RGB/`, `data_PCA_image/`, and `hsi_reports/` as `--data-root`. Use `--rgb-root` if the RGB directory is stored separately.

### 🧠 Start a model endpoint

Use an OpenAI-compatible Chat Completions endpoint that accepts up to four images per request. The command below starts a local Qwen3-VL server with vLLM. [vLLM model guide](https://docs.vllm.ai/projects/recipes/en/stable/Qwen/Qwen3-VL.html)

~~~sh
vllm serve Qwen/Qwen3-VL-4B-Instruct --port 8000 --limit-mm-per-prompt '{"image": 4, "video": 0}'
~~~

Set `OPENAI_API_KEY` in your shell if the endpoint requires authentication. Pass the exact model ID served by the endpoint to `--model`.

### ▶️ Run the evaluation

Start with one question each from tasks 1 and 11 to check the single-observation and paired-observation inputs.

~~~sh
python evaluate.py --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-VL-4B-Instruct --task 1 11 --limit 1 --output-dir runs/quickstart
~~~

Run all 13 tasks with the command below.

~~~sh
python evaluate.py --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-VL-4B-Instruct --output-dir runs/qwen3-vl-4b
~~~

Use a new output directory for each run. Set `--workers` to increase concurrency when your endpoint can handle simultaneous requests. The default settings use temperature 0, 64 output tokens, a 120-second request timeout, and up to three attempts per question. Use `--omit-temperature` if the server requires its own default.

---

## 📂 Repository Structure

~~~text
HM-Bench/
├── README.md
├── evaluate.py              # Evaluation entry point and metrics
├── vsr2.py                  # Fusion prompt, requests, and answer extraction
├── requirements.txt
└── data/
    ├── qa/                  # task_1/mcq_only.json through task_13/mcq_only.json
    ├── RGB/                 # Extracted from the view archives
    ├── data_PCA_image/      # Extracted from the view archives
    └── hsi_reports/         # Extracted from the view archives
~~~

Each `mcq_only.json` contains a `data` list. The pair of task directory and `item_id` identifies a question. Each entry contains a `question`, letter-keyed `options`, and the reference `answer`. The `rgb_path`, `pca_path`, and `report_path` fields contain either a single relative path or an ordered list for paired observations.

---

## 📈 Results and Scoring

| Output | Contents |
|:---|:---|
| `task_N.jsonl` | Question IDs, raw responses, extracted options, reference answers, and correctness |
| `summary.json` | Per-task metrics and accuracy across all evaluated questions |

The evaluator sends RGB images first, then PCA images, then the prompt with the spectral report. It preserves the order within each view and limits the combined report text to 3,000 characters. The scorer matches the first valid standalone option letter against the reference answer. Accuracy is the number of correct answers divided by the number of evaluated questions. A response with no valid option counts as incorrect. API failures are counted as incorrect, listed separately in the summary, and reported through a nonzero exit code.

---

## 🖼️ Case Studies

The 13 cases illustrate predictions by **InternVL3.5-14B** under PCA-only, Report-only, RGB-only, and full VSR². Select any figure to view it at full size. [arXiv v3, Appendix G](https://arxiv.org/pdf/2604.08884v3)

| Spectral Feature Recognition | Land Cover Classification | Presence Detection |
| :---: | :---: | :---: |
| <a href="case%20study/case_1.png"><img src="case%20study/case_1.png" alt="Spectral Feature Recognition" width="300"></a> | <a href="case%20study/case_2.png"><img src="case%20study/case_2.png" alt="Land Cover Classification" width="300"></a> | <a href="case%20study/case_3.png"><img src="case%20study/case_3.png" alt="Presence Detection" width="300"></a> |

| Counting | Object Location Relationship | Region Delineation |
| :---: | :---: | :---: |
| <a href="case%20study/case_4.png"><img src="case%20study/case_4.png" alt="Counting" width="300"></a> | <a href="case%20study/case_5.png"><img src="case%20study/case_5.png" alt="Object Location Relationship" width="300"></a> | <a href="case%20study/case_6.png"><img src="case%20study/case_6.png" alt="Region Delineation" width="300"></a> |

| Spectral Anomaly Detection | Spectral Unmixing | Vegetation Health/Stress Diagnosis |
| :---: | :---: | :---: |
| <a href="case%20study/case_7.png"><img src="case%20study/case_7.png" alt="Spectral Anomaly Detection" width="300"></a> | <a href="case%20study/case_8.png"><img src="case%20study/case_8.png" alt="Spectral Unmixing" width="300"></a> | <a href="case%20study/case_9.png"><img src="case%20study/case_9.png" alt="Vegetation Health/Stress Diagnosis" width="300"></a> |

| Environmental Pollution Severity Assessment | Basic Change Identification | Change Area Localization |
| :---: | :---: | :---: |
| <a href="case%20study/case_10.png"><img src="case%20study/case_10.png" alt="Environmental Pollution Severity Assessment" width="300"></a> | <a href="case%20study/case_11.png"><img src="case%20study/case_11.png" alt="Basic Change Identification" width="300"></a> | <a href="case%20study/case_12.png"><img src="case%20study/case_12.png" alt="Change Area Localization" width="300"></a> |

| Change Statistical Analysis |
| :---: |
| <a href="case%20study/case_13.png"><img src="case%20study/case_13.png" alt="Change Statistical Analysis" width="300"></a> |

---

## 📚 Additional Supplementary Material and Results

- [1. PCA ablation](#pca-ablation)
- [2. PCA explained variance across datasets](#pca-variance)
- [3. Overall and task-wise results for representative models](#model-results)
- [4. Human baseline](#human-baseline)
- [5. QA quality control](#qa-quality-control)
- [6. Open-ended evaluation](#open-ended-evaluation)

---

<a name="pca-ablation"></a>

### 1. PCA Ablation on the Number of Principal Components

The table reports overall accuracy (%) for 6, 12, and 24 components under the three PCA-based settings in Appendix C. With 12 components, all nine model–setting combinations achieve their highest overall accuracy. In the full VSR² task-level comparison, 12 components lead in 30 of 39 model–task combinations. [Appendix C](https://arxiv.org/pdf/2604.08884v3)

| Model | Input setting | 6 PCs | 12 PCs | 24 PCs |
| :--- | :--- | ---: | ---: | ---: |
| Qwen3-VL-4B | PCA-only | 39.57 | **40.96** | 40.34 |
| Qwen3-VL-4B | RGB + PCA | 39.23 | **42.97** | 42.63 |
| Qwen3-VL-4B | VSR² | 40.47 | **43.23** | 41.98 |
| InternVL3.5-14B | PCA-only | 37.08 | **43.08** | 38.10 |
| InternVL3.5-14B | RGB + PCA | 42.91 | **43.80** | 41.72 |
| InternVL3.5-14B | VSR² | 44.28 | **45.09** | 44.84 |
| LLaVA-v1.5-7B | PCA-only | 31.19 | **34.83** | 31.14 |
| LLaVA-v1.5-7B | RGB + PCA | 36.83 | **37.06** | 35.15 |
| LLaVA-v1.5-7B | VSR² | 38.95 | **40.60** | 40.18 |

---

<a name="pca-variance"></a>

### 2. PCA Explained Variance Across Datasets

Across the 23 datasets, the mean cumulative explained variance is **95.25%** at 3 components, **96.91%** at 6, and **98.05%** at 12. At 12 components, 22 of 23 datasets exceed 95% explained variance. KSC reaches 70.26% at 12 components and requires 37 to reach 95%. [Appendix C](https://arxiv.org/pdf/2604.08884v3)

#### 2.1 Full explained-variance table

EV@k is the cumulative explained variance (%) for the first k principal components. The 90% threshold column comes from the original per-dataset PCA statistics.

| Dataset | Bands | EV@1 | EV@3 | EV@6 | EV@12 | EV@24 | PCs for 90% EV | PCs for 95% EV |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| BayArea_2013 | 224 | 82.52 | 99.81 | 99.96 | 99.99 | 99.99 | 2 | 2 |
| BayArea_2015 | 224 | 54.10 | 99.44 | 99.81 | 99.93 | 99.96 | 2 | 2 |
| Botswana | 145 | 94.62 | 99.40 | 99.67 | 99.78 | 99.87 | 1 | 2 |
| HanChuan | 274 | 92.21 | 99.45 | 99.67 | 99.74 | 99.81 | 1 | 2 |
| Hermiston_2004 | 242 | 76.77 | 93.59 | 96.67 | 97.99 | 98.97 | 3 | 4 |
| Hermiston_2007 | 242 | 73.11 | 90.17 | 95.29 | 97.19 | 98.56 | 3 | 6 |
| Holden | 440 | 95.61 | 98.89 | 99.56 | 99.76 | 99.88 | 1 | 1 |
| HongHu | 270 | 61.95 | 96.90 | 98.11 | 98.78 | 99.25 | 2 | 2 |
| Houston_13 | 144 | 59.15 | 99.66 | 99.94 | 99.98 | 99.99 | 2 | 2 |
| Houston_18 | 48 | 74.62 | 99.65 | 99.93 | 99.98 | 99.99 | 2 | 2 |
| Indianpines | 200 | 58.49 | 90.94 | 93.99 | 96.93 | 98.74 | 3 | 8 |
| Ksc | 176 | 26.18 | 41.79 | 56.49 | 70.26 | 86.21 | 29 | 37 |
| LongKou | 270 | 95.47 | 99.85 | 99.93 | 99.96 | 99.97 | 1 | 1 |
| Nilifossae | 425 | 84.03 | 98.71 | 99.62 | 99.86 | 99.94 | 2 | 3 |
| Paviac | 102 | 75.03 | 99.31 | 99.78 | 99.93 | 99.97 | 2 | 2 |
| Paviau | 103 | 48.65 | 98.42 | 99.35 | 99.81 | 99.94 | 2 | 2 |
| Salinas | 204 | 87.89 | 99.59 | 99.85 | 99.94 | 99.96 | 2 | 2 |
| SantaBarbara_2013 | 224 | 80.99 | 94.45 | 96.39 | 98.09 | 99.38 | 2 | 4 |
| SantaBarbara_2014 | 224 | 82.94 | 96.50 | 97.65 | 98.65 | 99.61 | 2 | 2 |
| Urban | 162 | 68.84 | 98.68 | 99.66 | 99.87 | 99.94 | 2 | 2 |
| Utopia | 432 | 70.64 | 96.78 | 98.15 | 99.02 | 99.47 | 2 | 3 |
| Washington | 191 | 83.44 | 99.49 | 99.87 | 99.96 | 99.98 | 2 | 2 |
| Xiongan | 250 | 60.56 | 99.34 | 99.70 | 99.75 | 99.77 | 2 | 2 |

#### 2.2 Explained-variance curves

![Cumulative explained variance across 23 HM-Bench datasets](./ALL_datasets_variance_comparison.png)

---

<a name="model-results"></a>

### 3. Evaluation Results for Claude and Representative Open-source Models

#### 3.1 Overall accuracy

These scores come from the main results table. For each model, overall accuracy weights questions equally. The final row averages each setting over all 17 models.

| Model | Report-only | PCA-only | RGB-only | RGB + Report | RGB + PCA | VSR² |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Claude-Sonnet-4-6 | 36.57 | 39.48 | 40.95 | 39.65 | 43.11 | 44.01 |
| Qwen3-VL-4B | 35.93 | 40.96 | 40.08 | 39.34 | 42.97 | 43.23 |
| InternVL2-8B | 36.17 | 38.09 | 36.63 | 37.90 | 38.35 | 39.12 |
| LLaVA-v1.5-7B | 32.30 | 34.83 | 31.05 | 35.10 | 37.06 | 40.60 |
| Average across 17 models | 35.84 | 38.10 | 38.90 | 38.94 | 40.79 | 40.95 |

#### 3.2 Task-wise accuracy

The table reports accuracy (%) on each task for the same four models. Appendix E gives the full results for all 17 models. [Main results and Appendix E](https://arxiv.org/pdf/2604.08884v3)

---

<a name="human-baseline"></a>

### 4. Human Baseline

**Early supplementary experiment.** Domain experts answered using only the indicated inputs, without analytical software. The scores below are retained from the earlier README.

| Evaluator | PCA Image | Report |
|---|---:|---:|
| Domain experts (without analytical software) | 26.57 | 31.12 |

---

<a name="qa-quality-control"></a>

### 5. QA Quality Control Statistics

Domain experts verified the MLLM-generated multiple-choice candidates against spectral and spatial evidence. The final benchmark retains 5,535 verified MLLM-assisted questions and 13,802 rule-generated questions. [Benchmark construction and Appendix B](https://arxiv.org/pdf/2604.08884v3)

#### 5.1 Overall filtering statistics

| Stage | Count |
|:---|---:|
| MLLM-generated multiple-choice candidates reviewed | 6,980 |
| Rejected candidates | 1,445 (20.70%) |
| Retained MLLM-assisted multiple-choice questions | 5,535 |
| Rule-generated multiple-choice questions | 13,802 |
| **Total benchmark questions** | **19,337** |

#### 5.2 Rejection breakdown

| Error Category | Count | Ratio | Typical causes |
|---|---:|---:|---|
| Hallucination | 502 | 34.7% | Fabricated percentages, unverified pixel counts |
| Trivial | 478 | 33.1% | Lacked evaluation depth (e.g., answers ≤ 3 words) |
| Format issues | 414 | 28.7% | Structured key-values, comparative single-image format, etc. |
| Other | 51 | 3.5% | Miscellaneous phrasing or number errors |

---

<a name="open-ended-evaluation"></a>

### 6. Open-ended Evaluation

**Early supplementary experiment.** This analysis used 873 open-ended QA pairs. BGE-M3 and BGE-Reranker-v2-m3 scored semantic alignment with the reference answers. The reranker gave a wider spread of scores in this experiment. The final benchmark evaluator uses the multiple-choice scoring protocol described above.

| Model | Modality | BGE-M3 (Avg) | Reranker (Avg) | Reranker >= 0.5 |
|---|---|---:|---:|---:|
| InternVL3-14B | Image | 0.827 | 0.508 | 52.92% |
| InternVL3-14B | Report | 0.809 | 0.417 | 40.89% |
| LLaVA-13B | Image | 0.843 | 0.474 | 50.06% |
| LLaVA-13B | Report | 0.837 | 0.453 | 45.82% |

---

## 📜 Citation

If you use HM-Bench in your research, please cite **Beyond RGB: Benchmarking and Enhancing MLLMs for Hyperspectral Image Understanding via Training-Free Reasoning Framework**. [Paper and citation details](https://arxiv.org/abs/2604.08884v3)

## 📧 Contact

For questions or feedback, open an issue in the repository.
