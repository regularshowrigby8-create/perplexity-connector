# Chapter 1 render outputs

These image files are the render outputs requested for Chapter 1. The set includes a comic-page study plus method-specific storyboard, prop, and finishing previews. One Rive runtime sample is explicitly **not** Chapter 1 artwork. The set does not claim 15 finished native application renders: see the method names and provenance below.

## Comic-style page

- [Four-panel Chapter 1 comic page](16-chapter1-comic-page.png) — vector-composed monochrome page from the manuscript's actual morning, email, sit-up, and hallway beats. Dialogue is quoted from Chapter 1; figure details remain generic because a character reference sheet was not present. This is a CPU/SVG asset-driven study, not AI-generated or a claim of publication-ready professional art.

## Chapter 1-based visuals

1. [Native SVG + Resvg](01-native-svg.png) — source-based eight-section storyboard.
2. [Paper.js](02-paperjs.png) — vector scene graph export.
3. [Konva](03-konva.png) — layered Canvas2D panel layout.
4. [Rough.js](05-roughjs.png) — seeded rough panel styling.
5. [p5.js](06-p5.png) — Canvas2D section layout.
6. [Zdog](07-zdog-props.png) — pseudo-3D props from the opening (mat, phone, bed edge).
7. [VTracer](13-vtracer.png) — preview of the vectorized storyboard SVG.
8. [Photon](14-photon.png) — CPU/WASM duotone finishing pass.
9. [Satori + Resvg](15-satori-resvg.png) — HTML-like layout to SVG/PNG.

## Runtime-only sample

- [Rive Canvas2D sample](09-rive-sample-not-chapter1.png) — the upstream 8-ball test asset, **not** Chapter 1 art.

Fabric.js, dotLottie-web, DragonBonesJS, GSAP ScrollTrigger, and Monogatari were run as method-appropriate project/model/runtime tests but did not produce a verified Chapter 1 PNG in this environment. The original unpublished chapter manuscript is not included in this directory.
