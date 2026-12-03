import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv


DEFAULT_PROMPT = "A cinematic close-up of raindrops sliding down a neon-lit window at night."


def request_json(url: str, api_key: str, method: str = "GET", data: bytes | None = None) -> dict[str, Any]:
    request = Request(
        url,
        data=data,
        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
        },
        method=method,
    )
    try:
        with urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {error.code} from Foundry: {details}") from error
    except URLError as error:
        raise RuntimeError(f"Could not connect to Foundry: {error.reason}") from error
    except json.JSONDecodeError as error:
        raise RuntimeError("Foundry returned an invalid JSON response.") from error

    if not isinstance(result, dict):
        raise RuntimeError("Foundry returned an unexpected response.")
    return result


def download_video(url: str, api_key: str, output_path: Path) -> None:
    request = Request(url, headers={"api-key": api_key})
    temporary_path = output_path.with_name(f"{output_path.name}.part")
    try:
        with urlopen(request, timeout=60) as response, temporary_path.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
        temporary_path.replace(output_path)
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        temporary_path.unlink(missing_ok=True)
        raise RuntimeError(f"HTTP {error.code} while downloading the video: {details}") from error
    except URLError as error:
        temporary_path.unlink(missing_ok=True)
        raise RuntimeError(f"Could not download the video: {error.reason}") from error
    except OSError:
        temporary_path.unlink(missing_ok=True)
        raise


def create_video(
    endpoint: str,
    api_key: str,
    prompt: str,
    output_path: Path,
    model: str,
    size: str,
    seconds: str,
    poll_interval: float,
    timeout: float,
) -> None:
    base_url = endpoint.rstrip("/")
    if base_url.endswith("/openai/v1"):
        videos_url = f"{base_url}/videos"
    else:
        videos_url = f"{base_url}/openai/v1/videos"

    job = request_json(
        videos_url,
        api_key,
        method="POST",
        data=json.dumps(
            {
                "model": model,
                "prompt": prompt,
                "size": size,
                "seconds": seconds,
            }
        ).encode("utf-8"),
    )
    video_id = job.get("id")
    if not isinstance(video_id, str) or not video_id:
        raise RuntimeError("Foundry did not return a video job ID.")

    deadline = time.monotonic() + timeout
    while True:
        job = request_json(f"{videos_url}/{video_id}", api_key)
        status = job.get("status")
        print(f"Video job {video_id}: {status or 'unknown'}")

        if status == "completed":
            download_video(
                f"{videos_url}/{video_id}/content?variant=video",
                api_key,
                output_path,
            )
            print(f"Saved video to {output_path}")
            return
        if status == "failed":
            raise RuntimeError(f"Video generation failed: {job.get('error', 'No error details returned.')}")
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Video job {video_id} did not complete within {timeout:g} seconds.")

        time.sleep(min(poll_interval, max(0, deadline - time.monotonic())))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate and download a video using the Foundry REST API.")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="Prompt describing the video to generate.")
    parser.add_argument("--output", type=Path, default=Path("output.mp4"), help="Path for the downloaded MP4.")
    parser.add_argument("--model", default=os.getenv("VIDEO_MODEL", "sora-2"), help="Video model deployment.")
    parser.add_argument("--size", default="1280x720", help="Output video dimensions.")
    parser.add_argument("--seconds", default="8", help="Video duration in seconds.")
    parser.add_argument("--poll-interval", type=float, default=10, help="Seconds between status checks.")
    parser.add_argument("--timeout", type=float, default=600, help="Maximum seconds to wait for generation.")
    args = parser.parse_args()

    if args.poll_interval <= 0:
        parser.error("--poll-interval must be greater than zero.")
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero.")
    return args


def main() -> int:
    load_dotenv()
    args = parse_args()
    endpoint = os.getenv("ENDPOINT") or os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("FOUNDRY_KEY") or os.getenv("AZURE_OPENAI_API_KEY")

    if not endpoint:
        print("Set ENDPOINT or AZURE_OPENAI_ENDPOINT to your Azure OpenAI resource URL.", file=sys.stderr)
        return 2
    if not api_key:
        print("Set FOUNDRY_KEY or AZURE_OPENAI_API_KEY to your API key.", file=sys.stderr)
        return 2

    try:
        create_video(
            endpoint=endpoint,
            api_key=api_key,
            prompt=args.prompt,
            output_path=args.output,
            model=args.model,
            size=args.size,
            seconds=args.seconds,
            poll_interval=args.poll_interval,
            timeout=args.timeout,
        )
    except (RuntimeError, TimeoutError, OSError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())