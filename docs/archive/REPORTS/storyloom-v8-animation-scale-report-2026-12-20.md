# Storyloom v8 — animation + scale (μόνο δύο διορθώσεις) — 2026-12-20

Κρίση Θανάση 11:34 EET για v7: «Είναι όλα φουλ ωραία, φουλ καλά. Έχουμε φτάσει σε ένα σημείο τελικό στάδιο.»
Μόνο δύο διορθώσεις, τίποτα άλλο δεν άλλαξε: script/loops, alignment, video system, dark look,
γεωγραφία router→σώμα→receiver, motivated κινήσεις, ήχος, υπότιτλοι, αφήγηση, hook, σήμα άθικτα.
Branch `v8-animation-scale`· `v7-achieved` + tags άθικτα στο GitHub (tianola/storyloom).

## Α) Ρεαλιστικό animation ανθρώπων
Έρευνα/απόφαση: Mixamo account + περιορισμοί αναδιανομής raw clip· AMASS/100STYLE research licences
όχι commercial-safe· CMU mocap permissive αλλά retarget/cleanup κόστος χωρίς A/B απόδειξη υπεροχής
στα ίδια πλάνα. Επιλογή: procedural biomechanics με μετρήσιμα gates (docs/V8-ANIMATION-SCALE.md).
- Toe clearance 0,07m → 0,045m (πραγματικό)
- Foot pitch heel-toe roll: loading -12° → flat → heel rise +20° → toe-off +32° → swing smoothstep
- Pelvis roll ±2,5° προς stance leg, forward lean 1,6° + breath coupling
- Υπάρχοντα προστατευμένα: Rigify IK foot planting (stance foot ακίνητο), cadence 109 spm,
  cycle 1,10s, step 0,616m, root ~1,20 m/s, stance fraction 0,60, bob/sway/yaw, arm counter-swing
- Gates (tests/test_v8_scale_animation.py): cadence 100-120 spm, root speed 1,0-1,4 m/s,
  foot slide <0,002m, no floor penetration, clearance ≤0,06m, pitch -15°..+35°, bob/sway
  peak-to-peak 0,02-0,05m, pelvis yaw ≤8°, double support ≥10% samples — PASS

## Β) Ρεαλιστικά μεγέθη/κλίμακα + explainer
- Router 2,35×1,30×0,34m → 0,28×0,16×0,04m (κεραίες ~0,20m), TX origin (-1,45, 0,12, 1,14)
- Receiver 0,95m → ~0,21m πλάτος, RX point (1,98, 0,69, 0,82)
- Πόρτα 2,90m → 2,10m ύψος· γραφείο 3,0×1,55m → 1,35×0,70m· mug σε πραγματική κλίμακα
- Explainer (διευκρίνιση 13:40-13:41): ρεαλιστικό αντικείμενο στον χώρο → zoom-in ΜΕΣΑ στο
  μηχάνημα στη λέξη αιτίας (router / measures) → overengineered εσωτερική ανάλυση: exploded
  lid/PCB/SoC/heatsink/capacitors/ethernet ports (router) και PCB/capacitors (receiver),
  βήματα δεμένα σε λέξεις, packet glow στη διαδρομή σήματος → επιστροφή έξω σε ρεαλιστική
  κλίμακα (επόμενο πλάνο wide). Μεγέθυνση μόνο μέσα σε δηλωμένο explainer segment, ποτέ
  γιγάντιο αντικείμενο σε wide. Gate: entry cause word + ≥2 internal steps word-bound +
  exit shot διαφορετικό, σε tests/test_v8_scale_animation.py — PASS
- Framing probe: V7-01 size_frac 0,7449, V7-06 0,6026, εντός object band, competitors 0
- Grade προσαρμογή μόνο για να κρατηθεί το προστατευμένο dark look μετά την αφαίρεση των
  γιγάντιων σκοτεινών αντικειμένων: exposure -0,32, compositor saturation 0,88, desaturated
  key lights, skeleton bone emission πιο cyan ώστε το σήμα να διαβάζεται μέσα από τοίχο

## QC v8 (όλα PASS, RC 0)
pre-render gates (story_loops/visual_alignment/director/tokens/motivation/gates_v7) PASS·
1080×1920, 79,933s, 2397 frames, no soft subtitles, stereo· -14,05 LUFS, TP -1,62 dBTP·
180,67 wpm· REA strength 33,76, changed p90 50,3, still 4,26%, max still 0,4s,
word-sync 8/11· frame audit 2397/2397, κανένα black, max still 0,0· vis mean lum 0,222,
median 0,192, dark 36,1 (v6fixed 38,1), sat 0,408 (v6fixed 0,426), detail 881,6 (v6fixed 715,4)·
captions=script 243/243· ASR WER ≤4% PASS· gates_v7 [] PASS. Tests 27/27 PASS.

## Παραδοτέα (~/workspace/your_files/, sha256 επαληθευμένα PC↔workspace)
- storyloom-short-wifi-sensing-v8-FULL-1080x1920.mp4 (157.072.232 bytes, b90a0102…)
- storyloom-short-wifi-sensing-v8-preview-720x1280.mp4 (37.224.917 bytes, bdf3c54c…)
- storyloom-short-wifi-sensing-v8-contact.jpg (499.191 bytes, 24db6e3e…)
- storyloom-short-wifi-sensing-v8-side-by-side-v7.jpg (5e92c1d3…)
- storyloom-short-wifi-sensing-v8-qc.json (11.014 bytes, 90a57504…)

## Γνωστά όρια (ρητά)
- Chunk render logs 0 bytes λόγω Blender stdout buffering· version/samples απόδειξη από
  PROFILE_JSON still/probe (Blender 4.5.15 LTS, lean, TAA 8) + render script.
- Packet core_px_1080=12 δηλωμένο από scene particle size/framing, όχι pixel-measured.
- V7-21 timeline contact sample σκοτεινό (πριν γραφτούν τα routines ticks)· ticks ορατά αργότερα.
- Καμία δημοσίευση, άλλα 4 shorts άθικτα. Επόμενο: κρίση Θανάση για v8.
