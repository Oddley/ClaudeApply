"""build: render resume (+ cover letter), fit to page limits, check keep-together, write outputs."""

import tempfile
from pathlib import Path
from urllib.parse import unquote

from claudeapply.core.assets import local_references, with_base_href
from claudeapply.core.layout import keep_together_blocks, output_plan, split_blocks, trailing_blank_pages, zoom_steps
from claudeapply.core.page_spec import inject_css
from claudeapply.shell import pdf
from claudeapply.shell.render import find_renderer
from claudeapply.shell.workspace import fail, load_config, me_dir, output_dir


def add_parser(sub):
    p = sub.add_parser("build", help="Render and assemble the final PDF(s) for one application.")
    p.add_argument("--resume", required=True, help="Resume draft HTML.")
    p.add_argument("--cover", default="", help="Cover letter draft HTML.")
    p.add_argument("--company", required=True)
    p.add_argument("--role", required=True, help="Short role name for the filename.")
    p.add_argument("--layout", choices=("merged", "separate"), help="Override config output.layout for this application.")
    p.add_argument("--no-cover", action="store_true", help="Explicitly build without a cover letter.")
    p.set_defaults(run=run)


def run(args):
    cfg = load_config()
    if cfg.cover_letter.required and not args.cover and not args.no_cover:
        fail("config says every application gets a cover letter. Pass --cover, or --no-cover to skip it deliberately.")
    renderer = find_renderer(cfg.render.browser)
    if renderer is None:
        fail("No PDF renderer found. Run: python -m claudeapply check-env")

    me = me_dir()
    docs = {"resume": (Path(args.resume), cfg.resume.max_pages, cfg.resume.margin, me / cfg.resume.theme)}
    if args.cover:
        docs["cover_letter"] = (Path(args.cover), cfg.cover_letter.max_pages, cfg.cover_letter.margin,
                                me / cfg.cover_letter.theme)

    with tempfile.TemporaryDirectory(prefix="claudeapply-build-") as tmp:
        rendered = {}
        for kind, (source, max_pages, margin, theme) in docs.items():
            rendered[kind] = _fit(renderer, cfg, kind, source, theme, max_pages, margin, Path(tmp))

        plan = output_plan(cfg.output.filename, cfg.user.file_prefix, args.company, args.role,
                           args.layout or cfg.output.layout, cfg.output.merged_order, bool(args.cover))
        out = output_dir()
        for item in plan:
            pdf.merge([rendered[p] for p in item.parts], out / item.name)
            print(f"Wrote {out / item.name}")
    print(f"Renderer: {renderer.name}")


def _fit(renderer, cfg, kind, source, theme, max_pages, margin, tmp):
    if not source.exists():
        fail(f"{kind} draft not found: {source}")
    markup = _with_assets(_with_theme(source.read_text(encoding="utf-8"), theme), kind)
    blocks = keep_together_blocks(markup, cfg.render.keep_together_class)
    out = tmp / f"{kind}.pdf"
    for zoom in zoom_steps(cfg.render.min_zoom):
        renderer.render(markup, out, cfg.render.page_size, margin, zoom, cfg.render.keep_together_class)
        texts = pdf.page_texts(out)
        blank = trailing_blank_pages(texts)
        pages = len(texts) - blank
        if pages <= max_pages:
            pdf.drop_last_pages(out, blank)
            _check_split(kind, texts[:pages], blocks)
            print(f"{kind}: {pages} page(s) at zoom {zoom}")
            return out
    fail(f"{kind} is {pages} page(s) even at min_zoom {cfg.render.min_zoom}; limit is {max_pages}. "
         "Trim the draft (preferred) or adjust [render] min_zoom / the page limit in me/config.toml.")


def _check_split(kind, texts, blocks):
    split = split_blocks(texts, blocks)
    if split:
        names = "; ".join(b.label for b in split)
        fail(f"{kind}: keep-together block(s) split across pages: {names}. "
             "Trim or reorder content, or disable [render.keep_together] in me/config.toml.")


def _with_theme(markup, theme_path):
    """Theme CSS is linked from the user's me/theme folder at render time, so
    drafts stay plain HTML and one theme edit restyles every document."""
    if not theme_path.exists():
        fail(f"Theme CSS not found: {theme_path}")
    return inject_css(markup, theme_path.read_text(encoding="utf-8"))


def _with_assets(markup, kind):
    """Relative image, font, and CSS references resolve against me/ (D5), so a draft copied from
    resumes/ to drafts/ keeps working. A missing file fails here, not as a silent blank in the PDF."""
    me = me_dir()
    missing = [ref for ref in local_references(markup) if not (me / unquote(ref)).is_file()]
    if missing:
        fail(f"{kind} references file(s) not found under {me}: {', '.join(missing)}. "
             "Paths are relative to your me/ folder; add the file there or fix the path.")
    return with_base_href(markup, me.as_uri() + "/")
