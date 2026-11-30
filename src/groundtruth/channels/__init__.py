"""Channels render a composed view. They read; they never store.

    web    - reference cockpit (static export or live server)
    pptx   - PowerPoint deck, optionally in the client's master template
    email  - notification mail (.eml) linking back to the live view
    teams  - Adaptive Card for Microsoft Teams
    json   - the raw view model, for any portal, BI tool or agent
"""

CHANNELS = ["web", "pptx", "email", "teams", "json"]
