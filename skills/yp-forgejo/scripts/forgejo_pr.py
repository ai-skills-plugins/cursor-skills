#!/usr/bin/env python3
"""Forgejo/Gitea PR helpers — skill replacement for yp-forgejo MCP tools."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
MAX_MEDIA_BYTES = 25 * 1024 * 1024
MAX_MEDIA_FILES = 10


class ForgejoError(RuntimeError):
    def __init__(self, message: str, status: int | None = None, body: Any = None):
        super().__init__(message)
        self.status = status
        self.body = body


def resolve_config() -> tuple[str, str]:
    """Return (base_url without trailing slash, token). Requires env vars."""
    raw_url = (os.environ.get("FORGEJO_URL") or "").strip()
    token = (os.environ.get("FORGEJO_TOKEN") or "").strip()
    if not raw_url or not token:
        raise SystemExit(
            "Missing FORGEJO_URL and/or FORGEJO_TOKEN. Set both in the environment."
        )
    return raw_url.rstrip("/"), token


def api_request(
    base: str,
    token: str,
    method: str,
    path: str,
    *,
    body: Any | None = None,
    accept: str = "application/json",
) -> Any:
    url = f"{base}/api/v1{path}"
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"token {token}",
            "Accept": accept,
            **({"Content-Type": "application/json"} if body is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode(errors="replace")
        try:
            parsed = json.loads(err_body) if err_body else None
        except json.JSONDecodeError:
            parsed = err_body
        raise ForgejoError(
            f"Forgejo {method} {path} failed: {exc.code} {exc.reason}",
            status=exc.code,
            body=parsed,
        ) from exc

    if not raw:
        return None
    if accept.startswith("text/"):
        return raw.decode()
    try:
        return json.loads(raw.decode())
    except json.JSONDecodeError:
        return raw.decode()


def upload_attachment(
    base: str,
    token: str,
    path: str,
    name: str,
    data: bytes,
    content_type: str,
) -> dict[str, Any]:
    boundary = f"----ypforgejo{os.urandom(8).hex()}"
    disposition = (
        f'Content-Disposition: form-data; name="attachment"; filename="{name}"'
    )
    parts = [
        f"--{boundary}".encode(),
        disposition.encode(),
        f"Content-Type: {content_type}".encode(),
        b"",
        data,
        f"--{boundary}--".encode(),
        b"",
    ]
    payload = b"\r\n".join(parts)
    qs = urllib.parse.urlencode({"name": name})
    url = f"{base}/api/v1{path}?{qs}"
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Authorization": f"token {token}",
            "Accept": "application/json",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode(errors="replace")
        raise ForgejoError(
            f"Forgejo POST {path} failed: {exc.code} {exc.reason}\n{err_body}",
            status=exc.code,
            body=err_body,
        ) from exc


def append_media_markdown(body: str | None, attachments: list[dict[str, Any]]) -> str:
    base = (body or "").rstrip()
    links = "\n".join(
        f"![{a['name']}]({a['browser_download_url']})" for a in attachments
    )
    if not links:
        return base
    if not base:
        return links
    return f"{base}\n\n{links}"


def load_media(paths: list[str]) -> list[tuple[str, bytes, str]]:
    if len(paths) > MAX_MEDIA_FILES:
        raise SystemExit(f"At most {MAX_MEDIA_FILES} media files allowed")
    out: list[tuple[str, bytes, str]] = []
    seen: set[str] = set()
    for p in paths:
        path = Path(p).expanduser().resolve()
        name = path.name
        ext = path.suffix.lower()
        if ext not in IMAGE_EXTS:
            raise SystemExit(f"Unsupported media type for {name}; use png/jpeg/gif/webp")
        key = name.lower()
        if key in seen:
            raise SystemExit(f"Duplicate media name {name}")
        seen.add(key)
        data = path.read_bytes()
        if not data:
            raise SystemExit(f"Media {name} is empty")
        if len(data) > MAX_MEDIA_BYTES:
            raise SystemExit(f"Media {name} exceeds 25 MiB")
        ctype = mimetypes.types_map.get(ext, "application/octet-stream")
        if ext == ".jpg":
            ctype = "image/jpeg"
        out.append((name, data, ctype))
    return out


def parse_owner_repo(remote_url: str) -> tuple[str, str]:
    url = remote_url.strip()
    # git@host:owner/repo.git
    m = re.match(r"^git@[^:]+:([^/]+)/([^/]+?)(?:\.git)?$", url)
    if m:
        return m.group(1), m.group(2)
    # ssh://git@host/owner/repo.git
    m = re.match(r"^ssh://[^/]+/([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if m:
        return m.group(1), m.group(2)
    # https://host/owner/repo.git
    m = re.match(r"^https?://[^/]+/([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if m:
        return m.group(1), m.group(2)
    raise SystemExit(f"Cannot parse owner/repo from remote URL: {remote_url}")


def git_remote_owner_repo(remote: str = "origin") -> tuple[str, str]:
    proc = subprocess.run(
        ["git", "remote", "get-url", remote],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise SystemExit(proc.stderr.strip() or f"git remote get-url {remote} failed")
    return parse_owner_repo(proc.stdout.strip())


def emit(obj: Any) -> None:
    if isinstance(obj, str):
        sys.stdout.write(obj if obj.endswith("\n") else obj + "\n")
    else:
        sys.stdout.write(json.dumps(obj, indent=2) + "\n")


def cmd_create(args: argparse.Namespace) -> None:
    base, token = resolve_config()
    owner, repo = args.owner, args.repo
    if args.from_git:
        owner, repo = git_remote_owner_repo(args.remote)
    payload: dict[str, Any] = {
        "title": args.title,
        "head": args.head,
        "base": args.base,
    }
    if args.body is not None:
        payload["body"] = args.body
    if args.draft:
        payload["draft"] = True
    if args.assignee:
        payload["assignees"] = args.assignee
    if args.label is not None:
        payload["labels"] = args.label
    if args.milestone is not None:
        payload["milestone"] = args.milestone

    pr = api_request(
        base,
        token,
        "POST",
        f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/pulls",
        body=payload,
    )
    attachments: list[dict[str, Any]] = []
    if args.media:
        for name, data, ctype in load_media(args.media):
            att = upload_attachment(
                base,
                token,
                f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/issues/{pr['number']}/assets",
                name,
                data,
                ctype,
            )
            attachments.append(att)
        body = append_media_markdown(args.body, attachments)
        pr = api_request(
            base,
            token,
            "PATCH",
            f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/pulls/{pr['number']}",
            body={"body": body},
        )
    result = {"pr": pr, "attachments": attachments} if attachments else pr
    emit(result)
    html = pr.get("html_url") or ""
    if html:
        sys.stderr.write(f"Created PR #{pr['number']}: {html}\n")


def cmd_update(args: argparse.Namespace) -> None:
    base, token = resolve_config()
    owner, repo = args.owner, args.repo
    if args.from_git:
        owner, repo = git_remote_owner_repo(args.remote)
    if (
        args.title is None
        and args.body is None
        and args.state is None
        and not args.media
    ):
        raise SystemExit("Provide at least one of --title, --body, --state, or --media")

    body = args.body
    attachments: list[dict[str, Any]] = []
    if args.media:
        if body is None:
            current = api_request(
                base,
                token,
                "GET",
                f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/pulls/{args.pr}",
            )
            body = current.get("body") or ""
        for name, data, ctype in load_media(args.media):
            att = upload_attachment(
                base,
                token,
                f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/issues/{args.pr}/assets",
                name,
                data,
                ctype,
            )
            attachments.append(att)
        body = append_media_markdown(body, attachments)

    patch: dict[str, Any] = {}
    if args.title is not None:
        patch["title"] = args.title
    if body is not None:
        patch["body"] = body
    if args.state is not None:
        patch["state"] = args.state

    pr = api_request(
        base,
        token,
        "PATCH",
        f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/pulls/{args.pr}",
        body=patch,
    )
    emit({"pr": pr, "attachments": attachments} if attachments else pr)


def cmd_comment(args: argparse.Namespace) -> None:
    base, token = resolve_config()
    owner, repo = args.owner, args.repo
    if args.from_git:
        owner, repo = git_remote_owner_repo(args.remote)
    comment = api_request(
        base,
        token,
        "POST",
        f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/issues/{args.pr}/comments",
        body={"body": args.body},
    )
    attachments: list[dict[str, Any]] = []
    if args.media:
        for name, data, ctype in load_media(args.media):
            att = upload_attachment(
                base,
                token,
                f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/issues/comments/{comment['id']}/assets",
                name,
                data,
                ctype,
            )
            attachments.append(att)
        updated = append_media_markdown(args.body, attachments)
        comment = api_request(
            base,
            token,
            "PATCH",
            f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/issues/comments/{comment['id']}",
            body={"body": updated},
        )
    emit({"comment": comment, "attachments": attachments} if attachments else comment)


def cmd_get(args: argparse.Namespace) -> None:
    base, token = resolve_config()
    owner, repo = args.owner, args.repo
    if args.from_git:
        owner, repo = git_remote_owner_repo(args.remote)
    pr = api_request(
        base,
        token,
        "GET",
        f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/pulls/{args.pr}",
    )
    emit(pr)


def cmd_comments(args: argparse.Namespace) -> None:
    base, token = resolve_config()
    owner, repo = args.owner, args.repo
    if args.from_git:
        owner, repo = git_remote_owner_repo(args.remote)
    comments = api_request(
        base,
        token,
        "GET",
        f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/issues/{args.pr}/comments",
    )
    emit(comments)


def cmd_diff(args: argparse.Namespace) -> None:
    base, token = resolve_config()
    owner, repo = args.owner, args.repo
    if args.from_git:
        owner, repo = git_remote_owner_repo(args.remote)
    diff = api_request(
        base,
        token,
        "GET",
        f"/repos/{urllib.parse.quote(owner)}/{urllib.parse.quote(repo)}/pulls/{args.pr}.diff",
        accept="text/plain",
    )
    emit(diff or f"PR #{args.pr} has no changes")


def add_repo_args(p: argparse.ArgumentParser, *, require_pr: bool = False) -> None:
    p.add_argument("--owner")
    p.add_argument("--repo")
    p.add_argument(
        "--from-git",
        action="store_true",
        help="Resolve owner/repo from git remote (default: origin)",
    )
    p.add_argument("--remote", default="origin")
    if require_pr:
        p.add_argument("--pr", type=int, required=True, help="Pull request number")


def require_owner_repo(args: argparse.Namespace) -> None:
    if args.from_git:
        return
    if not args.owner or not args.repo:
        raise SystemExit("Provide --owner and --repo, or pass --from-git")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    create = sub.add_parser("create", help="Create a pull request")
    add_repo_args(create)
    create.add_argument("--title", required=True)
    create.add_argument("--head", required=True, help="Source branch")
    create.add_argument("--base", required=True, help="Target branch")
    create.add_argument("--body")
    create.add_argument("--draft", action="store_true")
    create.add_argument("--assignee", action="append", default=[])
    create.add_argument("--label", type=int, action="append")
    create.add_argument("--milestone", type=int)
    create.add_argument("--media", action="append", default=[], help="Image path to attach")
    create.set_defaults(func=cmd_create)

    update = sub.add_parser("update", help="Update a pull request")
    add_repo_args(update, require_pr=True)
    update.add_argument("--title")
    update.add_argument("--body")
    update.add_argument("--state", choices=["open", "closed"])
    update.add_argument("--media", action="append", default=[])
    update.set_defaults(func=cmd_update)

    comment = sub.add_parser("comment", help="Comment on a pull request")
    add_repo_args(comment, require_pr=True)
    comment.add_argument("--body", required=True)
    comment.add_argument("--media", action="append", default=[])
    comment.set_defaults(func=cmd_comment)

    get_pr = sub.add_parser("get", help="Get pull request metadata")
    add_repo_args(get_pr, require_pr=True)
    get_pr.set_defaults(func=cmd_get)

    comments = sub.add_parser("comments", help="List PR conversation comments")
    add_repo_args(comments, require_pr=True)
    comments.set_defaults(func=cmd_comments)

    diff = sub.add_parser("diff", help="Get PR unified diff")
    add_repo_args(diff, require_pr=True)
    diff.set_defaults(func=cmd_diff)

    args = parser.parse_args()
    require_owner_repo(args)
    try:
        args.func(args)
    except ForgejoError as err:
        payload = err.body if isinstance(err.body, str) else json.dumps(err.body, indent=2)
        sys.stderr.write(f"{err}\n{payload}\n")
        raise SystemExit(1) from err


if __name__ == "__main__":
    main()
