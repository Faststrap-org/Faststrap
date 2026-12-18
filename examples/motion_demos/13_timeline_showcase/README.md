# DEMO-13 — Motion Lab (Flagship)

A paper-like animation workbench that pairs a meaningful stage with a synchronized timeline lane and the Faststrap Python source. Use play, pause, reverse, restart, and keyboard-operable scrub controls to inspect labels, overlaps, and a nested sequence. Duration and easing changes return a server-rendered scene fragment, reinitialize only the timeline stage, and update the copyable Python source. Duration is bounded to 0.3–1.2 seconds and easing uses a fixed allowlist. Content is present in the initial HTML; reduced-motion preferences are handled by the shared Motion runtime.

## Run

From the Faststrap repository root:

```bash
python examples/motion_demos/13_timeline_showcase/app.py
```
