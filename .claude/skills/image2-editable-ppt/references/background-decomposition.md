# Background Decomposition

## Clean Plate Prompt

Use the approved full-slide image as the edit target:

```text
Create a clean no-text background plate for this slide.
Preserve only the lighting, white or colored wash, complex texture, photo, map,
scientific illustration, product render, and subtle decorative atmosphere.
Remove every title, subtitle, label, number, page marker, logo, card, table,
chart mark, icon, divider, axis, node, arrow, connector, timeline, and shadow
that belongs to a foreground content object.
Leave clean negative space where editable PowerPoint objects will be rebuilt.
Do not invent replacement cards or shifted empty panels.
No readable text, pseudo-text, watermark, or slide UI.
Keep the same 16:9 framing and overall background color balance.
```

## Inspection Gate

View the plate beside the approved slide at full size. Reject it when any of these remain:

- Empty or shifted cards.
- Connector paths, arrowheads, nodes, axes, or chart bars.
- Card-specific shadows or borders.
- Icon silhouettes, text fragments, or pseudo-text.
- Changed decorative framing that moves foreground alignment anchors.

If repeated image edits continue to shift the composition, select the least-drift plate and cover only the contaminated foreground region with editable cleanup masks. Match each mask fill to the local plate color or a sampled patch. Rebuild all covered foreground objects after the mask.
