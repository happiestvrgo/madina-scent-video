# 3D Stylized Diorama Prompt Library (Mode B)

Use these exact visual anchors with the built-in `image-generator` subagent (Nano Banana) so every 3D matte-vinyl reel for **Madina Scent Perfume** stays consistent with [resources/diorama/](../resources/diorama/).

## Bundled Visual Reference Images

Always attach these as reference inputs when generating new scenes:
- `resources/diorama/ref_customer_opening.jpg` — exact customer mascot (navy baseball cap, mustard-yellow ribbed knit sweater, dark trousers, thick brows, matte-vinyl skin).
- `resources/diorama/ref_shop_easel.jpg` — exact boutique interior (vertical warm oak slats, glowing blurred amber bottle shelves, dark walnut counter, brass `MADINA SCENT` plaque with gold monogram, shopkeeper in cream shirt & dark espresso apron). Also serves as the base frame for `scripts/easel_warp.py` (`dst_quad` preset matches this image!).
- `resources/diorama/ref_counter_tester.jpg` — reusable Shot 3 (glowing `MADINA SCENT TESTER` bottle, white blotter strips, matte-black gold `TRAVEL SPRAY`, smiling shopkeeper).
- `resources/diorama/ref_duo_final.jpg` — reusable Shot 4 (both mascots smiling side by side, clean plaque and bottle — zero typos!).

## Master Style Block (prepend to every prompt)

```text
Vertical 9:16 stylized 3D miniature diorama still frame, Pixar-meets-vinyl-toy matte clay aesthetic,
warm cozy boutique lighting with rich shadows, golden amber rim light, shallow depth of field creamy bokeh,
tactile wood, matte plastic, and glass textures. Leave top 12% clean for pill badge and bottom 22%
dark and uncluttered for subtitles. NO subtitles, NO floating UI captions, NO watermarks.
```

## Shot 1: Always Create a UNIQUE Opening Scene

Never reuse another video's opening shot. Examples:
- **Rubbing wrists mistake:** customer frowning rubbing wrists together in sunlit bedroom doorway while golden-orange vapor escapes.
- **Morning spray routine:** customer spraying perfume in front of warm vanity mirror.
- **Noon fade confusion:** customer sniffing wrist beside round wall clock reading `12:00`, tiny blue sweat drop.
- **Online blind-buy fail:** customer unboxing cardboard parcel on desk, wrinkling nose at greenish-gray odor cloud.
- **Choosing from 4 scent families:** customer tapping chin puzzled at 4 colored miniature bottles (sky-blue, blush-pink, golden-amber, espresso-brown).
- **EDP vs Extrait comparison:** customer holding lighter amber `EDP` bottle and darker amber `EXTRAIT` bottle side by side.

## Shot 2: Educational Shopkeeper Easel (Preferred Method)

For crisp, typo-free Indonesian text on the wooden easel card:
1. Draw a clean `600x720` infographic card using Python Pillow (warm cream `#F9F4E8` background, bold sans-serif headers, vector icons, **never** invent prices/percentages).
2. Warp it onto `resources/diorama/ref_shop_easel.jpg` using:
   ```bash
   python .agents/skills/madina-scent-video/scripts/easel_warp.py \
     --bg .agents/skills/madina-scent-video/resources/diorama/ref_shop_easel.jpg \
     --card work/easel_card.png \
     --out work/shot2_easel.jpg
   ```

## Shot 3 & Shot 4

- Reuse `ref_counter_tester.jpg` for Shot 3 (talking about testing before buying / travel spray).
- Reuse `ref_duo_final.jpg` for Shot 4 (closing question + CTA badge switch `"TULIS JAWABANMU DI BAWAH"`).
- Always visually inspect any newly generated image with `read_file` to catch spelling hallucinations (e.g., `MADINA SEENY`) before rendering.
