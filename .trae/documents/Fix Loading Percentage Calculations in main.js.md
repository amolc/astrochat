## Problem Summary
- The loading percentage is computed inconsistently and sometimes as NaN, due to mixing parameter-based and global totals, incorrect hardcoded totals, and duplicate preloads.
- Calls to `updateLoadingBar` without parameters yield `NaN` because it expects denominators (main.js:856, 863, 883).
- Hardcoded totals are wrong and leak implicit globals (e.g., `TotalImages = 1965`, `IntroImages = 535`) (main.js:836–838, 873–875).
- AR Intro images are preloaded twice (`loadIntroAnimations` and `loadAllAnimations`), double-counting frames and pushing progress >100% (main.js:939–943 and 961–967).

## Implementation Steps
1. Centralize totals
- Define `OVERALL_TOTAL_IMAGES = totalFrames + idleTotalFrames + arIntroTotalFrames + arIdleTotalFrames + arFlexTotalFrames + arBenchTotalFrames + arDumbBellTotalFrames + arBagTotalFrames` (2575).
- Define `OVERALL_TOTAL_AUDIO = [aiVO, aiMusic, aiMusic2, dummySound, arIntro, arFlex, arBench, arDumbBell, arBag].length` (9).

2. Refactor `updateLoadingBar`
- Change signature to take no parameters and compute:
  - `const progress = Math.floor(((loadedImages + loadedAudio) / (OVERALL_TOTAL_IMAGES + OVERALL_TOTAL_AUDIO)) * 100)`.
  - Clamp to `0–100` and update `#loading-bar` width and `.loading-percentage` text.
- Keep threshold logic; optionally show popup at `progress >= 100` for exact completion.

3. Unify callers
- Replace all calls to `updateLoadingBar(...)` to `updateLoadingBar()` in:
  - `preloadIntroImages` (main.js:841, 847)
  - `preloadIntroAudio` (main.js:856, 863)
  - `preloadImages` (main.js:877, 883)
  - `preloadAudio` (main.js:894, 900)
  - `preloadAnimationImages` (main.js:1014, 1034)

4. Remove incorrect totals and implicit globals
- Delete assignments to `IntroImages`, `IntroAudio`, `TotalImages`, `TotalAudio` (main.js:836–838, 873–875, 890).
- Rely solely on centralized `OVERALL_*` totals.

5. Prevent double-counting of frames
- Either remove `preloadARIntroAnimation()` from `loadAllAnimations` (main.js:961) or add a guard using `animationLoadStatus` so repeated calls skip if already loaded.
- In `preloadAnimationImages`, after `loadedFrames >= totalFrames`, set `animationLoadStatus[animationName].loaded = true` and return early on subsequent invocations.

6. Audio preload consistency
- In `preloadIntroAudio` and `preloadAudio`, increment `loadedAudio` in `oncanplaythrough`/`onerror` and call unified `updateLoadingBar()`.
- Do not set any per-function audio totals; rely on `OVERALL_TOTAL_AUDIO`.

## Verification
- Reload the page and watch `.loading-percentage` rise smoothly from 0 to 100 without exceeding 100.
- Use DevTools to confirm no `NaN` values in `#loading-bar` width or console logs.
- Temporarily simulate an image/audio error and verify progress still completes correctly due to `onerror` increments.

## Edge Cases & Notes
- If certain animations are never requested, progress still reflects full asset set; if desired, we can scope totals to only the intro phase initially, then extend when the AR phase starts.
- Keeping the completion threshold at 98% is acceptable if network errors are common; otherwise set to 100% for accuracy.