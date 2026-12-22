# 03 — Visual First-4-Shots (`0.0s – 6.0s`) Pre-Animation Hazard Scanner

Even a 100/100 spoken hook dies in 2K-view jail if Shots 1, 2, 3, and 4 fail visually on a 6-inch vertical phone screen. Always run this **Pre-Animation 3D Visual Hazard Check** before rendering a single frame.

---

## 1. The 20-Video 30-FPS Empirical Baseline (`Shots 1–4`)

- **Zero Black Fade-Ins (`0 / 20`)**: Frame `#0` (`00:00.00`) is `45%–65%` lit and already mid-motion.
- **Audio + Foley Onset**: **`<= 90 milliseconds`** (`< 3 frames` before Word 1 + opening prop SFX fires).
- **The Deceleration Ramp**:
  - **Shot 1 (`0.0s – 1.0s`, Words 1–4)**: **`1.00s` median** (`+24.6%` faster foreground velocity) — **Mid-Verb Foreground Prop**.
  - **Shot 2 (`1.0s – 2.2s`, Words 5–9)**: **`1.19s` median** — **ECU Macro Proof or Projectile Follow**.
  - **Shot 3 (`2.2s – 3.7s`, Words 10–15)**: **`1.46s` median** — **Paradox Collision / Threat Reveal**.
  - **Shot 4 (`3.7s – 5.4s`, Words 16–23)**: **`1.62s` median** — **Sentence-2 Foil or Arena Lock via `75% GLIDE`**.

---

## 2. The 6 Pre-Animation 3D Visual Hazards (Predict & Block Before Blender/Unity)

Whenever evaluating a hook, simulate how a 3D scene could accidentally ruin it—and prescribe the exact staging fix up front:

### Hazard V1: The "Micro-Prop in a Dark Room" Trap
- *Real Failure (`V4` 178s Pilot & `V3` Mincemeat)*: Hook mentions `"black paper over every gauge"` inside a dark blue cockpit, or `"chains a briefcase to a dead man's wrist"` across a wide morgue table. At medium distance, gauges and wrist chains are `12 pixels` wide and completely invisible in `1.0s`!
- *Prescription*: Force **Shot 1 (`0.0s–1.0s`) into an Extreme Macro Close-Up (`60%–80%` of frame)** with high-contrast color separation (e.g., bright yellow/glowing green cockpit gauge dial getting slapped shut by matte black tape + white masking-tape X; gleaming silver handcuff snapping shut around a pale wrist and brass briefcase handle!).

### Hazard V2: Foreground 3D Mesh Obstruction
- *Real Failure (`V5` Siege Pig & `V4` Pilot)*: Putting castle battlements, wooden torch poles, desk monitors, or half a blurred foreground head **between the camera and the main action at `00:00`**!
- *Prescription*: Keep the center `20%–65% Y` action cone **100% unobstructed**. Put foreground depth framing *only* on the outer `15%` left/right edges—never slicing across the hero prop or face.

### Hazard V3: The "Distant Ant-Head" Wide Opening
- *Real Failure (`V1` Ford & `V2` Dallas)*: Opening `00:00` on a wide street or wide office where characters' heads are tiny `5%` dots.
- *Prescription*: Ban wide shots in Shot 1. Save the wide arena pullback strictly for **Shot 2 or Shot 3** *after* Shot 1 hooks the eye on a huge foreground action.

### Hazard V4: Slow `2.2s–2.5s` Shot-1 Drag
- *Real Failure (`V1 = 2.5s`, `V3 = 2.5s`, `V4 = 2.1s`, `V5 = 2.3s`)*: Holding Shot 1 past `1.5 seconds` lets the viewer's thumb finish swiping.
- *Prescription*: Cut out of Shot 1 between **`0.8s` and `1.3s`** right on the first physical verb transient (`CLINK!`, `SLAP!`, `BANG!`, `BEEP!`).

### Hazard V5: Muddy Shaded Tan Heads & Dim Exposure (`<50%` Brightness)
- *Real Failure (`V5 = 38.1%`, `V1 = 41.1%`)*: Dark 3D shadows turning tan heads into murky brown blobs where black eyebrows vanish.
- *Prescription*: Lock character heads to **Unlit Pure `#FFFFFF` Matte White** with crisp black outlines + solid black dot eyes, and keep scene brightness at **`55%–65%`** (use royal cobalt blue + warm practical lamps for night scenes—never dark grey mud).

### Hazard V6: Center-Screen Caption Collision & Hard Seam Reset at Second 4.0
- *Real Failure*: Placing captions at `Y = 60%` (stamping white letters directly over the Shot-1 hero prop!) and doing a hard, jarring reset cut at the end of Sentence 1.
- *Prescription*: Lock captions at **`Y = 78%`** (`1–3 words`, sentence case, `#FFFFFF` + thick `#000000` stroke), and bridge **Shot 3 -> Shot 4** (entering Sentence 2) with a **4-frame micro-dissolve or continuous 3D camera swoop**.
