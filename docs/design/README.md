# System and product design

[Project home](../../README.md) · [Development workflow](../workflow/README.md)

## Current request path

```mermaid
flowchart LR
    Client[MCP client] -->|Streamable HTTP| Server[server.py]
    Server -->|validated gate| Engine[engine.py]
    Python[Python caller] --> Engine
    Engine --> Tables[Centre and channel tables]
```

[engine.py](../../engine.py) indexes each gate by centre and stores each channel once as a pair.
A lookup checks both ends of each pair and sorts the partners. The data set has 36 pairs, so a scan keeps the mapping easy to audit. No database or external service is involved.

[server.py](../../server.py) handles MCP discovery, input validation and structured responses. It binds to loopback and runs statelessly. Keep calculation rules in the engine so clients return consistent results.

| Field | Contract |
| --- | --- |
| gate | Integer 1–64, inclusive. Reject booleans, numeric strings and fractions. |
| centre | Name of the centre containing the gate |
| partners | Sorted list of possible partner gate numbers |

A direct invalid call raises ValueError. An invalid MCP tool call returns an error result. Never substitute a default gate.

## Chart pipeline

[Phase 2](../astronomy/README.md) implements steps 1 and 2 in Python. Steps 3 and 4 remain planned.

1. Resolve local birth time with an explicit time zone. Ask for clarification when a clock time repeats or does not exist. Preserve the resolved UTC instant.
2. Compute planetary longitudes with a documented ephemeris, time scale and coordinate frame. Solve for the earlier instant where the Sun is 88° behind its birth longitude, accounting for wraparound.
3. Map both sets of positions into gates and lines. Derive BodyGraph properties and Gene Keys sequences from the same versioned inputs. Preserve unrounded values through boundary decisions.
4. Expose verified results through shared schemas for MCP, REST and the chart interface. Include calculation version and relevant uncertainty. Keep birth data out of logs.

## Planned chart experience

Start with a readable summary and a keyboard-accessible gate list. Selecting a gate should highlight its centre and possible partners, then explain which channels are active and why. Pair colour with labels and line styles. On narrow screens, place details below the chart and keep the list usable without zooming.

For example, selecting gate 10 should show all three possible partners. If only gates 10 and 20 are active, mark only the 10–20 channel as defined. Provide the same information in text for screen readers.
