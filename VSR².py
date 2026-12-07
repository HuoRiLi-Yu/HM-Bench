"""Prompt, image encoding and inference for the full VSR² setting."""

import base64
import io
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen


SYSTEM_PROMPT = (
    "You are a hyperspectral remote sensing analysis assistant. "
    "Follow the task instructions precisely. "
    "Output only the required answer format without extra text."
)
REPORT_CHAR_LIMIT = 3000
OPTION_TOKEN = re.compile(r"(?<![A-Za-z0-9])[A-Za-z](?![A-Za-z0-9])")


def build_prompt(question, options, report, num_rgb, num_pca, num_reports):
    """Use the evidence order and output constraints from the full VSR² run."""
    labels = sorted(options)
    option_lines = "\n".join(f"{key}. {options[key]}" for key in labels)
    option_labels = ", ".join(labels)
    total_images = num_rgb + num_pca
    image_tags = "<image>\n" * total_images
    return (
        "You are an expert in hyperspectral remote sensing analysis. "
        f"You are provided with {total_images} images and {num_reports} spectral analysis report(s).\n\n"
        "EVIDENCE PRIORITY RULE:\n"
        f"- The FIRST {num_rgb} image(s) are pseudo-color RGB representations and serve as the PRIMARY evidence. "
        "Base your initial judgment entirely on spatial patterns, colors, and textures from these RGB images.\n"
        f"- The SUBSEQUENT {num_pca} image(s) are PCA-enhanced versions highlighting spectral variance. "
        "Use them ONLY when the RGB images are ambiguous or insufficient to distinguish between options.\n"
        "- The spectral report(s) contain quantitative measurements. "
        "Consult them ONLY as a last resort when visual evidence from both RGB and PCA cannot resolve the answer.\n\n"
        "ANALYSIS GUIDELINES:\n"
        "- Start with RGB → only escalate to PCA → only escalate to Report if needed.\n"
        "- Do NOT let the report override clear visual evidence from the RGB image.\n\n\n"
        f"{image_tags}"
        f"Spectral Report Content:\n{report}\n\n"
        f"Question:\n{question}\n\n"
        f"Options:\n{option_lines}\n\n"
        f"You MUST choose your answer ONLY from the available options: {{{option_labels}}}.\n"
        "Output exactly ONE uppercase letter corresponding to your chosen option.\n"
        "Do NOT provide any explanation, reasoning, or additional text.\n"
        "Your entire response must be a single character.\n\n"
        "Answer:"
    )


def parse_answer(text, options):
    """Return the first standalone option letter allowed for this question."""
    for match in OPTION_TOKEN.finditer(text or ""):
        label = match[0].upper()
        if label in options:
            return label
    return None


def encode_image(path: Path):
    """Keep original PNG bytes up to 1.5 MiB, then apply the evaluation resize."""
    if path.stat().st_size <= 1536 * 1024:
        data = path.read_bytes()
        mime = "image/png"
    else:
        from PIL import Image

        with Image.open(path) as original:
            image = original
            if image.mode != "RGB":
                image = Image.new("RGB", original.size, (255, 255, 255))
                mask = original.getchannel("A") if original.mode == "RGBA" else None
                image.paste(original, mask=mask)
            image.thumbnail((1536, 1536), Image.Resampling.LANCZOS)

            quality = 90
            while True:
                with io.BytesIO() as buffer:
                    image.save(buffer, format="JPEG", quality=quality, optimize=True)
                    data = buffer.getvalue()
                if len(data) <= 1024 * 1024 or quality <= 70:
                    break
                quality -= 10
        mime = "image/jpeg"

    return {
        "type": "image_url",
        "image_url": {"url": f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"},
    }


def build_request(endpoint, api_key, model, image_paths, prompt, temperature, max_tokens):
    content = [encode_image(path) for path in image_paths]
    content.append({"type": "text", "text": f"{SYSTEM_PROMPT}\n\n{prompt}"})
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": max_tokens,
    }
    if temperature is not None:
        payload["temperature"] = temperature
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    return Request(endpoint, data=json.dumps(payload).encode("utf-8"), headers=headers)


def infer(request, timeout):
    with urlopen(request, timeout=timeout) as response:
        result = json.load(response)
    text = result["choices"][0]["message"]["content"]
    if text is not None and not isinstance(text, str):
        raise ValueError("Expected a string in message.content.")
    return (text or "").strip()
