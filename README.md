# AI Computer Vision

Small Python examples for working with vision and media models through Azure
OpenAI / Microsoft Foundry.

## Requirements

- Python 3.10 or later
- An Azure OpenAI / Foundry resource with the required model deployments
- An API key for that resource

## Setup

Create and activate a virtual environment, then install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`.

Copy the example file and replace the placeholders with your resource details:

```bash
cp .env.example .env
```

The examples load configuration from `.env` when they start. The local `.env`
file is ignored by Git; `.env.example` contains placeholders and is safe to
commit.

The `.env` settings are:

```dotenv
FOUNDRY_KEY=replace-with-your-api-key
ENDPOINT=https://your-resource.openai.azure.com/openai/v1
MODEL_NAME=your-model-deployment
VIDEO_MODEL=sora-2
```

`ENDPOINT` may be the resource URL or the resource URL ending in
`/openai/v1`. `FOUNDRY_KEY` can alternatively be named
`AZURE_OPENAI_API_KEY`; `ENDPOINT` can alternatively be named
`AZURE_OPENAI_ENDPOINT`. Keep real keys out of source control.

## Generate a video

`video_generation.py` submits a Sora video job, polls until it completes, and
downloads the MP4:

```bash
python video_generation.py
```

By default, it uses the raindrops prompt, `sora-2`, 1280x720, 8 seconds, and
saves the result as `output.mp4`. Customize a run with:

```bash
python video_generation.py \
  --prompt "A small sailboat crossing a calm lake at sunrise." \
  --output sunrise.mp4 \
  --model sora-2 \
  --size 1280x720 \
  --seconds 8 \
  --poll-interval 10 \
  --timeout 600
```

Run `python video_generation.py --help` to see all options. Video generation
requires an available Sora deployment; generation time and supported settings
depend on the deployment.

## Other examples

- `multimodal.py` sends a text question and an image URL to a configured model.
- `image_generation.py` contains an image-generation example and is still
  experimental.
