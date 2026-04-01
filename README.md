# Code-Wall Nanoleaf Scripts

This project was built with AI assistance to help beginning students learn Python by interacting with real hardware, making programming more engaging, creative, and fun.

This workspace contains simple scripts for controlling and inspecting a Nanoleaf device.

## Classroom Quick Start (3 Steps)

1. Activate Python and set config
	- Open PowerShell in this folder
	- Run `.\venv\Scripts\Activate.ps1`
	- Copy `.env.example` to `.env` and set `NANOLEAF_HOST` and `NANOLEAF_AUTH_TOKEN`

2. Run one script
	- Start with: `python student_examples.py`

3. Try one more activity
	- Effects list: `python effect_test.py`
	- Panel IDs: `python identify_panels.py`

## 1. Setup

### Prerequisites
- Python 3.x
- The existing virtual environment in `venv/` (or your own)
- Nanoleaf device reachable on your local network

### Configure environment values
1. Copy `.env.example` to `.env`
2. Fill in your real values

Required values:
- `NANOLEAF_HOST`
- `NANOLEAF_AUTH_TOKEN`

Optional values:
- `NANOLEAF_PORT` (default `16021`)
- `NANOLEAF_API_VERSION` (default `v1`)
- `NANOLEAF_TIMEOUT_SECONDS` (default `5`)
- `NANOLEAF_RETRY_ATTEMPTS` (default `3`)
- `NANOLEAF_RETRY_BACKOFF_SECONDS` (default `0.4`)

If you do not have a token yet, put the device in pairing mode and run `get_token.py`.

## 2. Run Scripts

From PowerShell in this folder:

```powershell
.\venv\Scripts\Activate.ps1
python basic_control.py
python bit_art_demo.py
python color_cycle.py
python effect_test.py
python identify_panels.py
python student_examples.py
python touch_listener_demo.py
python sound_reactive_demo.py
python panel_layout.py
python list_demo1.py
python get_token.py
```

## 3. Script Overview

- `nanoleaf_config.py`: Loads `.env` settings and builds API base URLs
- `nanoleaf_client.py`: Shared API client with retry/timeout logic used by scripts
- `basic_control.py`: Turn panels on/off and set brightness interactively
- `bit_art_demo.py`: Render simple bit art mapped to your real wall layout
- `color_cycle.py`: Cycle through hues continuously
- `effect_test.py`: List and activate effects by name
- `identify_panels.py`: Light panels one at a time to identify IDs
- `student_examples.py`: Beginner menu with color selection, flash speed, odd/even patterns, and random flash mode
- `touch_listener_demo.py`: Listen to touch-related events from the Nanoleaf `/events` stream
- `sound_reactive_demo.py`: Sound-reactive starter demo (microphone mode or simulator mode)
- `panel_layout.py`: Export panel layout data to `panel_layout_output.json`
- `list_demo1.py`: Demo brightness pattern from a Python list
- `get_token.py`: Request a new auth token during pairing mode

## 4. Learning Guides

- `HOW_API_WORKS_WITH_PYTHON_APP.md`: Beginner-friendly API walkthrough (URL building, payloads, HTTP flow, diagrams, glossary)
- `NANOLEAF_API_CHEAT_SHEET.md`: Practical endpoint/payload cheat sheet with classroom challenge ideas
- `NANOLEAF_CLASSROOM_IDEA_BANK.md`: Lesson/project ideas organized by beginner, intermediate, and advanced levels

## 5. Expected Error Messages

When env vars are missing, scripts fail gracefully with clear messages, for example:
- `Missing required env var: NANOLEAF_HOST`
- `Missing required env var: NANOLEAF_AUTH_TOKEN`

When host/token is wrong or device is unreachable, scripts show network/HTTP request errors without crashing.

## 6. Troubleshooting

- Verify `.env` exists in the workspace root
- Confirm `NANOLEAF_HOST` is the correct device IP
- Confirm device and computer are on the same network
- If token fails, generate a new one with `get_token.py` while pairing mode is active

## 7. Suggested 45-Minute Lesson Plan

### Learning goal

Students will use Python to control real Nanoleaf hardware and practice core coding skills: functions, input, loops, and conditionals.

### 0-5 minutes: Intro

1. Explain that software can control physical devices through an API.
2. Show one quick demo using `python student_examples.py`.

### 5-15 minutes: First student win

1. Students run `python student_examples.py`.
2. Use menu choice `1` to set one panel color.
3. Ask students to try at least two different RGB color combinations.

### 15-25 minutes: Loops and timing

1. Use menu choice `2` (flash all panels).
2. Students change flash count and delay.
3. Discuss how smaller delay values make animation faster.

### 25-35 minutes: Conditionals with pattern logic

1. Use menu choice `3` (odd/even colors).
2. Explain the `% 2` check for odd/even panel IDs.
3. Students create a team color pattern (for example, school colors).

### 35-42 minutes: Creative extension

Choose one:

1. Menu choice `6` random flash mode
2. `python sound_reactive_demo.py` simulator mode
3. `python touch_listener_demo.py` to explore event streams

### 42-45 minutes: Reflection and wrap-up

Ask students:

1. What input values changed the behavior most?
2. Which part of the code felt easiest to modify?
3. What hardware behavior do they want to build next?

### Optional homework

1. Add a new menu option to `student_examples.py`.
2. Build a named color preset list (for example, ocean, sunset, neon).
3. Write one paragraph explaining payload, endpoint, and response code using examples from class.
