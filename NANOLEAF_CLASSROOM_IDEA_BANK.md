# Nanoleaf Classroom Idea Bank

Use this to pick project ideas by difficulty.

## Beginner (First 1-2 Lessons)

1. One panel, one color
- Input: panel id + RGB values
- Teaches: functions, parameters, integer ranges

2. Flash all panels
- Input: color + count + delay
- Teaches: loops, timing, user input

3. Odd/Even pattern
- Input: odd color + even color
- Teaches: modulo (`%`), conditionals

## Intermediate

1. Random color each flash
- Teaches: randomness, repeatability, limits

2. Gradient by panel position
- Use `panelLayout/layout/positionData`
- Teaches: coordinate mapping, scaling math

3. Effect chooser with favorites
- Use `effects/effectsList` and `effects/select`
- Teaches: lists, dictionaries, simple persistence

## Advanced

1. Touch-driven interactions
- Use event stream (`/events?id=4`) if available
- Teaches: event-driven code, streaming I/O, parsers

2. Sound-reactive wall
- Use microphone loudness -> map to hue/brightness
- Teaches: signal basics, normalization, realtime loops

3. Mini games (reaction test / memory)
- Touch input + panel rendering
- Teaches: state machines and game loops

## Suggested Progression

1. Start with static color control
2. Add loops and timing
3. Add user customization
4. Add layout-aware animation
5. Add external input (touch/sound)

## Quick Reflection Prompts

1. Which values should be constants at the top?
2. Which logic should be a function?
3. How can we clamp unsafe user input?
4. How can we make this effect smoother?
5. How would we test this without touching hardware?
