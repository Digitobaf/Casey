# Moonlit bedroom scene and teal shell

The new scene is `moonlit-bedroom` (Moonlit bedroom). Its supplied 1254×1254 artwork is stored as lossless WebP; decoded pixels are identical to the PNG in Tama New.7z. Current config deliberately sets `animation: null` and `audio: null`. No animation or ambience is invented. It renders via the existing scene `<img>` until an animation is supplied.

Animate in the installed `assets/apps/tamascape.html`, preserving existing scenes, loops, gain and preferences. The current TamaSceneRenderer remains byte-identical to the previous four-scene version. Set the new scene's animation identifier when adding its prepare/draw branch. Image/audio fields in the config identify media; new media must use new hash-named files and be merged into `assets/manifest.json`.

The new `teal-glitter` skin removes the bead chain and retains the smooth metal split ring. Its self-contained SVG registers the cleaned shell to the existing 1536×1710 coordinate system. The screen hole is (512,660,512,512), radius 18; all three click targets are recorded in config/additions.json. The SVG contains its lossless WebP raster as an embedded data URL so it works as an image without external nested-image restrictions.

Deliver only changed app code and new media. Do not overwrite a whole newer installed TamaScape with an older full copy; reconcile the user's actual installed file. `Apply Tama Moonlit Update.cmd` patches config and only the small still-scene display segment, preserving all other installed animation code. Repeat installs keep an existing animation/audio assignment on the matching new scene.

Current scene media: `assets/tamascape/images/45f75565802ab57600726597.webp`. Current shell media: `assets/tamascape/images/1d6944af22148d4273d93abd.svg`. Both are registered in the shared manifest.
