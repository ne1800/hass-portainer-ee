import json
import re
import subprocess
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .errors import PortainerToolError
from .release import DIGEST_PATTERN
from .versions import Version

RELEASE_NAME_PATTERN = re.compile(
    r"Release "
    r"(?P<version>(?:0|[1-9][0-9]{0,8})\."
    r"(?:0|[1-9][0-9]{0,8})\."
    r"(?:0|[1-9][0-9]{0,8})) "
    r"(?P<channel>STS|LTS)"
)
IMAGE_TAG_PATTERN = re.compile(
    r"(?P<version>(?:0|[1-9][0-9]{0,8})\."
    r"(?:0|[1-9][0-9]{0,8})\."
    r"(?:0|[1-9][0-9]{0,8}))-alpine"
)
SERVER_REPOSITORY = "portainer/portainer-ee"


@dataclass(frozen=True, order=True)
class ReleaseCandidate:
    version: Version
    channel: str


def parse_release_records(records: object) -> list[ReleaseCandidate]:
    if not isinstance(records, list):
        raise PortainerToolError("release response is not an array")

    candidates: list[ReleaseCandidate] = []
    for record in records:
        if not isinstance(record, Mapping):
            raise PortainerToolError("release response contains an invalid record")
        tag_name = record.get("tag_name")
        name = record.get("name")
        draft = record.get("draft")
        prerelease = record.get("prerelease")
        if (
            not isinstance(tag_name, str)
            or not isinstance(name, str)
            or type(draft) is not bool
            or type(prerelease) is not bool
        ):
            raise PortainerToolError("release response contains an invalid record")
        if draft or prerelease:
            continue

        match = RELEASE_NAME_PATTERN.fullmatch(name)
        if match is None:
            continue
        version_text = match.group("version")
        if tag_name != version_text:
            raise PortainerToolError("release name and tag do not match")
        candidates.append(
            ReleaseCandidate(
                version=Version.parse(version_text, label="release version"),
                channel=match.group("channel"),
            )
        )

    seen_versions: set[Version] = set()
    for candidate in candidates:
        if candidate.version in seen_versions:
            raise PortainerToolError("release response contains a duplicate release")
        seen_versions.add(candidate.version)
    return sorted(candidates)


POLICY_KEYS = {"default_channel", "max_major"}


def parse_update_policy(value: object) -> str:
    if not isinstance(value, Mapping):
        raise PortainerToolError("update-policy.yaml must contain a mapping")
    unknown = sorted(str(key) for key in value if key not in POLICY_KEYS)
    if unknown:
        raise PortainerToolError(
            f"update-policy.yaml contains unknown keys: {', '.join(unknown)}"
        )
    default_channel = value.get("default_channel")
    if default_channel != "LTS":
        raise PortainerToolError("only LTS is allowed as the default channel")
    return default_channel


def parse_max_major(value: object) -> int:
    if not isinstance(value, Mapping):
        raise PortainerToolError("update-policy.yaml must contain a mapping")
    max_major = value.get("max_major")
    if isinstance(max_major, bool) or not isinstance(max_major, int) or max_major < 1:
        raise PortainerToolError(
            "update-policy.yaml does not contain a valid max_major"
        )
    return max_major


def select_update(
    current: Version,
    releases: list[ReleaseCandidate],
    max_major: int | None = None,
) -> tuple[ReleaseCandidate, str] | None:
    """Select the newest LTS release that is newer than the current version.

    A release on the current line is an LTS patch, a release on a later line
    moves to that LTS line. STS releases and releases above max_major are
    never selected.
    """
    candidates = [
        item
        for item in releases
        if item.channel == "LTS"
        and item.version > current
        and (max_major is None or item.version.major <= max_major)
    ]
    if not candidates:
        return None
    target = max(candidates, key=lambda item: item.version)
    if is_same_release_line(target.version, current):
        return target, "lts_patch"
    return target, "newer_lts"


def is_same_release_line(version: Version, other: Version) -> bool:
    return (version.major, version.minor) == (other.major, other.minor)


def parse_image_tags(tags: object) -> list[Version]:
    """Return the release versions of plain `<version>-alpine` image tags."""
    if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
        raise PortainerToolError("image tag list is invalid")
    versions: set[Version] = set()
    for tag in tags:
        match = IMAGE_TAG_PATTERN.fullmatch(tag)
        if match is not None:
            versions.add(
                Version.parse(match.group("version"), label="image tag version")
            )
    return sorted(versions)


def find_held_versions(
    current: Version,
    releases: list[ReleaseCandidate],
    tag_versions: list[Version],
    max_major: int,
) -> list[Version]:
    """Newer versions that exist upstream but exceed the allowed major."""
    candidates = {item.version for item in releases} | set(tag_versions)
    return sorted(
        version
        for version in candidates
        if version.major > max_major and version > current
    )


def build_update_result(
    target: ReleaseCandidate,
    reason: str,
    resolve_digest: Callable[[str], str],
) -> dict[str, bool | str]:
    target_version = str(target.version)
    server_image = f"portainer/portainer-ee:{target_version}-alpine"
    agent_image = f"portainer/agent:{target_version}-alpine"
    server_digest = resolve_digest(server_image)
    agent_digest = resolve_digest(agent_image)
    for image, digest in (
        (server_image, server_digest),
        (agent_image, agent_digest),
    ):
        if DIGEST_PATTERN.fullmatch(digest) is None:
            raise PortainerToolError(f"invalid manifest digest for {image}")

    return {
        "update_available": True,
        "target_version": target_version,
        "target_channel": target.channel,
        "reason": reason,
        "app_version": f"{target_version}.1",
        "server_digest": server_digest,
        "agent_digest": agent_digest,
        "release_url": (
            f"https://github.com/portainer/portainer/releases/tag/{target_version}"
        ),
    }


def load_json_file(path: Path, label: str) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise PortainerToolError(f"{label} could not be read") from error


def load_official_releases() -> object:
    command = [
        "gh",
        "api",
        "--method",
        "GET",
        "--header",
        "Accept: application/vnd.github+json",
        "--header",
        "X-GitHub-Api-Version: 2022-11-28",
        "--field",
        "per_page=100",
        "repos/portainer/portainer/releases",
    ]
    try:
        result = subprocess.run(command, check=False, capture_output=True, text=True)
    except OSError as error:
        raise PortainerToolError(
            "official Portainer releases could not be loaded"
        ) from error
    if result.returncode != 0:
        raise PortainerToolError("official Portainer releases could not be loaded")
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise PortainerToolError(
            "official Portainer releases returned invalid JSON"
        ) from error


def load_registry_tags(repository: str = SERVER_REPOSITORY) -> list[str]:
    try:
        result = subprocess.run(
            ["regctl", "tag", "ls", repository],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as error:
        raise PortainerToolError(
            f"image tags could not be listed: {repository}"
        ) from error
    if result.returncode != 0:
        raise PortainerToolError(f"image tags could not be listed: {repository}")
    return result.stdout.split()


def registry_digest(image: str) -> str:
    try:
        result = subprocess.run(
            ["regctl", "image", "digest", image],
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError as error:
        raise PortainerToolError(
            f"manifest digest could not be resolved: {image}"
        ) from error
    if result.returncode != 0:
        raise PortainerToolError(f"manifest digest could not be resolved: {image}")
    return result.stdout.strip()


def stub_digest_resolver(value: object) -> Callable[[str], str]:
    if not isinstance(value, Mapping):
        raise PortainerToolError("registry stub must contain a JSON object")

    def resolve(image: str) -> str:
        digest = value.get(image)
        if not isinstance(digest, str):
            raise PortainerToolError(
                f"registry stub does not contain a manifest for {image}"
            )
        return digest

    return resolve
