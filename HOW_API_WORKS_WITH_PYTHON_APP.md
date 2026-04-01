# How The Nanoleaf API Works In This Python App

This document explains the end-to-end flow in this project:

1. Read environment settings
2. Build API URLs dynamically
3. Send HTTP requests with JSON payloads
4. Update panel state/effects on the device

## 1. Where Configuration Comes From

The app reads values from `.env` (or existing environment variables) in `load_config`.

Source file: `nanoleaf_config.py`

Important variables:

- `NANOLEAF_HOST` (example: `192.168.1.50`)
- `NANOLEAF_AUTH_TOKEN`
- `NANOLEAF_PORT` (default `16021`)
- `NANOLEAF_API_VERSION` (default `v1`)
- timeout/retry settings

The config object is `NanoleafConfig`.

## 2. Dynamic URL Building

`NanoleafConfig` creates two base URLs:

- `api_base_url`:
  - `http://<host>:<port>/api/<api_version>`
- `auth_base_url`:
  - `http://<host>:<port>/api/<api_version>/<token>`

Example with real values:

- `api_base_url` -> `http://192.168.1.50:16021/api/v1`
- `auth_base_url` -> `http://192.168.1.50:16021/api/v1/abc123token`

Inside the client, requests are built like this:

```python
url = f"{self.config.auth_base_url}{path}"
```

So if `path` is `/state`, final URL becomes:

`http://192.168.1.50:16021/api/v1/abc123token/state`

## 3. How Requests Are Sent

Source file: `nanoleaf_client.py`

All network calls go through `_request(method, path, json_payload=None)`:

- Uses `requests.request(...)`
- Sends JSON body when needed
- Applies timeout
- Retries failed requests using configured retry count/backoff
- Raises an error if all attempts fail

That means every high-level function (power, color, effects) uses one shared, consistent HTTP path.

### 3.1 What Is A Payload?

A payload is the data your app sends to the API in the request body.

Think of it like a small instruction note.

- URL answers: "Where should this message go?"
- HTTP method answers: "What action are we doing?"
- Payload answers: "What exact values should be changed?"

Example:

```json
{ "on": { "value": true } }
```

This payload means: turn the panel system on.

Another example:

```json
{
  "hue": { "value": 210 },
  "sat": { "value": 100 },
  "brightness": { "value": 60 }
}
```

This payload means: use a blue-ish color at medium brightness.

### 3.2 How Payload Is Delivered Over HTTP

In this project, Python uses the `requests` library.

The core line in `nanoleaf_client.py` is:

```python
response = requests.request(method, url, json=json_payload, timeout=self.config.timeout_seconds)
```

What happens here:

1. `method` is set (`GET` or `PUT`)
2. `url` is the full API endpoint (built dynamically)
3. `json=json_payload` tells `requests` to send JSON data in the body
4. `timeout` prevents waiting forever

When `json=` is used, `requests` handles JSON encoding and headers for you.

For beginners: this means you do not manually build raw HTTP text. The library does that safely.

## 4. High-Level Python Calls -> API Calls

### 4.1 Turn Panels On/Off

Python:

```python
client.power_on()
client.power_off()
```

API endpoint used:

- `PUT /state`

Payloads:

```json
{ "on": { "value": true } }
```

```json
{ "on": { "value": false } }
```

### 4.2 Brightness and Color

Python:

```python
client.set_brightness(80)
client.set_color(hue=210, sat=100, brightness=60)
```

API endpoint used:

- `PUT /state`

Payload examples:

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

### 4.3 Effects

Python:

```python
client.list_effects()
client.set_effect("Northern Lights")
```

API endpoints used:

- `GET /effects/effectsList`
- `PUT /effects`

Set effect payload:

```json
{ "select": "Northern Lights" }
```

### 4.4 Single Panel Highlight

Python:

```python
client.highlight_panel(panel_id=123, r=255, g=0, b=0)
```

API endpoint used:

- `PUT /effects`

How it works:

- The code builds a Nanoleaf `animData` string for one panel.
- Sends a `write/display/static` payload.

Payload shape:

```json
{
  "write": {
    "command": "display",
    "animType": "static",
    "animData": "1 123 1 255 0 0 0 10",
    "loop": false,
    "palette": []
  }
}
```

### 4.5 Multi-Panel Rendering

Python:

```python
panel_colors = [(101, 255, 0, 0), (102, 0, 0, 255)]
client.render_static_panels(panel_colors, transition_units=3)
```

API endpoint used:

- `PUT /effects`

How it works:

- Builds one large `animData` string with every panel segment.
- Sends one request so all panels update together.

## 5. How Data Gets To "The Panels"

1. Python function is called (for example `set_color`).
2. Function builds a JSON payload.
3. `_request` builds full URL from `auth_base_url + path`.
4. HTTP request is sent over local network to the Nanoleaf controller.
5. Nanoleaf firmware applies the update to physical panels.

Important note:

- The request goes to the controller device IP.
- The controller then updates each panel internally.

## 6. Why This Design Is Good For Teaching

Benefits of your current structure:

1. `nanoleaf_config.py` keeps setup in one place
2. `nanoleaf_client.py` keeps API logic in one place
3. Classroom scripts can stay simple and focus on loops, input, and creativity

## 7. Quick Debug Checklist

If a request fails:

1. Check `.env` values (`NANOLEAF_HOST`, `NANOLEAF_AUTH_TOKEN`)
2. Verify host is reachable on local network
3. Confirm token is still valid
4. Check timeout/retry settings
5. Try a simple call first (`power_on`) before complex effects

## 8. Sequence Diagram (Script -> Panels)

```mermaid
sequenceDiagram
  participant StudentScript as Classroom Script (student_examples.py)
  participant Client as NanoleafClient
  participant Config as NanoleafConfig
  participant API as Nanoleaf Controller API
  participant Panels as Physical Panels

  StudentScript->>Config: load_config()
  Config-->>StudentScript: host, token, port, api_version

  StudentScript->>Client: client.set_color(...)
  Client->>Client: build payload {hue, sat, brightness}
  Client->>Client: build URL = auth_base_url + /state
  Client->>API: PUT /api/v1/<token>/state (JSON)
  API-->>Client: HTTP 204 / success
  API->>Panels: apply updated color/brightness
  Panels-->>StudentScript: panels visibly change
```

Example final URL used in that call:

- `http://<host>:16021/api/v1/<token>/state`

## 9. Sequence Diagram (Multi-Panel Effects Payload)

This one shows how one request can update many panels at once.

```mermaid
sequenceDiagram
  participant StudentScript as Classroom Script
  participant Client as NanoleafClient
  participant API as Nanoleaf Controller API
  participant Panels as Physical Panels

  StudentScript->>Client: render_static_panels(panel_colors)
  Client->>Client: build animData string for all panel IDs
  Client->>Client: build payload {write:{command, animType, animData}}
  Client->>API: PUT /api/v1/<token>/effects (JSON)
  API-->>Client: HTTP 204 / success
  API->>Panels: update many panels in one synchronized frame
  Panels-->>StudentScript: visible pattern appears
```

Beginner takeaway:

1. One function call in Python
2. One HTTP request
3. Many panels updated together

## 10. Quick Glossary (Beginner Friendly)

- API:
  - A set of rules for talking to another system (here, your Nanoleaf controller).
- Endpoint:
  - A specific API address like `/state` or `/effects`.
- URL:
  - The full web address Python sends a request to.
- HTTP Method:
  - The request action.
  - `GET` = read data.
  - `PUT` = update data.
- Payload:
  - The data sent in a request body (often JSON) to tell the device what to change.
- JSON:
  - A text format for structured data using `{}` and key/value pairs.
- Request:
  - The message Python sends to the Nanoleaf API.
- Response:
  - The reply from the API after your request.
- Status Code:
  - A number that tells what happened.
  - `200` = OK with response body.
  - `204` = success with no body.
  - `400` = bad request format/parameters.
  - `404` = endpoint not found.
- Timeout:
  - Max wait time before Python stops waiting for a response.
- Retry:
  - Try the same request again after failure.
- Controller:
  - The Nanoleaf device brain that receives API calls and updates panels.
