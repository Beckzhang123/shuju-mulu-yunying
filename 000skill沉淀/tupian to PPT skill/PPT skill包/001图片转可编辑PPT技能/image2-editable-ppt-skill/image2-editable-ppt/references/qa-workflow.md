# Visual QA Workflow

## Required Passes

1. **Background pass**: compare the clean plate to the approved slide. Confirm that only atmosphere and complex background artwork remain.
2. **Structure pass**: compare foreground geometry. Look for duplicate cards, connector remnants, shifted panels, doubled shadows, and incorrect stacking.
3. **Typography pass**: inspect titles, banners, body copy, labels, chart values, notes, and page markers at full size.
4. **Asset pass**: inspect every extracted icon for sharpness, transparency, contamination, crop truncation, and placement.
5. **Rendering pass**: render the exported PPTX, run `slides_test.py`, and inspect all overlap/overflow findings.
6. **Difference pass**: inspect each reference/render/amplified-diff triptych and the highest-difference grid cells.
7. **Finality pass**: confirm the inspected render was produced after the last deck edit. Any later edit requires a new render and complete QA rerun.
8. **Delivery pass**: run `verify_delivery_gate.py`; its successful exit is required before completion.

## Acceptance Checklist

- No foreground structure is duplicated between the plate and editable layers.
- Connectors appear behind nodes and do not cross labels unintentionally.
- All intended one-line text remains on one line.
- Body text has visible left, right, and bottom margins inside its container.
- No clipped descenders, final lines, source notes, or page numbers.
- Repeated cards share consistent dimensions, padding, and baselines.
- Extracted icons have a longest edge of at least `384 px` and remain crisp at presentation size.
- No icon includes adjacent text, borders, arrows, or card shadows.
- `icon-assets/manifest.json` contains zero unresolved warnings. A warning is a rejection signal, not an informational pass.
- Generic icons that cannot be cropped cleanly are replaced by native geometry or a consistent vector set.
- The final font family exists locally and the rendered size, weight, and line height match the approved image closely.
- Connectors terminate at node boundaries, sit behind nodes, point in the intended direction, and do not cross labels.
- Every clean plate is readable and contains no duplicated foreground structure.
- Approved full-slide references are not embedded as slide backgrounds.
- All intended content is present and semantically important text remains editable.
- `slides_test.py` reports no page overflow.
- Every final full-size triptych has been manually inspected; a montage alone is not sufficient.
- All mandatory delivery files exist and `verify_delivery_gate.py` passes.

## Difference Metrics

`visual_qa.py` reports mean absolute error, RMSE, global SSIM, edge difference, and high-difference grid cells. These numbers prioritize inspection; they are not automatic pass/fail thresholds.

Common legitimate causes of pixel differences include font substitution, anti-aliasing, PowerPoint export rasterization, and image resampling. A visually obvious duplicate card or clipped label is a failure even when a metric looks favorable. A clean layout can still pass visual review when raw metrics are noisy.

A `high` review-priority result may not be ignored. Inspect its full-size triptych and hotspots, then either fix the visible issue or record the manual acceptance basis in `visual-qa/report.json`.

## Iteration Order

Fix problems in this order:

1. Source or plate mismatch.
2. Duplicate or shifted structure.
3. Major layout and stacking errors.
4. Text overflow and wrapping.
5. Icon quality and placement.
6. Fine spacing, color, and line-weight differences.

Re-render after every structural change. Do not judge the final deck only from the authoring canvas or a contact sheet.
