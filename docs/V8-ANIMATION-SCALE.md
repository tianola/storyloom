# v8 — Animation realism + realistic scale (2026-12-20)

Thanasis verdict on v7: full good, final stage; only two corrections.
v7 preserved: branch v7-achieved, tags v7-achieved-20261220 +
pre-v8-preservation-20261220 (push blocked: wincredman/no tty,
documented; no force-push, no secrets workaround).

## Animation: research decision
Options: Mixamo (royalty-free in products, account required,
redistribution of raw clips restricted), AMASS/100STYLE (research
licences, not commercial-safe), CMU mocap (permissive but retarget
to Rigify/MPFB + cleanup cost), procedural IK/FK (current).
Decision: procedural biomechanics A/B-proven measurable — IK foot
planting (slide <2mm), heel-toe roll phases (loading -12deg, flat
midstance, heel rise +20, toe-off +32), toe clearance 4.5cm,
cadence 109spm, root 1.20m/s, pelvis bob 3cm p2p, sway 3cm,
pelvis yaw +-5deg, roll +-2.5deg, shoulder counter-rotation,
arm counter-swing FK clip (corr -0.71 measured v6), breathing
14/min coupled chest/CSI, idle weight shift. Mocap rejected for
this proof: licence/retarget risk without A/B proof of superiority
on same shots; gates in tests/test_v8_scale_animation.py.

## Scale system (metres)
Router 2.35x1.30x0.34 -> 0.28x0.16x0.04 (x0.12), antennas 0.20m.
RX 0.95 -> 0.21m (x0.22). Door 2.9 -> 2.1m. Person 1.777m.
Explainer magnification ONLY by camera zoom on declared shots
(V7-01 router, V7-06 receiver close-ups) or declared information
surfaces (CSI bars, gateway UI, document plate, toggle) with
word/mechanism/cause in test. Wide shots: realistic sizes.
Keyframes zoom logic (REA dataset): magnification follows the
named mechanism on its word, smooth arrival, return to wide;
implemented as motivated dolly/close-up, no copied assets/branding.

## Explainer clarification (Thanasis 13:40-13:41 EET)
Explainer is NOT a simple camera close-up. Transition gate:
realistic object in room -> zoom-in INTO the machine on its naming
word -> overengineered internal analysis inside (structure,
components, exploded view, signal/energy path step-by-step bound
to words, hidden-layer logic) -> return out to realistic scale.
Magnification/unreal scale allowed ONLY inside a declared explainer
segment, never in wide shots. V7-01 router: entry on "router",
lid lifts, PCB/SoC/heatsink/capacitors explode on "camera", packet
path out of antenna; exit V7-02 wide. V7-06 receiver: entry on
"measures", PCB/capacitors explode, packet arrival; exit V7-07.
Gate: tests/test_v8_scale_animation.py EXPLAINER_SEGMENTS.
