# HM-Bench

HM-Bench evaluates multimodal models on hyperspectral remote sensing questions. This release includes the 19,337 multiple-choice questions across 13 tasks and an evaluator for the full VSR² setting with RGB images, PCA images, and spectral reports. [Paper and appendix](https://arxiv.org/abs/2604.08884v3)

## Get the data

Download or clone this repository, then download all four asset ZIP files from its GitHub Releases page. Extract each ZIP into the repository root so its `data/` directory merges with the existing `data/qa/` directory. The archives are independent and can be extracted in any order. The release's `SHA256SUMS.txt` lists the expected download checksums.

After extraction, the repository has this data layout.

~~~text
data/
├── qa/               # task_1/mcq_only.json through task_13/mcq_only.json
├── RGB/              # 2,178 RGB images
├── data_PCA_image/   # 2,178 PCA images
└── hsi_reports/      # 2,178 spectral reports
~~~

Each question has an `item_id` unique within its task, a `question`, letter-keyed `options`, and the reference `answer`. The three view fields are `rgb_path`, `pca_path`, and `report_path`. A view field can be a single path or an ordered list of paths for questions involving multiple observations. The evaluator preserves that order. QA files also retain the task and available taxonomy labels.

Run the data check before making model requests.

~~~sh
python evaluate.py --check-data
~~~

If the views are already stored elsewhere, `--data-root` takes the directory containing `RGB/`, `data_PCA_image/`, and `hsi_reports/`. Use `--rgb-root` to point directly to a separate RGB directory.

## Run VSR²

The evaluator uses Python 3.12 and Pillow for image processing.

~~~sh
python -m pip install -r requirements.txt
~~~

Use an OpenAI-compatible Chat Completions endpoint that accepts up to four images per request. This vLLM command starts a local endpoint for Qwen3-VL. [vLLM model guide](https://docs.vllm.ai/projects/recipes/en/stable/Qwen/Qwen3-VL.html)

~~~sh
vllm serve Qwen/Qwen3-VL-4B-Instruct --port 8000 --limit-mm-per-prompt '{"image": 4, "video": 0}'
~~~

If the endpoint requires authentication, set `OPENAI_API_KEY` in your shell environment. Set `--model` to the exact model ID served by your endpoint.

Run one question from each of tasks 1 and 11 to check the single-observation and change-detection paths.

~~~sh
python evaluate.py --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-VL-4B-Instruct --task 1 11 --limit 1 --output-dir runs/quickstart
~~~

Omit the task and limit arguments to run the full benchmark.

~~~sh
python evaluate.py --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-VL-4B-Instruct --output-dir runs/qwen3-vl-4b
~~~

Use a new output directory for each run. `--workers` increases concurrency when the endpoint can handle simultaneous requests. Defaults are temperature 0, 64 output tokens, a 120-second request timeout, and up to three attempts per item. Use `--omit-temperature` if the server requires its own default.

The evaluator sends the RGB images first, then the PCA images, then the text prompt with the spectral report. It joins reports in QA order and limits the combined report text to 3,000 characters. Each task writes a `task_N.jsonl` with raw model responses, extracted labels, reference answers, and correctness. `summary.json` reports per-task accuracy and overall accuracy as the number correct divided by the number of evaluated questions. The scorer uses the first valid standalone option letter. Outputs without a valid option count as incorrect. API failures are counted separately and cause a nonzero exit code at the end of the run.
