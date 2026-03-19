"""Human-friendly CLI for Zotero Librarian."""

# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false, reportUnknownMemberType=false, reportUnknownParameterType=false

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any, Literal

from cyclopts import App
from pydantic import validate_call

from .client import get_zotero

app = App(name="zotero-lib", help="Zotero library management CLI")


def _print(data: Any) -> None:
    print(json.dumps(data, indent=2, default=str, ensure_ascii=False))


def _zot():
    return get_zotero()


def _ns(**kwargs: Any) -> SimpleNamespace:
    return SimpleNamespace(**kwargs)


def cmd_count(_args: SimpleNamespace) -> None:
    from .client import count_items

    print(count_items(_zot()))


def cmd_stats(args: SimpleNamespace) -> None:
    from .stats import (
        attachment_summary,
        items_per_type,
        items_per_year,
        library_summary,
        pdf_status,
        tag_cloud,
    )

    zot = _zot()
    if args.action == "summary":
        _print(library_summary(zot))
    elif args.action == "types":
        _print(items_per_type(zot))
    elif args.action == "years":
        _print(items_per_year(zot))
    elif args.action == "tags":
        _print(tag_cloud(zot))
    elif args.action == "attachments":
        _print(attachment_summary(zot))
    elif args.action == "pdf-status":
        _print(pdf_status(zot))


def cmd_search(args: SimpleNamespace) -> None:
    from .duplicates import duplicate_dois, duplicate_titles, find_fuzzy_duplicates_by_title
    from .query import (
        find_notes,
        get_item_by_doi,
        items_not_in_collection,
        items_without_pdf,
        items_without_tags,
        search_by_author,
        search_by_title,
        search_by_year,
    )
    from .validation import items_with_invalid_doi

    zot = _zot()
    if args.action == "by-title":
        _print(search_by_title(zot, args.query))
    elif args.action == "by-author":
        _print(search_by_author(zot, args.query))
    elif args.action == "by-year":
        _print(search_by_year(zot, int(args.query)))
    elif args.action == "by-doi":
        _print(get_item_by_doi(zot, args.query))
    elif args.action == "without-pdf":
        _print(items_without_pdf(zot))
    elif args.action == "without-tags":
        _print(list(items_without_tags(zot)))
    elif args.action == "not-in-collection":
        _print(list(items_not_in_collection(zot)))
    elif args.action == "duplicate-dois":
        _print(duplicate_dois(zot))
    elif args.action == "duplicate-titles":
        _print(duplicate_titles(zot))
    elif args.action == "fuzzy-duplicate-titles":
        threshold = int(args.query) if args.query else 85
        _print(find_fuzzy_duplicates_by_title(zot, threshold=threshold))
    elif args.action == "invalid-dois":
        _print(list(items_with_invalid_doi(zot)))
    elif args.action == "notes":
        _print(find_notes(zot))


def cmd_get(args: SimpleNamespace) -> None:
    from .query import get_item

    _print(get_item(_zot(), args.key))


def cmd_children(args: SimpleNamespace) -> None:
    from .query import get_children

    _print(get_children(_zot(), args.key))


def cmd_collections(args: SimpleNamespace) -> None:
    from .collections import (
        create_collection,
        delete_collection,
        move_collection,
        rename_collection,
    )
    from .items import add_item_to_collection, move_item_to_collection
    from .query import get_collections

    zot = _zot()
    if args.action == "list":
        _print(get_collections(zot))
    elif args.action == "create":
        _print(create_collection(zot, args.name, args.parent))
    elif args.action == "delete":
        _print(delete_collection(zot, args.key))
    elif args.action == "rename":
        _print(rename_collection(zot, args.key, args.name))
    elif args.action == "move-item":
        _print(move_item_to_collection(zot, args.item_key, args.collection_key))
    elif args.action == "add-item":
        _print(add_item_to_collection(zot, args.item_key, args.collection_key))
    elif args.action == "move":
        _print(move_collection(zot, args.key, args.parent))


def cmd_tags(args: SimpleNamespace) -> None:
    from .items import add_tags_to_item, remove_tags_from_item
    from .query import all_tags
    from .tags import delete_tag, delete_unused_tags, get_unused_tags, merge_tags, rename_tag

    zot = _zot()
    if args.action == "list":
        _print(all_tags(zot))
    elif args.action == "add":
        _print(add_tags_to_item(zot, args.item_key, args.tags.split(",")))
    elif args.action == "remove":
        _print(remove_tags_from_item(zot, args.item_key, args.tags.split(",")))
    elif args.action == "rename":
        _print(rename_tag(zot, args.old_name, args.new_name))
    elif args.action == "merge":
        _print(merge_tags(zot, args.sources.split(","), args.target))
    elif args.action == "delete":
        _print(delete_tag(zot, args.tag_name))
    elif args.action == "unused":
        _print(get_unused_tags(zot))
    elif args.action == "delete-unused":
        _print(delete_unused_tags(zot))


def cmd_import(args: SimpleNamespace) -> None:
    from .import_ import import_by_arxiv, import_by_doi, import_by_isbn, import_by_pmid

    zot = _zot()
    if args.action == "doi":
        _print(import_by_doi(zot, args.identifier))
    elif args.action == "isbn":
        _print(import_by_isbn(zot, args.identifier))
    elif args.action == "pmid":
        _print(import_by_pmid(zot, args.identifier))
    elif args.action == "arxiv":
        _print(import_by_arxiv(zot, args.identifier))


def cmd_batch_add(args: SimpleNamespace) -> None:
    from .enrichment import batch_add_identifiers

    with open(args.file, encoding="utf-8") as handle:
        identifiers = [
            line.strip() for line in handle if line.strip() and not line.lstrip().startswith("#")
        ]

    _print(
        batch_add_identifiers(
            _zot(),
            identifiers=identifiers,
            id_type=args.id_type,
            collection=args.collection,
            tags=args.tags,
            force=args.force,
        )
    )


def cmd_export(args: SimpleNamespace) -> None:
    from .export import (
        export_collection,
        export_to_bibtex,
        export_to_csljson,
        export_to_csv,
        export_to_json,
        export_to_ris,
    )

    zot = _zot()
    filepath = args.output
    if args.collection and args.action in {"json", "csv", "bibtex"}:
        result = export_collection(
            zot,
            args.collection,
            filepath=filepath,
            output_format=args.action,
        )
    elif args.action == "json":
        result = export_to_json(zot, filepath=filepath)
    elif args.action == "bibtex":
        result = export_to_bibtex(zot, filepath=filepath)
    elif args.action == "csv":
        result = export_to_csv(zot, filepath=filepath)
    elif args.action == "ris":
        result = export_to_ris(zot, collection_key=args.collection, filepath=filepath)
    elif args.action == "csljson":
        result = export_to_csljson(zot, collection_key=args.collection, filepath=filepath)
    else:
        raise ValueError(f"Unknown export action: {args.action}")

    if result:
        print(result)


def cmd_update(args: SimpleNamespace) -> None:
    from .items import update_item_fields

    _print(update_item_fields(_zot(), args.key, json.loads(args.fields_json)))


def cmd_delete(args: SimpleNamespace) -> None:
    from .batch import batch_delete_items
    from .items import delete_item

    zot = _zot()
    if len(args.keys) == 1:
        _print(delete_item(zot, args.keys[0]))
    else:
        _print(batch_delete_items(zot, args.keys))


def cmd_check_pdfs(args: SimpleNamespace) -> None:
    from .enrichment import check_pdfs

    _print(check_pdfs(_zot(), collection=args.collection))


def cmd_crossref(args: SimpleNamespace) -> None:
    from .enrichment import crossref_citations

    with open(args.file, encoding="utf-8") as handle:
        _print(crossref_citations(_zot(), handle.read(), collection=args.collection))


def cmd_find_dois(args: SimpleNamespace) -> None:
    from .enrichment import find_missing_dois

    _print(
        find_missing_dois(
            _zot(),
            apply=args.apply,
            limit=args.limit,
            collection=args.collection,
        )
    )


def cmd_fetch_pdfs(args: SimpleNamespace) -> None:
    from .enrichment import fetch_pdfs

    sources = [entry.strip() for entry in args.sources.split(",")] if args.sources else None
    _print(
        fetch_pdfs(
            _zot(),
            dry_run=args.dry_run,
            limit=args.limit,
            collection=args.collection,
            download_dir=args.download_dir,
            upload=args.upload,
            sources=sources,
        )
    )


def cmd_cleanup(args: SimpleNamespace) -> None:
    from .cleanup import clean_missing_pdfs, delete_all_notes, delete_snapshots

    zot = _zot()
    dry_run = not args.apply
    if args.action == "snapshots":
        _print(delete_snapshots(zot, dry_run=dry_run))
    elif args.action == "notes":
        _print(delete_all_notes(zot, dry_run=dry_run))
    elif args.action == "missing-pdfs":
        _print(clean_missing_pdfs(zot, dry_run=dry_run, storage_root=args.storage_root))


def cmd_rename_pdfs(args: SimpleNamespace) -> None:
    from .attachments import rename_pdf_attachments

    _print(
        rename_pdf_attachments(
            _zot(),
            dry_run=not args.apply,
            collection_key=args.collection,
        )
    )


def cmd_extract_text(args: SimpleNamespace) -> None:
    from .attachments import extract_and_attach_text

    _print(extract_and_attach_text(_zot(), args.item_key))


def cmd_update_dois(args: SimpleNamespace) -> None:
    from .enrichment import update_missing_dois

    _print(
        update_missing_dois(
            _zot(),
            apply=args.apply,
            limit=args.limit,
        )
    )


def cmd_sync(args: SimpleNamespace) -> None:
    from .sync import get_last_sync, get_sync_status

    zot = _zot()
    if args.action == "status":
        _print(get_sync_status(zot))
    elif args.action == "last":
        _print(get_last_sync(zot))


def cmd_analysis(args: SimpleNamespace) -> None:
    from .analysis import generate_toc_note

    if args.action == "toc-note":
        _print(
            generate_toc_note(
                _zot(),
                args.key,
                model=args.model,
                force=args.force,
                dry_run=args.dry_run,
            )
        )


@app.command
@validate_call
def count() -> None:
    cmd_count(_ns())


@app.command
@validate_call
def stats(
    action: Literal["summary", "types", "years", "tags", "attachments", "pdf-status"],
) -> None:
    cmd_stats(_ns(action=action))


@app.command
@validate_call
def search(
    action: Literal[
        "by-title",
        "by-author",
        "by-year",
        "by-doi",
        "without-pdf",
        "without-tags",
        "not-in-collection",
        "duplicate-dois",
        "duplicate-titles",
        "fuzzy-duplicate-titles",
        "invalid-dois",
        "notes",
    ],
    query: str | None = None,
) -> None:
    cmd_search(_ns(action=action, query=query))


@app.command(name="get")
@validate_call
def get_item(key: str) -> None:
    cmd_get(_ns(key=key))


@app.command
@validate_call
def children(key: str) -> None:
    cmd_children(_ns(key=key))


@app.command
@validate_call
def update(key: str, fields_json: str) -> None:
    cmd_update(_ns(key=key, fields_json=fields_json))


@app.command
@validate_call
def delete(keys: list[str]) -> None:
    cmd_delete(_ns(keys=keys))


@app.command
@validate_call
def collections(
    action: Literal["list", "create", "delete", "rename", "move-item", "add-item", "move"],
    key: str | None = None,
    name: str | None = None,
    parent: str | None = None,
    item_key: str | None = None,
    collection_key: str | None = None,
) -> None:
    cmd_collections(
        _ns(
            action=action,
            key=key,
            name=name,
            parent=parent,
            item_key=item_key,
            collection_key=collection_key,
        )
    )


@app.command
@validate_call
def tags(
    action: Literal[
        "list", "add", "remove", "rename", "merge", "delete", "unused", "delete-unused"
    ],
    item_key: str | None = None,
    tags: str | None = None,
    old_name: str | None = None,
    new_name: str | None = None,
    sources: str | None = None,
    target: str | None = None,
    tag_name: str | None = None,
) -> None:
    cmd_tags(
        _ns(
            action=action,
            item_key=item_key,
            tags=tags,
            old_name=old_name,
            new_name=new_name,
            sources=sources,
            target=target,
            tag_name=tag_name,
        )
    )


@app.command(name="import")
@validate_call
def import_items(action: Literal["doi", "isbn", "pmid", "arxiv"], identifier: str) -> None:
    cmd_import(_ns(action=action, identifier=identifier))


@app.command(name="batch-add")
@validate_call
def batch_add(
    file: str,
    id_type: Literal["doi", "isbn", "pmid"] = "doi",
    collection: str | None = None,
    tags: str | None = None,
    force: bool = False,
) -> None:
    cmd_batch_add(_ns(file=file, id_type=id_type, collection=collection, tags=tags, force=force))


@app.command(name="export")
@validate_call
def export_items(
    action: Literal["json", "bibtex", "csv", "ris", "csljson"],
    collection: str | None = None,
    output: str | None = None,
) -> None:
    cmd_export(_ns(action=action, collection=collection, output=output))


@app.command(name="check-pdfs")
@validate_call
def check_pdfs(collection: str | None = None) -> None:
    cmd_check_pdfs(_ns(collection=collection))


@app.command
@validate_call
def crossref(file: str, collection: str | None = None) -> None:
    cmd_crossref(_ns(file=file, collection=collection))


@app.command(name="find-dois")
@validate_call
def find_dois(apply: bool = False, limit: int | None = None, collection: str | None = None) -> None:
    cmd_find_dois(_ns(apply=apply, limit=limit, collection=collection))


@app.command(name="fetch-pdfs")
@validate_call
def fetch_pdfs(
    dry_run: bool = False,
    limit: int | None = None,
    collection: str | None = None,
    download_dir: str | None = None,
    upload: bool = False,
    sources: str | None = None,
) -> None:
    cmd_fetch_pdfs(
        _ns(
            dry_run=dry_run,
            limit=limit,
            collection=collection,
            download_dir=download_dir,
            upload=upload,
            sources=sources,
        )
    )


@app.command
@validate_call
def cleanup(
    action: Literal["snapshots", "notes", "missing-pdfs"],
    apply: bool = False,
    storage_root: str | None = None,
) -> None:
    cmd_cleanup(_ns(action=action, apply=apply, storage_root=storage_root))


@app.command(name="rename-pdfs")
@validate_call
def rename_pdfs(apply: bool = False, collection: str | None = None) -> None:
    cmd_rename_pdfs(_ns(apply=apply, collection=collection))


@app.command(name="extract-text")
@validate_call
def extract_text(item_key: str) -> None:
    cmd_extract_text(_ns(item_key=item_key))


@app.command(name="update-dois")
@validate_call
def update_dois(apply: bool = False, limit: int | None = None) -> None:
    cmd_update_dois(_ns(apply=apply, limit=limit))


@app.command
@validate_call
def sync(action: Literal["status", "last"]) -> None:
    cmd_sync(_ns(action=action))


@app.command
@validate_call
def analysis(
    action: Literal["toc-note"],
    key: str,
    model: str | None = None,
    force: bool = False,
    dry_run: bool = False,
) -> None:
    cmd_analysis(_ns(action=action, key=key, model=model, force=force, dry_run=dry_run))


def main() -> None:
    app()


if __name__ == "__main__":
    main()
