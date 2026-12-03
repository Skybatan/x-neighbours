#!/usr/bin/env python3
"""Render Neighbours Picture Day as its own Page.

The Page holds the house-framed picture and the thank-you link. It reuses the
report Page template, with a single thank-you block, so no new template is
needed. The picture goes on the Page the same way it does for a Period Report:
WriteCanvas, WriteCanvasAsset, then `report_page.py --picture-ratio`.
Nothing here posts.

  python3 picture_day_page.py --model report_week_page.json --out DIR \
      [--picture-asset asset:x_neighbours_week.png]
"""
import argparse
import json
import os

import report_page
import x_neighbours as xn

TITLE = xn.NEIGHBOURS_PICTURE_DAY
INTRO = "The house-framed picture of your top neighbours. Save it, then attach it in X."


def build_model(report_model, picture_asset=None):
    """Page model from a Period Report page model: its thank-you block, alone."""
    thanks = next(
        (block for block in report_model.get("blocks") or [] if block.get("kind") == "thanks"),
        None,
    )
    if thanks is None:
        return None
    thanks = dict(thanks, explainer=None)
    model = {
        "title": TITLE,
        "summary": report_model.get("summary") or "",
        "legend": None,
        "intro": INTRO,
        "headline": f"{TITLE} · {report_model.get('summary') or ''}".rstrip(" ·"),
        "blocks": [thanks],
    }
    if picture_asset:
        model = report_page.apply_overrides(model, picture_asset_name=picture_asset)
    return model


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fill the Neighbours Picture Day Page.")
    parser.add_argument("--model", required=True, help="report_<window>_page.json")
    parser.add_argument("--out", required=True)
    parser.add_argument("--picture-asset", help="asset: name; default is the one in the report model")
    args = parser.parse_args(argv)
    with open(args.model, encoding="utf-8") as fh:
        source = json.load(fh)
    model = build_model(source, args.picture_asset)
    if model is None:
        print(json.dumps({"send": False, "reason": "That report has no picture."}))
        return
    os.makedirs(args.out, exist_ok=True)
    canvas_path = os.path.join(args.out, "picture_day.canvas.tsx")
    model_path = os.path.join(args.out, "picture_day_page.json")
    report_page.write_page(model, canvas_path, model_path)
    picture = next((b.get("picture") for b in model["blocks"] if b.get("picture")), None)
    print(json.dumps({
        "send": True,
        "page_title": model["title"],
        "page_canvas": canvas_path,
        "page_model": model_path,
        "picture_asset": picture,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
