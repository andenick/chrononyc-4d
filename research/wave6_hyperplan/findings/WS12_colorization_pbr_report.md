# WS12 — Material-Guided Colorization, Weight License Audit & KTX2 PBR Pipeline

## 1. Pretrained Colorization Code & Weight License Audit (`RT-02`)
Under `ADR-009`, public Cloudflare R2 redistribution requires **both** clean source code **and** clean checkpoint weight provenance:

| Candidate | Code License | Checkpoint Weights & Training Corpus | R2 Firewall Verdict |
| :--- | :--- | :--- | :--- |
| **Masked `OKLab` / `CIE Lab` Statistical Transfer** (Reinhard/Welsh + Sanborn Masks) | Clean-room Python (`Apache-2.0` / `MIT`) | **Zero neural weights**; deterministic statistics over verified `C1/C2` NYC material swatches | **GREEN (Primary Pipeline)** |
| **`piddnad/DDColor`** (ICCV 2023) | `Apache-2.0` ([GitHub](https://github.com/piddnad/DDColor/blob/master/LICENSE)) | HF `piddnad/DDColor-models` (`ddcolor_paper.pth`) explicitly tagged `apache-2.0`, trained on ImageNet1K + ConvNeXt | **Conditional Green** (optional offline `a*b*` prior clamped to Sanborn masks) |
| **`jantic/DeOldify`** | `MIT` ([GitHub](https://github.com/jantic/DeOldify/blob/master/LICENSE)) | External `ColorizeArtistic_gen.pth` (`deepai.org`), ImageNet-trained, no standalone weight SPDX file | **AMBER** (exclude from public tile generation) |
| **`KIMGEONUNG/BigColor`** (ECCV 2022) | `MIT` ([GitHub](https://github.com/KIMGEONUNG/BigColor)) | Borrows `BigGAN` / `DGP` (`G_ema_256.pth`, `vgg16.pickle`) ImageNet1K weights | **AMBER** (exclude from public tile generation) |
| **`yyang181/ColorMNet`** | **`CC BY-NC-SA 4.0`** ([GitHub](https://github.com/yyang181/colormnet)) | Explicit **Non-Commercial** restriction on code & weights | **RED / HARD-BLOCKED** |

## 2. Mathematical Proof of Zero Hallucinated Geometry (`H10`)
Let an archival B&W aerial or street plate have linearized luminance $Y_{	ext{arch}}(x,y) \in [0,1]$, mapped to perceptual lightness $L_{	ext{arch}}^*(x,y)$ in `OKLab` (or `CIE Lab`). Our colorizer predicts or transfers **only** bounded chrominance $(\hat{a}^*(x,y), \hat{b}^*(x,y))$ inside semantic material polygons $M_k \in \{	ext{brick}, 	ext{brownstone}, 	ext{limestone}, 	ext{foliage}, 	ext{asphalt}, 	ext{water}\}$ derived from Sanborn construction color codes (`pink=brick`, `blue=stone`, `yellow=wood frame`, `gray=fireproof`) and NYC Parks footprints, then reconstructs:
$$	ext{OKLab}_{	ext{out}}(x,y) = ig(L_{	ext{arch}}^*(x,y),\; 	ext{clamp}(\hat{a}^*, a_{M_k,\min}, a_{M_k,\max}),\; 	ext{clamp}(\hat{b}^*, b_{M_k,\min}, b_{M_k,\max})ig)$$
Because $\Delta L^*(x,y) \equiv 0$ everywhere ($	ext{SSIM}(L_{	ext{out}}^*, L_{	ext{arch}}^*) = 1.000$), **no window, cornice, shadow edge, or roofline can be invented or erased**. Guided bilateral feathering (`2 px` radius) along polygon edges prevents green tree-canopy chroma from bleeding onto adjacent brick facades.

## 3. `C1`–`C4` Chromatic Provenance Scale & 12 Calibrated NYC PBR Swatches
Full machine-readable PBR values (`sRGB` hex bounded in dielectric `[50..243]`, Munsell ASTM D1535 ranges, dry/wet roughness, and metallic $F_0$) are cataloged in `research/wave6_hyperplan/catalogs/WS12_material_swatches.json`:
- **`C1` Direct Color**: 1996–2024 native color orthos, NARA `NAID 176392` Oct 5, 1977 Kodachromes, extant sampled Belleville brownstone (`#6E4E42`, roughness `0.88`), Indiana oolitic limestone (`#CFC8B8`, roughness `0.78`), gilded portal bronze (`#C59B43`, metallic `0.88`, roughness `0.32`), verdigris statuary bronze (`#4E6B5C`, metallic `0.65`), Belgian block granite (`#7D7F82`), Catskill bluestone (`#6E767C`), `HUD-3954` siding (`#D8D0C0`).
- **`C2` Documented Textual Spec**: LPC designation report & *Real Estate Record* material descriptions (Bronx buff/ironspot tapestry brick `#A9896B`, glazed cream terracotta `#DBD0BA` roughness `0.34`).
- **`C3` Sanborn-Conditioned `OKLab` Transfer**: `1924`/`1951` aerials & monochrome street views masked by Sanborn material codes.
- **`C4` Period Typological Prior**: Unrecorded rear/courtyard Hudson River common brick (`#8E4739`) and painted pressed-tin cornices (`#585A4B`).

## 4. Mandatory `KTX2` Basis Universal & Single-Texture `ORM` Packing
Each PBR material set comprises exactly **3** `KTX2` textures (`1024×1024` default / `2048×2048` desktop zoom):
1. `albedo.ktx2` (`ETC1S`, sRGB, `0.5 B/px` -> `0.67 MiB` @ `1K`, `2.67 MiB` @ `2K`),
2. `normal.ktx2` (`UASTC` + Zstd, linear, `1.0 B/px` -> `1.33 MiB` @ `1K`, `5.33 MiB` @ `2K`),
3. `orm.ktx2` (`UASTC` + Zstd, linear **`R=AmbientOcclusion, G=Roughness, B=Metalness`**, `1.33 MiB` @ `1K`, `5.33 MiB` @ `2K`).
Across all **12 sets**, `1K` consumes **`39.9 MiB` VRAM (`7.3 MB` R2)** and `2K` consumes **`159.6 MiB` VRAM (`26.4 MB` R2)** — versus **`766.1 MiB` VRAM** if shipped as `WebP`/`PNG`!
