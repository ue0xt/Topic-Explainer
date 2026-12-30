# Voice Studio MCP and one natural narrator

The host agent calls its connected Voice Studio MCP tools directly. The Python renderer handles local media only. Installing this skill does not provision an MCP server, a voice account, credits or credentials.

## Choose once

1. Honor a supplied track or a request for silence. Otherwise inspect the host's connected MCP tools for Voice Studio or VoiceStudio speech synthesis. Read the actual tool descriptions and argument schemas. Server names and parameter names differ. Use the connected Voice Studio instance with a stable speaker selector and downloadable audio. Never send a script to an unrelated service or install an arbitrary server based on its name.
2. If the service is absent, report that once. Continue with an editable timed script and a self-explanatory silent draft. If the user has explicitly chosen a different service, follow that preference. Do not quietly switch voices or providers halfway through a project.
3. Use the server's voice catalog and preview capabilities if provided. Prefer a requested authorized voice. Otherwise choose one clear, natural voice fluent in the lesson language. Use a tricky number, a question and an explanatory sentence to judge pronunciation and pacing. Use a stock voice, without imitating the reference creator. Follow the provider's permissions and any applicable approval steps.
4. Before the first full take, save a local project profile with the server, exact stable speaker ID, model and version if exposed, locale, and all supported voice settings such as speed, stability, accent and style. For a fixed server model record “server-default” if its name is unavailable. Keep credentials, private voice references and signed links out of the profile and distributed project. Reopen the saved profile for revisions. If the server cannot pin a speaker, use one continuous take if possible. Do not assemble independent random speakers.

## Direct the performance

Speak to one curious learner. Use contractions and ordinary words. Ask a real question, allow a beat for a guess, then explain the surprising part. Vary emphasis with meaning. Read equations as thoughts, for example “Double the radius. What happens to the area?” Allow a pause before “It grows four times as large.” Avoid a promotional introduction, repeated artificial pauses, exaggerated excitement and a flat reading of symbols. Keep directions separate from spoken text.

Send the complete script as a single take when supported. For longer lessons, split at complete thoughts, retaining the same profile and delivery direction for every call, including pickups. Pass the fixed speaker selector explicitly on each call. If the server supports continuity context, provide neighboring text in that field only. Never recast at a chapter boundary. Retrieve the actual file and any timestamps using the server's documented tools. Preserve the sources. Record each take's actual request settings and check returned metadata against them. Respect failed or pending requests and never invent output.

## Join and check

For one accepted take use it directly with `--audio`. For several takes, save a private JSON manifest in the same folder as the local clips. This is the helper's format, not an MCP request. Replace the example values with the recorded settings from each call. Include any other fixed speaker settings inside each profile. Only add silence when the take does not already contain enough room.

```json
{
  "clips": [
    {"file":"intro.wav","pause_ms":350,"profile":{"server":"Voice Studio","voice":"speaker-id","model":"model-id","language":"en"}},
    {"file":"proof.wav","profile":{"server":"Voice Studio","voice":"speaker-id","model":"model-id","language":"en"}}
  ]
}
```

```sh
python "$SKILL/scripts/narration.py" takes.json lesson.wav
```

The helper rejects mismatched profiles and joins local audio at 48 kHz mono without changing speaking speed. It writes section offsets in `lesson.timing.json`. Add these offsets to segment-local word times before preparing captions. This file contains section boundaries only. Check the real spoken words and create the caption array described in [production](production.md).

Listen across every join and compare the opening, middle and end. Check voice identity, energy, loudness, pronunciation, clean breaths and the last word. The profile check cannot hear a voice change. If a take sounds different, set it aside and correct that section with the original settings where permitted. If continuity cannot be confirmed, mark the narration as a draft. Reuse one approved master for every aspect ratio and render pass. Never regenerate audio to fit a layout.
