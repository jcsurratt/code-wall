# Nanoleaf API Cheat Sheet (Classroom Edition)

This guide focuses on practical options you can try in this project.

## 1. Base URL Pattern

- Authenticated base: `http://<host>:16021/api/v1/<token>`
- Example full endpoint: `http://192.168.x.x:16021/api/v1/<token>/state`

## 2. Pairing / Token

- Endpoint: `POST /api/v1/new`
- Use: Request a token while device pairing mode is active.
- In this repo: `request_token` in `nanoleaf_client.py`

## 3. Device Info

- Endpoint: `GET /`
- Use: Read top-level controller information.
- Useful fields:
  - `name`, `model`, `firmwareVersion`
  - `state`
  - `effects`
  - `panelLayout`

## 4. State Control

- Endpoint: `PUT /state`
- Use: Power, brightness, hue, saturation, color temperature.

Common payload examples:

```json
{ "on": { "value": true } }
```

```json
{ "brightness": { "value": 80 } }
```

```json
{
  "hue": { "value": 210 },
  "sat": { "value": 100 },
  "brightness": { "value": 60 }
}
```

```json
{ "ct": { "value": 3500 } }
```

Related reads:

- `GET /state`
- `GET /state/on`
- `GET /state/brightness`
- `GET /state/hue`
- `GET /state/sat`
- `GET /state/ct`

## 5. Effects

- List names: `GET /effects/effectsList`
- Get current: `GET /effects/select`
- Select effect: `PUT /effects`

Select payload:

```json
{ "select": "Northern Lights" }
```

Custom static panel frame payload pattern (used in this repo):

```json
{
  "write": {
    "command": "display",
    "animType": "static",
    "animData": "...",
    "loop": false,
    "palette": []
  }
}
```

## 6. Panel Layout

- Layout details: `GET /panelLayout/layout`
- Orientation: `GET /panelLayout/globalOrientation`

Use these for coordinate-based projects (waves, gradients, simple games).

## 7. Identify

- Endpoint: `PUT /identify`
- Use: Trigger panel identify behavior (useful for setup demos).

## 8. Touch and Events

- Event stream endpoint pattern: `GET /events?id=<event_ids>`
- For touch exploration: try `id=4`
- This is usually a long-lived stream, not a quick JSON response.

## 9. Rhythm / Sound Notes

- Some older docs mention `/rhythm` endpoints.
- On newer firmware/devices this may not be available via REST.
- A practical class path is software sound-reactive logic from the computer mic.

## 10. Classroom Challenge Ideas

1. Build a color-temperature slider demo with `ct`.
2. Build an effect browser with favorites.
3. Build a wave animation based on panel x-position.
4. Build a touch logger using `/events?id=4`.
5. Build sound-reactive color mapping from mic loudness.
